import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
from urllib.parse import quote
K='2342';CHILD='2342-01';AUTHOR='always红领巾'
NAME='屠瑶瑶在临高·缘起至自立'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
FILE='data/wikitext/屠瑶瑶在临高.txt'
HASH='5b32522f5e7e17fd75557e7c6fb97868d5d6b5539a70c6b7ad0cdf5ca7ac6403'
OLD='cc0e49ed4ded1d3ae1e640e19beada4856a0bfbb13f7fe8918faef8b85968dd2'
PRE='39e5c63ffed96b8dfa7d773e62b1e3dcd521aed13b4f7ae908c1da36cc3b6729'
H='a24c79b813c7a11bd09b6132c439a09f63fa21dc77c52a265adaa9f2eafd31ac'
M='f6255be4e1107b6124777f026e427c218aab39c4cd1d8f58f22a5c46dd594a25'
WIKI='0329abe884b74a548bd3a38eb52b5ad0c7cb65c83db89a99c453ae46161c7bae'
def url(a,b):return f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(FILE)}#L{a}-L{b}'
def unpack(b,fp):
    assert sha(b)==fp
    return [b'']+b.splitlines(keepends=True)
LOCATION=url(47,402)
TITLES='缘起 幻灭 决绝 反转 介入 真相 处罚 新生 自立'.split()
LINK=[35668273,35668315,35669998,35674656,35680543,35683301,35697492,35709336,35800677]
OPENS=[47,70,87,109,148,184,329,369,385]
CLOSE=[67,84,106,145,181,326,366,382,402]
BEGIN=[1,13,23,37,65,93,219,247,255,267]
END='ce853e4cb79fce69a4bd3e1194f4f496a137eb08f8cde5c00f9edda4c2bed005'
def prior(i,b):
    assert b.endswith(b'\n')and not b.endswith(b'\n\n')
    assert b.startswith(b'\n')==(i>0)
    return b[int(i>0):]+b'\n'
def rebuild(private):
    base=private/'cloud/030/2342'
    data=unpack((base/'02 整理正文.txt').read_bytes(),HASH)
    old=[(base/'分章'/f'{i:03}.txt').read_bytes()for i in range(1,11)]
    assert b''.join(old)==b''.join(data)and sha(old[-1])==END
    v=[(b'\n'if i else b'')+z[:-1]for i,z in enumerate(old[:9])]
    assert b''.join(v)==b''.join(data[1:266])and sha(b''.join(v))==H
    for i,b in enumerate(v):assert prior(i,b)==old[i]
    return v
def directory(pieces):
    for i,b in enumerate(pieces):
        yield [CHILD,i+1,TITLES[i],BEGIN[i]-int(i>0),BEGIN[i+1]-2,count(b),sha(b),url(OPENS[i],CLOSE[i])]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def fields(rows):return [list(r.values())for r in rows]
def same(rows,reference):assert [list(map(str,z))for z in rows]==fields(reference)
def longest(s,y):
    # 二分寻找最长连续匹配，返回归一字符偏移，不输出正文。
    def match(m):
        if not m:return 0,0
        pos={}
        for i in range(len(s)-m+1):pos.setdefault(s[i:i+m],i)
        for j in range(len(y)-m+1):
            at=pos.get(y[j:j+m])
            if at is not None:return at,j
        return None
    top=min(len(s),len(y),16)
    if top==0:return 0,0,0
    lo=0
    while match(top):
        lo=top;top*=2
    while lo+1<top:
        mid=(lo+top)//2
        if match(mid):lo=mid
        else:top=mid
    a,b=match(lo)
    return a,b,lo
def project(body,private):
    import collections,bisect
    lib=private/'library/临高启明同人底稿总集'
    archive=read(lib/'底稿索引.csv')
    s=norm(body.decode());bounds=[];total=0
    for u in body.decode().splitlines():
        total+=len(norm(u));bounds.append(total)
    assert total==len(s)
    hits={s[i:i+8]for i in range(len(s)-7)}
    stats=collections.defaultdict(lambda:[0,0,0,0])
    result=[]
    for r in archive:
        k=r['卷号'];stats[k][0]+=1
        if not r['文件']:continue
        b=(lib/r['文件']).read_bytes()
        assert sha(b)==r['SHA256']
        stats[k][1]+=1
        y=norm(b.decode('utf-8-sig'))
        if not any(y[i:i+8]in hits for i in range(0,len(y)-7,8)):continue
        a,z,m=longest(s,y)
        if m<15:continue
        result.append([CHILD,k,r['原序'],r['篇名'],a,z,m,bisect.bisect_right(bounds,a)+1,bisect.bisect_right(bounds,a+m-1)+1,sha(s[a:a+m].encode()),sha(b)])
        stats[k][2]+=1;stats[k][3]=max(stats[k][3],m)
    return result,stats
PUBLIC=['2342-10','2734','2450','S0746','2742','2917','2114','2160','2160-02']
PRIVATE={'2117':'025','2264':'022','S0677':'148','2804':'088','2720':'087','2160-01':'090','2588':'095','S0897':'151'}
def refrow(s,k,title,feature,location,v):
    y=norm(v.decode('utf-8-sig'));a,b,m=longest(s,y)
    return [CHILD,k,title,feature,location,sha(v),len(y),a,b,m,sha(s[a:a+m].encode())]
def refs(s,p,v,o):
    c=p/'sources/cloud'
    cat={r['编号']:r for r in read(c/'catalog.csv')}
    for k in PUBLIC:
        y=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(y)==cat[k]['存本SHA256']
        yield refrow(s,k,cat[k]['作品'],'同母稿另一单篇'if k=='2342-10'else'关联署名',f'text/{k}/manuscript.txt',y)
    seq={f'{i:04}':i for i in range(1,16)}
    seq.update({'8004':16,'8004.01':17,'0014.02':18,'8004.02':19})
    record={};vid={}
    if v:
        r=v/'records/audio'
        record={i['阅读地址'].rsplit('/',1)[1][:-3]:i for i in read(r/'底稿对照.csv') if i['卷号']=='2015' and '/content/2015/'in i['阅读地址']}
        vid={int(i['分P']):i['标题']for i in read(r/'逐集视频.csv') if i['卷号']=='2015'}
        assert len(record)==23 and set(vid)==set(range(1,20))
    for name in [*seq,'0014.01','0011.01','8004.03','0003.01']:
        u=(p/'content/2015'/(name+'.md')).read_text()
        title,body=u.split('\n# ',1)[1].split('\n\n',1)
        y=(body.strip()+'\n').encode()
        if v:
            assert record[name]['SHA256']==sha(y),name
            if name in seq:assert title.split('节选-')[-1] in vid[seq[name]],name
        feature='分P'+str(seq[name])if name in seq else'另存异文及附录'
        yield refrow(s,'2015',title,feature,f'../../content/2015/{name}.md',y)
    if v:
        for k,tag in PRIVATE.items():
            y=(v/'cloud'/tag/k/'02 整理正文.txt').read_bytes()
            assert sha(y)==cat[k]['存本SHA256']
            yield refrow(s,k,cat[k]['作品'],'关联署名',f'第{tag}批',y)
    if o:
        name='data/wikitext/读书人的新生命.txt'
        y=subprocess.check_output(['git','-C',o,'show',REV+':'+name])
        if v:
            r,=[i for i in read(v/'records/audio/底稿对照.csv') if i['卷号']=='2015' and i['分类']=='合订本']
            assert sha(y)==r['SHA256']
        yield refrow(s,'2015','读书人的新生命','历史合订本',f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(name)}',y)
def rawwiki(o):
    return unpack(subprocess.check_output(["git","-C",o,"show",REV+":"+FILE]),WIKI)
NOTES={3:'广州客商及女主角的旅游管理背景，后文回扣',7:'原连续句点照存',19:'BIAO及后面的汉字照存，不把拼音替换成猜字',21:'BIAO ZI照存，家暴及侮辱言语',39:'BBS、BIAO ZI保留原字母',45:'金安国发文标题',47:'引文始，原页119行模板不读',63:'金安国署名，旧页136行保留署名，去模板栏符与缩进',75:'原有四个大写X，逐字读四个X，不代填，不用旁白替代',79:'省略号单列，系评论间隔',81:'原文说明管理员另屏蔽留言，小写拼音照存',85:'声明开引，跨段接87行',87:'同一声明末段闭引',103:'发起隔离问询，姓名作沈睿明',133:'句点串原作一行，留停顿',175:'农闲吴南海，见本章其余各处农相。原字保留。CNMLGB照字母，不展开',177:'换回同一询问现场，写作沈明睿，保留异写',191:'切换到另一处问询，原作无句末标点',203:'同177行署沈明睿，场景提示',209:'答话仅有连续句点，照存',211:'同场后文两次作沈睿明，见103行',225:'议题一，以下至231行四条连续',235:'不要不要属叙述口语，原字保留',245:'处罚一事闭合，作者说明旧页360行归原附录',249:'明确回顾前案及其结果',253:'保留原括注，晚餐后开始新生活',257:'紧接上一则晚餐，保留原时间线括注',259:'酒店开张条件具备，保留原括注',263:'龙福客栈定名',265:'开业收尾，下篇转米商来住，另列2342-10'}
WLINES=[47,50,52,54,56,60,70,73,75,77,79,87,90,92,94,96,98,100,109,112,114,116,118,120,122,124,126,128,130,132,134,136,148,151,153,155,157,159,161,162,164,166,168,170,172,174,184,187,189,191,193,195,197,199,201,203,205,207,209,211,213,215,217,219,221,223,225,227,229,231,233,237,239,241,243,245,247,249,251,253,255,257,259,261,263,265,267,269,273,275,277,279,281,283,285,288,290,292,294,296,298,302,304,306,308,312,314,316,320,329,332,334,336,338,340,342,344,346,348,350,352,354,356,369,372,374,376,385,388,390,392,394,396]
def hist(i):return i+(0 if i<13 else 2 if i<247 else 4)
def lines(b,wl=None):
    ll=unpack(b,H)
    assert len(ll)==266 and all(ll[i]==b'\n'for i in range(2,266,2))
    for i,j in zip(range(1,266,2),WLINES,strict=True):
        x=ll[i];w=b'=='+x.rstrip(b'\n')+b'==\n'if j in OPENS else ('|　'.encode()+x if j==136 else x)
        if wl:assert wl[j]==w,j
        yield [CHILD,i,i,hist(i),j,count(x),sha(x),sha(w),NOTES.get(i,''),url(j,j)]
def parts(pieces,mother):
    for i,p in enumerate(pieces):
        m=mother[i];prev=prior(i,p)
        assert m['SHA256']==sha(prev)and m['分件名']==TITLES[i]
        assert int(m['起行'])==BEGIN[i]and int(m['止行'])==BEGIN[i+1]-1
        yield [CHILD,i+1,TITLES[i],f'https://zhuanlan.zhihu.com/p/{LINK[i]}',OPENS[i],CLOSE[i],m['起行'],m['止行'],sha(prev),BEGIN[i]-int(i>0),BEGIN[i+1]-2,sha(p),url(OPENS[i],CLOSE[i])]
ROOT=Path(__file__).resolve().parent
ANN='f6927e90adee4a1c79208d4dfd7bd33a99de66c1d1540dca36cd5435bb16cc2d'
def verify(v,p,o=None,d=None,all_files=False):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    src=read(ROOT/'inn-lines-296.csv','3a9fecc31ee15b6c2e0d3d6df6b7cff5d69a0cef55813acc53dc3de1737da2b2')
    comp=read(ROOT/'inn-project-296.csv','934267dee1948eee9f76318e6007a7bb018b6bb35e3aabc6f15ef56cefe75107')
    oldparts=read(ROOT/'inn-parts-296.csv','00e51f93e7f8409bbe266ced6ee02fb4d37c657cbb0c4675f28575f848ed2969')
    assert one(c/'annex-030.csv',K)['SHA256']==ANN
    mother=sorted(select(c/'chapters-030.csv',K),key=lambda r:int(r['顺序']))
    assert len(mother)==10 and mother[9]['SHA256']==END and mother[9]['分件名']=='乡客'
    assert one(c/'review-030.csv',K)['存本SHA256']==HASH
    tail=(c/'text/2342-10/manuscript.txt').read_bytes()
    assert sha(tail)==END==one(c/'catalog.csv','2342-10')['存本SHA256']
    assert one(c/'catalog.csv',K)['分类']=='D'
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert all(production[k]['已生成音频']=='是'for k in ['2015','2917'])
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-296.csv')
        for table in ['ready.csv','catalog.csv']:
            item=one(c/table)
            assert item['存本SHA256']==H and item['署名']==AUTHOR and item['分类']=='A'
            assert item['来源']==LOCATION
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==LOCATION
        assert production[CHILD]['版本指纹']==H[:12]
    else:
        root=Path(d);dest=root/'分章';b=(root/'02 整理正文.txt').read_bytes()
        chapter_rows=read(root/'目录.csv')
        item=one(root/'来源与校记.csv')
        assert item['存本SHA256']==H and item['来源']==LOCATION
    assert production[K]['可开始制作']=='否'
    assert len(list(dest.glob('*.txt')))==9
    pieces=[(dest/f'{i:03}.txt').read_bytes() for i in range(1,10)]
    assert b''.join(pieces)==b and count(b)==16731 and sha(b)==H
    same(directory(pieces),chapter_rows);same(parts(pieces,mother),oldparts)
    assert sha(b+b'\n'+tail)==HASH
    ll=unpack(b,H)
    for i,y in enumerate(pieces):
        start=BEGIN[i]-int(i>0)
        assert b''.join(ll[start:BEGIN[i+1]-1])==y
        assert ll[BEGIN[i]].decode().strip()==TITLES[i]
    s=norm(b.decode());assert len(s)==14965 and sha(s.encode())==M
    x=['']+b.decode().splitlines()
    assert len(set(x[1::2]))==133
    for i,w in [(3,'用武之地'),(75,'XXXX'),(81,'管理员屏蔽'),(103,'沈睿明'),(175,'农闲吴南海'),(177,'沈明睿'),(203,'沈明睿'),(211,'沈睿明'),(245,'闭幕'),(253,'明天到来了'),(263,'龙福客栈'),(265,'开业')]:assert w in x[i],i
    assert not re.search('[□*�]|[Xx×]{2,}|待续|未完|唱|歌|曲',b.decode().replace('XXXX','',1))
    assert x[85].startswith('“')and x[87].endswith('”')
    for i,t in enumerate(x):
        for a,z in ('“”','（）','()','‘’','《》'):
            assert t.count(a)-t.count(z)==(int(i==85)-int(i==87) if a=='“'else 0)
    if str(v)=='-':v=None
    if not o or str(o)=='-':o=None
    same(refs(s,p,v,o),comp[:32]+(comp[32:40]if v else [])+(comp[40:]if o else []))
    wl=rawwiki(o)if o else None
    same(lines(b,wl),src)
    if wl:
        assert AUTHOR in wl[16].decode()and'未完结'in wl[35].decode()
        for i,k in enumerate(LINK):
            assert ('https://zhuanlan.zhihu.com/p/'+str(k)+' 屠瑶瑶在临高—'+TITLES[i])in wl[17+i].decode()
            assert wl[CLOSE[i]].strip()==b'</div>'
        assert [i for i in range(47,403)if wl[i].strip()and not wl[i].startswith(b'<')and i not in [64,119,137,360]]==WLINES
        assert sha(wl[64]+b'\n'+wl[360])==ANN and '故事完整性'in wl[360].decode()
        assert wl[119].startswith(b'{{Quote|')and wl[137].decode().strip()=='}}'
        assert '乡客'in wl[405].decode()
    if v:
        base=v/'cloud/030/2342'
        assert rebuild(v)==pieces
        ann=(base/'附录/001.txt').read_bytes()
        assert sha(ann)==ANN and (base/'00 存本.txt').read_bytes()==b+b'\n'+tail
        prev=(base/'对照/上次选篇.txt').read_bytes()
        assert sha(prev)==PRE and prev==b''.join(ll[1:246])
        data=unpack((v/'library/临高启明同人底稿总集/历史底稿/23xx/2342 屠瑶瑶在临高.txt').read_bytes(),OLD)
        assert all(ll[i]==data[hist(i)]for i in range(1,266))
        assert data[13]+b'\n'+data[249]==ann and b''.join(data[271:])==tail
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            raw=(rec/name).read_text()
            assert not any(w in raw for w in '金安国 always红领巾 屠瑶瑶 龙福客栈'.split()+list(map(str,LINK))),name
        if all_files:
            hits,stats=project(b,v)
            assert hits==[[CHILD,K,'1','屠瑶瑶在临高',1289,1351,10763,13,245,'2fbe71d95c3b80e37b9f10905b2c9ef25a01a316d9dc3b0be07fc32b7496a60d',OLD]]
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    print('2342-01 缘起至自立16,731字，九件及乡客可还原030十件。','历史总集和19集题录'if v else'公开选本','旧页'if wl else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true')
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all)
