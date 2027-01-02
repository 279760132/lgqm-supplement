"""375 复核索尼娅两篇关系与分件。参数为公库、私存根。"""
import csv,hashlib,io,re,sys,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
BASE='88ef133a0527b13a6e345468aa1f78f14152167c'
A='S0443'; B='S0635'
def sha(s):return hashlib.sha256(s if isinstance(s,bytes)else s.encode()).hexdigest()
def tab(p,name):
    raw=subprocess.check_output(['git','-C',str(p),'show',BASE+':'+name+'.csv'])
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
def build(p,v):
    cloud=lambda name:tab(p,'sources/cloud/'+name)
    cat={r['编号']:r for r in cloud('catalog')}
    jobs={r['编号']:r for r in tab(p,'production/list')}
    assert {k for k,r in jobs.items()if re.search('索尼娅|索尼亚|命运的相逢',r['作品'])}=={A,B}
    for k in (A,B):
        assert cat[k]['分类']=='B'and jobs[k]['可开始制作']=='待核'
        assert all(jobs[k][t]=='未见'for t in ('已生成音频','已制成视频','已上传B站'))
    fs=[f for f in (v/'records/audio').glob('*')if f.suffix in ('.csv','.json')]
    assert len(fs)==7
    for f in fs:
        s=f.read_text()
        assert not any(t in s for t in ['索尼娅的回忆','索尼亚的回忆','命运的相逢','董亦直','林拓海','532171814','532221338',jobs[A]['版本指纹'],jobs[B]['版本指纹']])
    refs=tab(p,'sources/collection-12-parts')
    dates={r['发文号或旧稿定位']:r['日期']for r in refs}
    dates.update({r['章节号或发文号']:r['页面时间']for r in tab(p,'sources/forum-chapters')if r['编号']=='S0442'})
    texts={};entries={};posts=[];proof=[]
    for k,bt in [(A,'079'),(B,'016'),('S0442','015'),('S0133','021'),('S0304','014')]:
        d=v/'cloud'/bt/k
        b=(d/'02 整理正文.txt').read_bytes()
        assert cat[k]['署名']=='董亦直'and sha(b)==cat[k]['存本SHA256']
        texts[k]=b.decode().splitlines()
        ch=[r for r in cloud('chapters-'+bt)if r['编号']==k]
        bs=[f.read_bytes()for f in sorted((d/'分章').glob('*.txt'))]
        assert b''.join(bs)==b and [sha(z)for z in bs]==[r['SHA256']for r in ch]
        for r,z in zip(ch,bs):
            i=int(r['顺序']); lo=int(r['起行']);hi=int(r['止行'])
            pid=r['来源'].split('#pid')[-1]
            entries[k,'正文',i]=(lo,hi,z,pid,r['来源'])
        if k not in (A,B):continue
        count,nn=(25,10)if k==A else (10,2)
        assert len(ch)==count
        meta=[r for r in refs if r['编号']==k]
        assert len(meta)==count+nn
        for r in meta:
            typ=r['分区'];i=int(r['顺序']);pid=r['发文号或旧稿定位']
            if typ=='正文':
                lo,hi,z,j,u=entries[k,typ,i]
                assert j==pid
                raw=z[:-1]if i<count else z
                if k==A and i==16:
                    raw=(v/'cloud/016'/k/'分章/016.txt').read_bytes()[:-1]
                    assert [(a,c)for a,c in zip(raw.decode(),z[:-1].decode())if a!=c]==[('“','‘'),('”','’')]
                span=f'{lo}–{hi}'
            else:
                raw=(d/'附录'/f'{i:03}.txt').read_bytes()
                entries[k,typ,i]=(1,len(raw.decode().splitlines()),raw,pid,r['阅读地址'])
                span='附录独立计行'
            assert sha(raw)==r['分件 SHA-256']and r['分件署名']=='董亦直'
            lines=raw.decode().splitlines()
            markers=[j for j,l in enumerate(lines,1)if re.search(r'^\s*(?:第[0-9一二三四五六七八九十百零〇]+[章回节篇]|[0-9一二三四五六七八九十]+[、.．]\s|[（(][一二三四五六七八九十0-9]+[）)])',l)]
            posts.append([k,typ,i,r['楼层或旧稿行'],pid,r['日期'],span,len([s for s in lines if s.strip()]),'、'.join(map(str,markers))or'无',sha(raw),r['阅读地址']])
    def point(k,i,w,why,n=None,pos=0):
        typ='正文' if n is None else '附录'
        rec,=[z for (t,y,j),z in entries.items()if k==t and typ==y and ((n is None and z[0]<=i<=z[1])or n==j)]
        lo,hi,part,pid,link=rec
        s=part.decode().splitlines()[i-lo]
        if n is None:assert s==texts[k][i-1]
        col=s.index(w,pos)+1
        proof.append([k,typ+(str(n)if n else''),i,col,w,pid,dates[pid],i-lo+1,why,sha(s),link])
    for i,w,t in [
        (5,'夏普尔','前篇姓名原写'),(11,'龙凤胎','首帖当下'),(15,'龙凤胎哥哥','首帖第一次翻身'),
        (21,'双胞胎妹妹','首帖第二次翻身'),(21,'礼节','礼仪'),(25,'繁文冗节','规矩'),(27,'学习一节','课程进度'),
        (31,'**','教育后的缺字'),(47,'未完工','指船舱施工'),(51,'**','某个与元老之间'),
        (73,'双胞胎','仍为同一家庭'),(83,'一对龙凤胎','回述出生'),(91,'双胞胎姐弟','第七个正文楼改变长幼称呼'),
        (209,'情节','叙事情形'),(247,'海员家族','家族背景'),(249,'我们的墓地','家族座右铭前篇表述'),
        (249,'细节','拍卖会'),(323,'环节','步骤'),(375,'里斯本','家乡'),(375,'双胞胎','尾声'),
        (377,'林汉隆元老之妻','终段传记')]:point(A,i,w,t)
    for n,i,w,t in [(3,1,'情节','写作说明'),(6,1,'儿子','作者预告另篇'),(7,1,'三五部分','收尾计划'),
            (8,1,'2-3节','现第171楼篇幅预期'),(9,1,'写完了','183楼收尾'),(9,3,'原生家庭','儿子及家族另篇'),
            (10,1,'正文采用','后续说明，非新节')]:point(A,i,w,t,n)
    for i,w,t in [(7,'双胞胎姐姐','与弟弟并列'),(9,'妈妈索尼娅','母亲'),(9,'爸爸林汉隆','父亲'),
                  (9,'双胞胎姐姐','同母弟弟亦在本行'),(9,'同父的妹妹','另一个妹妹'),
                  (11,'海员家族','母族旗帜'),(17,'里斯本','母家所在地'),(17,'索尼娅姑姑','丽萨的姑姑'),
                  (159,'双胞胎姐姐','舰长再提长幼'),(161,'索尼娅·伊斯特维斯','后篇母姓原写'),
                  (197,'我的坟墓','林拓海的个人表达'),(203,'伊斯特维斯-林家族','结尾家系'),(205,'完','本篇结束')]:point(B,i,w,t)
    point(B,1,'续貂','尚未写出另一设想',2)
    point('S0304',7,'索尼娅竞拍','另篇回忆竞拍，不足以指认假设中的人')
    point('S0442',199,'调教','同署另作明字，仅词例')
    point('S0442',199,'调教','同署另作第二例',pos=texts['S0442'][198].index('调教')+2)
    point('S0133',33,'调教','同署另作明字，仅词例')
    txt=texts[A]
    assert [i for i,l in enumerate(txt,1)for _ in re.finditer('节',l)]==[21,25,27,209,249,323]
    assert [(i,m.start()+1)for i,l in enumerate(txt,1)for m in re.finditer(r'\*\*',l)]==[(31,120),(51,239)]
    assert not any('变态' in s or '调教'in s for s in txt)
    assert not any(z[8]!='无'for z in posts if z[0]==A)
    assert [x[3]for x in posts if x[0]==A and x[1]=='正文'][-3:]==['171','177','183']
    # 第165批取11、21行作两道停连。枚举余下每个整段起点，展示最后一道并非只能取27行。
    first=entries[A,'正文',1][2].decode().splitlines(True)
    stops=[]
    for cut in (23,25,27,29,31,33):
        bounds=[0,10,20,cut-1,len(first)]
        seq=[''.join(first[a:b])for a,b in zip(bounds,bounds[1:])]
        assert ''.join(seq).encode()==entries[A,'正文',1][2]
        if cut==27:assert [sha(x)for x in seq]==[x['段SHA256']for x in cloud('breaks-165')if x['编号']==A and x['原件序']=='1']
        stops.append([A,cut,*[len(''.join(x.split()))for x in seq],sha(seq[2]),sha(seq[3])])
    def norm(k):return ''.join(c.lower()for s in texts[k]for c in s if c.isalnum())
    a,b=norm(A),norm(B)
    for n in (7,8):
        overlap={a[i:i+n]for i in range(len(a)-n+1)}.intersection(b[i:i+n]for i in range(len(b)-n+1))
        assert bool(overlap)==(n==7)
    return {'sonia':[['编号','分区','选本或附录行','首位','定位词','发文号','日期','件内行','依据','行SHA256','来源'],*proof],
        'sonia-posts':[['编号','分区','序号','收稿楼层','发文号','日期','选本行','非空行','件内行首编号','十二辑分件SHA256','来源'],*posts],
        'sonia-breaks':[['编号','第四段拟起行','一段字数','二段字数','三段字数','四段字数','三段SHA256','四段SHA256'],*stops]}
if __name__=='__main__':
    tables=build(*map(Path,sys.argv[1:]))
    for name,data in tables.items():
        with Path(__file__).with_name(name+'-375.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in data],name
    print('375 复验通过', {k:len(v)-1 for k,v in tables.items()})
