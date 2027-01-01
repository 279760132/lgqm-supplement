"""离线核对同署作者附记。参数依次为私存根目录与补遗根目录。"""
import csv,hashlib,io,subprocess,sys
from pathlib import Path
if not __debug__: raise SystemExit('请启用断言')
BASE='bb5187c13092cd50d73c2d45224046ead59dd413'
def sha(b):return hashlib.sha256(b).hexdigest()
def tab(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def one(items):
    row,=items
    return row
def verify(v,p):
    c=p/'sources/cloud'
    def read(name):return tab((c/name).read_bytes())
    def snapshot(name):return {r['编号']:r for r in tab(subprocess.check_output(['git','-C',str(p),'show',BASE+':'+name]))}
    proj=snapshot('production/list.csv');catalog=snapshot('sources/cloud/catalog.csv')
    old={r['编号']:r for r in read('directory-135.csv')}
    route=[
        ('S0557','S0585','012',1,[(1,1,'黑镜'),(1,5,'大纲'),(1,17,'文献'),(1,28,'一段时间'),(1,39,'齐老师'),(1,42,'联动')],5,'532260993'),
        ('S0255','S0633','012',1,[(1,59,'外派风云'),(1,95,'正式会议记录'),(1,108,'暂时停止'),(1,113,'外派风云'),(1,150,'江南髡戏')],3,'532197415'),
        ('S0255','S0633','012',2,[(1,2,'暂完结'),(1,17,'外派风云'),(1,38,'回来继续写'),(1,44,'江南髡戏'),(3,12,'外派风云')],3,'532202555'),
        ('S0361','S0499','015',3,[(9,154,'第一篇'),(9,161,'引子'),(9,169,'完结'),(9,179,'第二篇'),(9,183,'台湾风云')],6,'532391481'),
        ('S0438','S0555','144',2,[(1,12,'第四个'),(2,8,'前三个'),(6,11,'熊出没'),(7,11,'雨中人')],0,'32546')]
    rows=[['线索','对照号','批次','附录','官坛发文或灰机修订','发文时间或快照日期','原位置','附录行','首位','末位','核对词','附录SHA256','来源']]
    todo=[['编号','作品','署名','目录序','目录起更','目录末更','目录状态','已核作者证据','原帖','下一步取稿']]
    actions={
        'S0557':('S0585主帖说明另作暂缓，八节正文未见本题','取3881楼主首节及续帖，查2020年3月25日暂缓说明之后有无恢复更新。与项目卷2026第9集分核'),
        'S0255':('S0633开篇、第四节后分别说明主线暂停和转回更新','取1940原目录及2019年8月前后主线分帖，核实暂停前末节与恢复首节，2562外传不作补章'),
        'S0361':('S0499第75楼明确第二篇题名','取6583首节题签和2021年10月6日前后的更新，对照4854卷末另立第二篇，不接作第21节'),
        'S0438':('S0555作者自称第四篇，索引第五项另列本题','取7145首楼自述、目录及后续节次，核首节和篇次。6918末尾的未完声明不移用')}
    archive={int(r['源行']):list(r.values())[2]for r in tab((v/'cloud/144/S0555/原件/32546.csv').read_bytes())if 311<=int(r['源行'])<=317}
    for k,x,b,no,places,edition,pid in route:
        a=catalog[k];r=catalog[x];d=old[k]
        assert a['署名']==r['署名']==d['目录署名'] and d['目录题名']==a['作品'] and d['原线索']==a['来源']
        assert a['分类']=='E' and not a['存本SHA256'] and proj[k]['可开始制作']=='否'
        assert d['目录状态']=='未完结'
        if x in ('S0585','S0633'):assert r['分类']=='B' and proj[x]['可开始制作']=='待核'
        rec=one(t for t in read('annex-'+b+'.csv')if t['编号']==x and int(t['顺序'])==no)
        file=v/f'cloud/{b}/{x}/附录/{no:03}.txt';data=file.read_bytes()
        lines=['']+data.decode().splitlines()
        assert sha(data)==rec['SHA256']
        if edition:
            src=one(t for t in read('../collection-%s-parts.csv'%edition)if t['编号']==x and t['分件 SHA-256']==sha(data))
            assert src.get('发文号',src.get('章节或发文号'))==pid and src['阅读地址']==rec['来源']
            def original(n,q):
                char={3:'三',5:'五',6:'六'}[n]
                return one(v.glob(f'library/*官坛{char}辑/分书/{x} */附录/{q:03} *.txt')).read_bytes()
            assert original(edition,no)==data
            date=src['日期'];where=src['校记']
            if x=='S0499':
                prev=one(t for t in read('../collection-5-parts.csv')if t['编号']==x and t['分件 SHA-256']==sha(data))
                assert prev['发文号']==pid and int(prev['顺序'])==2 and original(5,2)==data
                where=prev['校记']
        else:
            date='2024-06-16';where='灰机311至317行'
            assert lines[1:]==[archive[j]for j in range(311,318)]
            for j,who in enumerate(['S0407','S0437','S0563','S0555','S0438'],313):
                assert catalog[who]['作品']in archive[j]and ('已完结'in archive[j])==(j<316)
                if j<316:
                    z=one(t for t in read('series-238.csv')if t['原号']==who)
                    assert z['作者说明次序']==['第一篇','第二篇','第三篇'][j-313]
                    assert z['附录SHA256']==sha((v/f'cloud/{z["原批次"]}/{who}/附录/001.txt').read_bytes())
        for n,i,key in places:
            assert lines[n].startswith(key,i-1)
            rows.append([k,x,b,no,pid,date,where,n,i,i+len(key)-1,key,sha(data),rec['来源']])
        if no==1 or x not in ('S0633',):
            basis,task=actions[k]
            todo.append([k,a['作品'],a['署名'],d['目录序号'],d['起更'],d['目录末更'],d['目录状态'],basis,a['来源'],task])
    ref=one(t for t in read('authors-248.csv')if t['线索']=='S0557')
    assert ref['对照号']=='S0585'and ref['正文命中']=='无'
    assert {r['涉及号']for r in read('names-248.csv')if r['编号']=='S0557'and r['涉及号']}=={'2026','S0557'}
    for k,expect in [('S0585',[(33,106),(51,487),(65,294)]),('S0633',[(29,297),(29,298),(127,66),(127,67)])]:
        data=(v/f'cloud/012/{k}/02 整理正文.txt').read_bytes()
        assert sha(data)==catalog[k]['存本SHA256']
        lines=['']+data.decode().splitlines()
        assert [(i,j) for i,t in enumerate(lines)for j,a in enumerate(t,1)if a=='*']==expect
        if k=='S0585':
            assert sha(data)==ref['正文SHA256'] and not any(x in data.decode()for x in ['黑镜','黑鏡'])
            assert lines[1][978:980]=='xx' and lines[1][1000]=='（' and lines[1][1024]=='）'
            assert lines[1][1009:1014]=='删除一万字' and lines[1][1025:1030]=='听完这番话'
            assert one(t for t in read('chapters-012.csv') if t['编号']==k and t['顺序']=='1')['发文号或分区']=='532260994'
        else:
            marked=one(t for t in read('../collection-3-parts.csv')if t['编号']==k and t['分区']=='正文'and t['顺序']=='5')
            assert marked['章节或发文号']=='532202555' and '1–61' in marked['校记']
            assert one(t for t in read('chapters-012.csv') if t['编号']==k and t['顺序']=='5')['整理SHA256']==marked['分件 SHA-256']
    return {'prefaces':rows,'followup':todo}
if __name__=='__main__':
    for name,rows in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-252.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
    print('同署四条线索、五件附录、25处定位及两部待校稿核合')
