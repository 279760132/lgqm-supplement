"""471复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与468历史。--wiki 另核本地原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='b04ba8b039f1083d598977a3e915e6f0f913bdc1'
K='2728';AUTHOR='canius';NAME='统治江南后的帝国新秩序————一个意大利旅行者的记载'
H=F='f428cb06c0d324d6b9abfbe14985e5a70a15a7e2b0b829c1a918a8d18ddacd2d'
W='6b4a82bb97771620647cf07338d304d608eff112254dbd112c02bbb98359cb62'
WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
KEYS=['canius','弗朗切斯科','统治江南','意大利旅行者','帝国新秩序','1421965276','3772571']
ROOT=Path(__file__).resolve().parent
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def select(p,k):
    return [r for r in read(p) if r['编号']==k]

def length(b):
    return len(''.join(b.decode().split()))

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())

def full_project(v,b):
    root=v/'library/临高启明同人底稿总集'
    rows=read(root/'底稿索引.csv')
    t=norm(b.decode())
    # 15字内必有一段按原库8字步长对齐的完整8字，命中后再查连续15字。
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    counts={};same=[]
    for r in rows:
        if not r['文件']:continue
        raw=(root/r['文件']).read_bytes()
        assert sha(raw)==r['SHA256']
        y=norm(raw.decode('utf-8-sig'))
        k=r['卷号']
        counts[k]=counts.get(k,0)+1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in long for i in range(len(y)-14)):
                same.append((k,r['原序'],sha(raw),*longest(t,y)))
    assert same==[(K,'1',F,0,0,4170)],same
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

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

def corpus(v,p,b):
    import runpy
    c=p/'sources/cloud'
    lib=runpy.run_path(str(c/'check-corpus-389.py'))
    def table(name):
        buf=subprocess.check_output(['git','-C',p,'show',BASE+':sources/cloud/'+name+'.csv'])
        return list(csv.DictReader(io.StringIO(buf.decode('utf-8-sig'))))
    ref=[(r['编号'],r['存本SHA256'])for r in table('catalog')if r['存本SHA256']]
    chapters=[r for r in table('chapters')if r['编号']=='S0631']
    assert len(ref)==1632 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1635 and hits==[(K,0,0,4170)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(tag,key,r)for r in read(folder/name)for key,t in r.items() for tag in [K,'22026']if tag in str(t)]if name.endswith('.csv')else[]
        if name=='逐集视频.csv':
            assert sorted((tag,k,r['卷号'],r['分P'])for tag,k,r in matches)==[('22026','CID','1010','87'),('2728','CID','2014','124')]
            note='1010第87集、2014第124集CID内偶合'
        elif name=='底稿对照.csv':
            assert sorted((tag,k,r['卷号'],r['原序'])for tag,k,r in matches)==[(K,'SHA256','1006','18'),(K,'SHA256','1008','77'),(K,'SHA256','1010','120')]
            note='1006原18、1008原77、1010原120仅摘要含2728'
        else:
            assert not matches and all(tag not in data.decode('utf-8-sig')for tag in [K,'22026'])
            note='未见署名、收信人、主副题关键词、贴吧与南朝帖号'
        yield [name,sha(data),0,len(matches),note]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def compare(p,v,b):
    c=p/'sources/cloud'
    for key in ['2229','2080','2300','2639','2934','2300-02']:
        if key=='2300-02' and not v:break
        r,=select(c/'catalog.csv',key)
        data=((v/'cloud/051/2300-02/02 整理正文.txt')if key=='2300-02'else c/'text'/key/'manuscript.txt').read_bytes()
        assert sha(data)==r['存本SHA256']
        yield [K,key,r['作品'],r['署名'],sha(data),*longest(norm(b.decode()),norm(data.decode()))]
def target(c):
    return select(c/'chapters-031.csv',K)[0]['来源'].split('#')[0]+'#L29-L59'
def wikirow(i):
    return i+28 if i<=3 else i+30
def positions(c,b):
    url=target(c).split('#')[0]
    marks=['主标题，去字号和粗体','副标题，去行首全角空格','收信人','说明记录见闻的缘由','概述上封信所叙时局','髡人介入','逊帝退位','废帝制与儒生抗议，按显示文字收录2229相关链接','元老院及称号','法令与审判','地方官制','官员私生活，需受众复核','官员衣食和生活','市政执法与邻人遭遇','战后处置、筑城及叙述者的语言隔阂']
    for n,(t,mark)in enumerate(zip(b.decode().splitlines()[::2],marks,strict=True)):
        i=1+2*n;j=wikirow(i)
        yield [K,i,j,len(''.join(t.split())),sha(t),t.count('“'),t.count('（'),mark,url+f'#L{j}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'order-{kind}-471.csv')]==[list(map(str,r))for r in lines]
def northposts(north,threads):
    import gzip,json
    refs=[('613300',10,132,'贴吧历史索引第60，题首少统字'),('652460',766,898,'2016目录第164项，同署、同日、同约数'),('673308',46,56,'同题推荐，与东方见闻录分列')]
    docs={}
    with gzip.open(threads,'rb')as f:
        for line in f:
            t=re.search(rb'"tid":\s*(\d+)',line[:1200])
            if not t or t[1].decode()not in [q[0]for q in refs]:continue
            docs[t[1].decode()]=json.loads(line)
            if len(docs)==3:break
    for key,i,j,kind in refs:
        d=['']+blob(north,NR,f'content/beichao/{key}.md').decode().splitlines()
        post=dict(zip([q for q,z in enumerate(d)if '于 'in z and '发表了：'in z],docs[key]['posts'],strict=True))[i]
        author=d[i].split(' 于 ')[0]
        assert d[i]==author+' 于 '+post['post_time']+' 发表了：'
        yield [K,key,post['pid'],author,post['post_time'],i,j,sha(post['content']),sha(d[j]+'\n'),kind,f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/{key}.md#L{j}']
TRIAL=[(11,178,'的的','的','同一处定语标记重排，试读一次'),
 (17,140,'该为','改为','前句提议更换职位名称，后句称建议被否决'),
 (27,389,'到到','到','同一补语重排，试读一次'),
 (29,218,'能股','能够','后接看到，按语境试读可能补语，未获异本'),
 (29,261,'士兵的服','士兵服','三等劳役并列，后两项均直接接服字')]
def trial(b):
    l=b.decode().splitlines(keepends=True);steps=[]
    for no,(j,col,a,z,why)in enumerate(sorted(TRIAL,key=lambda t:(t[0],-t[1])),1):
        t=l[j-1];i=col-1;assert t[i:i+len(a)]==a
        before=sha(''.join(l));l[j-1]=t[:i]+z+t[i+len(a):];after=sha(''.join(l))
        steps.append((j,i,a,z))
        yield [K,no,j,col,wikirow(j),a,z,why,before,after]
    for j,i,a,z in reversed(steps):
        t=l[j-1];assert t[i:i+len(z)]==z
        l[j-1]=t[:i]+a+t[i+len(z):]
    assert ''.join(l).encode()==b
def verify(v,p,stage=None,full=False,wiki=None,north=None,threads=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';dest=target(c)
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';chapters=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';chapters=select(c/'chapters-471.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-471.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha(b)==H and length(b)==4499 and len(b)==13142 and b.endswith(b'\n')
    assert [q.name for q in folder.glob('*.txt')]==['001.txt'] and (folder/'001.txt').read_bytes()==b
    assert chapters==select(c/'chapters-031.csv',K)==select(ROOT/'chapters-471.csv',K)
    assert list(chapters[0].values())==[K,'1','统治江南后的帝国新秩序','1','29','4499',H,dest.split('-L59')[0]]
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==4170 and sha(z)=='3bd97606f8a3b95940247fc6cedf9afb0d76330aeae984fbd15db2e5c26d6e3e'
    assert len(l)==30 and len(set(l[1::2]))==15 and all(bool(t)==bool(i%2)for i,t in enumerate(l))
    assert all(t.count('“')==t.count('”')and t.count('（')==t.count('）')for t in l)
    assert s.count('“')==10 and s.count('（')==22 and not re.search('[＊*□�]|待续|引唱|图片',s)
    for i,t in [(5,'弗朗切斯科'),(7,'这封信件'),(9,'上次的信'),(13,'退位'),(15,'元老院统治'),(19,'Capo della provincia'),(21,'Capo della provincia'),(29,'南京官话'),(29,'我还听不懂它。')]:assert t in l[i]
    assert z[1836:1854]==z[2249:2267]=='capodellaprovincia'
    # 还原旧页29至59行，核标题、副标题、缩进与内部链接的显示文字。
    apost="'"*3
    f=['<big>'+apost+l[1]+apost+'</big>','','　'*7+l[3],'<div style="padding-left:3em">','','']+l[5:]
    display='一些东林党人在旧皇宫前的广场上抗议和暴动'
    f[16]=f[16].replace(display,'[[南京政事堂镇压儒生事件始末|'+display+']]')
    frame='\n'.join(f)+'\n'
    assert sha(frame)=='2a7d82330bac5ab1f46fa3fdd19692e6df5212910e44467874206e13dff43779'
    assert [q['SHA256']for q in select(ROOT/'witnesses-471.csv',K)]==[H,sha(frame),sha('\n'.join(f[-3:])+'\n')]
    assert select(ROOT/'witnesses-471.csv',K)[-1:]==select(c/'witnesses-031.csv',K)
    link,=select(p/'sources/links.csv',K)
    assert link['署名或账号']==AUTHOR and '1421965276'in link['入口']
    for label,h in [('compare', 'a22a40c14cb32bf1a855ffae46510b59ef6d9225e91335a3fc68d953dfaed583'), ('hits', '810bd6720ca8bc94d93d855189aec67e5d6e0098452fae05a5d9a612ebeb7343'), ('lines', '301efc9d3524c876b3ca2c05a4524b3b72635098904b3833f14c9a2e22e0723a'), ('posts', 'c64b10e8827b76bc3cd6fc6413981f47fda542f688cd3df15ad6c77292a34245'), ('receipts', '8421283eda9173685195fab6185e0dff1d6ea4b986a602cbf6ea59e3444cecb1'), ('trial', '9fdbb971965632e2753b0c2ff48eeff62da5036c2e3e19da055f93e9cd0a4a1b')]:
        assert sha((ROOT/f'order-{label}-471.csv').read_bytes())==h,label
    assert proof('lines',positions(c,b))and proof('trial',trial(b))
    assert [list(r.values())for r in read(ROOT/'order-compare-471.csv')[:5]]==[list(map(str,q))for q in compare(p,None,b)]
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-471.csv',K)}
    assert refs=={K:(4170,4170),'L2728/3298':(4170,4170),'W'+NAME:(4170,2933),'N613300':(21,21),'N652460':(22,22),'N673308':(22,22)}
    books={K:z,'L2728/3298':z}
    if wiki:
        assert unquote(urlsplit(dest).path).endswith(WR+'/data/wikitext/'+NAME+'.txt')
        raw=blob(wiki,WR,'data/wikitext/'+NAME+'.txt');assert sha(raw)==W
        w=['']+raw.decode().splitlines()
        assert w[4]==AUTHOR and 'tid=22026'in w[10]and '一代电神杨永信'in w[12] and 'TopicID=3772571'in w[16]
        assert '2012-2-19'in w[23]and '2012-2-21'in w[25]
        assert w[29:60]==f and w[60:]==['','</div>','','[[分类:同人作品]]']
        assert len('\n'.join(w[27:]))==4665
        books['W'+NAME]=norm(raw.decode())
    if north:
        for r in read(ROOT/'order-posts-471.csv'):
            k=r['北朝主题'];raw=blob(north,NR,'content/beichao/'+k+'.md').decode()
            line=raw.splitlines()[int(r['实证行'])-1]
            assert sha(line+'\n')==r['行含LF的SHA256']
            if k=='652460':assert all(t in line for t in ('164',NAME,AUTHOR,'2012/2/19','2012/2/21','4.7'))
            if k=='613300':assert '1421965276'in line and '】治江南'in line
            books['N'+k]=norm(raw)
    if threads:assert north and proof('posts',northposts(north,threads))
    unions={};mx={}
    for r in read(ROOT/'order-hits-471.csv'):
        k=r['对照'];i,j,n=[int(r[x])for x in ('选本归一偏移','对照归一偏移','连续字数')]
        if k in books:assert z[i:i+n]==books[k][j:j+n],(k,i,j,n)
        unions.setdefault(k,set()).update(range(i,i+n));mx[k]=max(mx.get(k,0),n)
    assert refs=={k:(len(s),mx[k])for k,s in unions.items()}
    if str(v)!='-':
        d=v/'cloud/031'/K
        for fn in ['00 存本.txt','02 整理正文.txt','分章/001.txt']:
            assert (d/fn).read_bytes()==b
        assert (d/'对照/旧页57.txt').read_text()=='\n'.join(f[-3:])+'\n'
        assert read(d/'目录.csv')==chapters
        item=(v/'cloud/135/directory.tmp').read_text().splitlines()[2467:2477]
        assert sha('\n'.join(item)+'\n')=='9f4484d3507bcbc050e79712fc5f6ef85f1a533d3f078bfa00b324f292933f68'
        assert [re.sub('<[^>]+>','',t).strip()for t in item]==['164',NAME,AUTHOR,'帝国初定见闻','中国大陆','2012-02-19','2012-02-21','完结','待转正','4.7']
        pool=v/'library';root=pool/'临高启明同人底稿总集'
        orig,=(root/'历史底稿/27xx').glob('2728 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2728 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==b for x in [*col,orig])
        idx=read(root/'底稿索引.csv');row=idx[3296]
        assert [row[t]for t in ('卷号','原序','作品','作者','SHA256')]==[K,'1',NAME,AUTHOR,H]
        assert [r['卷号']for r in idx if re.search('弗朗切斯科|意大利旅行|南京政事堂|新秩序|见闻录|canius',r['篇名']+r['作者'])]==['2080','2229','2300',K]
        assert sum(1 for q in idx if q['卷号']=='1001'and q['文件'])==155
        pub,=[q for q in read(v/'records/audio/公开稿件.csv')if q['卷号']=='1001']
        assert pub['BV']=='BV1B7y5zAE9N'and pub['分P数']=='141'
        assert proof('receipts',project_receipts(v)) and proof('compare',compare(p,v,b))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2208 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert records['2639']['制作范围']=='音频 1/1 集'and records['1001']['制作范围']=='归档版 141P'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        full_project(v,b);corpus(v,p,b)
    print(K,'一封4499字，原排回拼及五处试校核合。','031、历史稿、目录164及项目七表核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','北朝三处核合。'if north else'','发文号核合。'if threads else'','总集3523件及468基线1635组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path);a.add_argument('--threads',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north,arg.threads)
