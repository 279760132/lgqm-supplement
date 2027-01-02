"""448复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与445历史。--wiki 另核本地原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='40d3e3355eb2d8581ada6fda0746bc7c1173ce67'
K='2290';AUTHOR='h754321';NAME='夜审'
H=F='bc60a4c3cf63ecdd957ff9809b2649d2435ba7a1736d15e371c41e980bc798d5'
KEYS=['h754321','量子玫瑰','三体-海人','三体海人','夜审','3526397159','林铭','林珉','三百一十七点五','317.5']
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
    assert same==[(K,'1',F,0,0,2625)],same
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
    assert len(ref)==1621 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1624 and hits==[(K,0,0,2625)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(key,r)for r in read(folder/name) for key,t in r.items() if K in str(t)] if name.endswith('.csv')else[]
        fields=sorted(key for key,_ in matches)
        assert all(k=='SHA256'for k in fields)
        if name=='逐集视频.csv':
            assert sorted((r['卷号'],r['分P'])for _,r in matches)==[('0102','9'),('1004','11'),('2008','17')]
            note='编号仅在0102分P9、1004分P11及2008分P17的摘要内偶合'
        elif name=='底稿对照.csv':
            assert [(r['卷号'],r['原序'])for _,r in matches]==[('2012','22')]
            note='编号仅在2012原序22的摘要内偶合'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='未见题名、署名、原帖号、拟节号或林铭及林珉'
        yield [name,sha(data),0,len(matches),note]
def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ('2278-04','2518','2520','S0474','2183','2702','2352','2483','2707','2600','2857','2789-02','2709','2711','2595','S0426','S0067','S0095-38'):
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if v:
        for t,k in zip(['017','027','048','093','098','100','102','209','096'],['2519','2047','2708','2071','2524','2692','2710','2791','2301']):
            r,=select(c/'catalog.csv',k)
            data=(v/'cloud'/t/k/'02 整理正文.txt').read_bytes()
            assert sha(data)==r['存本SHA256']
            yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
def target(c):
    return select(c/'chapters-048.csv',K)[0]['来源']
def wikirow(i):return i+35
def positions(c,b):
    l=b.decode().splitlines();url=target(c).split('#')[0]
    for i in range(1,72,2):
        j=wikirow(i);u=l[i-1]
        frame='回避与盘查'if i<=25 else ('林珉受审'if i<=37 else('李永薰报到及换人'if i<=53 else '旁听与错认'))
        yield [K,1,i,j,j,len(u),sha(u),frame,url+f'#L{j}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'night-{kind}-448.csv')]==[list(map(str,r))for r in lines]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
TRIAL=[(1,42,'冒然','贸然','正篇第六卷317第72行同句作贸然，作参校，不推断作者原字'),
 (21,35,'六七份','六七分','说相似程度，比较选本49行七八分相像'),
 (25,36,'也至于','也不至于','正篇330第70行近句有不，410第42行仍同本篇，依上下文试读'),
 (31,67,'做为','作为','用作介词，正篇410第84行亦作做为，同音不影响朗读'),
 (57,124,'也不也','也不敢','疑犯夸口巡抚也无可奈何，试读，未获异本原字')]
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
def verify(v,p,stage=None,full=False,wiki=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';dest=target(c)
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';chapters=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';chapters=select(c/'chapters-448.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-448.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)

    assert sha(b)==H and len(b)==9250 and length(b)==3063
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==2625 and sha(z)=='9e721cf99d366b3ec11377b93266166e4aee9623eaa67fe98b3e822897a07742'
    assert len(l)==72 and b.endswith('。\n'.encode())
    assert all(bool(x)==bool(i%2)and x.count('“')==x.count('”')for i,x in enumerate(l))
    assert len(set(l[1::2]))==36 and not re.search('[＊*□�]|待续|引唱|图片',s)
    for i,t in [(11,'林珉'),(33,'林珉'),(43,'解除了锁定'),(49,'七八分相像'),(57,'老子叫林铭'),(65,'姐夫'),(69,'拽门冲了出来'),(71,'看客')]:
        assert t in l[i]
    assert chapters==select(c/'chapters-048.csv',K)==select(ROOT/'chapters-448.csv',K)
    assert len(chapters)==1 and [q.name for q in folder.glob('*.txt')]==['001.txt']
    assert (folder/'001.txt').read_bytes()==b
    assert list(chapters[0].values())==[K,'1','夜审（现存段）','1','71','3063',H,dest]
    for label,h in [('compare', '146c014ae11b038a4fcc10d5eb7edacbc5427934c5f82b25d4e2181b86650576'), ('lines', '31acd67d77dfc729845d0d1dcc8f9e9360208b29c65178763258db52e7b82f58'), ('main', 'f08ea309fa00d0b8bf93774cdbccd9160b98c376eaa9b1456939d9cf64c22f3d'), ('receipts', '08b85373b72674142397e67adce2e14455898a6593f5ad1e84cf1b2e6a0ae8a0'), ('trial', 'fc1886bfe35741033dddff89622718430bc99edb3482b94bbba3d0ecb526667b')]:
        assert sha((ROOT/f'night-{label}-448.csv').read_bytes())==h,label
    pairs=read(ROOT/'night-compare-448.csv')
    assert [list(q.values())for q in pairs[:18]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',positions(c,b))and proof('trial',trial(b))
    wh=select(c/'witnesses-048.csv',K)
    assert [q['SHA256']for q in select(ROOT/'witnesses-448.csv',K)]==[H,H,wh[1]['SHA256']]
    author,=[r for r in select(c/'annex-027.csv','S0474')if r['顺序']=='5']
    assert author['来源'].endswith('#pid532399733')
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-448.csv',K)}
    assert refs=={'L2290/2848':(2625,2625),'W'+NAME:(2625,2625),K:(2625,2625),'R0006/0317':(90,55),'R0006/0318':(97,55),'R0006/0330':(70,24),'R0006/0410':(453,110)}
    unions={};mx={};books={}
    for q in read(ROOT/'night-main-448.csv'):
        key=q['正篇章号'];i,j,n=[int(q[t])for t in ('选本归一偏移','正篇归一偏移','连续字数')]
        assert n>=15 and 0<=i<=len(z)-n
        unions.setdefault(key,set()).update(range(i,i+n));mx[key]=max(mx.get(key,0),n)
        if wiki:
            ref='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
            if key not in books:books[key]=blob(wiki,ref,'content/'+key[1:]+'.md')
            assert sha(books[key])==q['正篇文件SHA256']
            y=norm(books[key].decode().split('---',2)[-1])
            assert z[i:i+n]==y[j:j+n]
    assert len(unions)==4 and all((len(u),mx[k])==refs[k] for k,u in unions.items())
    prior,=select(c/'overlap-048.csv',K)
    assert len(set.union(*unions.values()))==int(prior['归一命中并集'])==647
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert ref=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
        raw=blob(wiki,ref,file)
        assert sha(raw)=='298ec2bd5471ec2aed461161ec628ae797d7e9a8bd92019adbceaf1c2d4bc786'
        w=['']+raw.decode().splitlines()
        assert AUTHOR in w[10]and '3526397159'in w[11] and '三百一十七点五节 夜审'in w[11]
        assert '未完结'in w[26] and '待转正'in w[28]
        assert ('\n'.join(w[36:107])+'\n').encode()==b and norm(raw.decode())[247:247+len(z)]==z
        assert all(not (t and t!='</div>'and t!='[[分类:同人作品]]')for t in w[107:])
        assert '贸然'in books['R0006/0317'].decode().splitlines()[71]
        assert '不至于'in books['R0006/0330'].decode().splitlines()[69]
        assert '也至于'in books['R0006/0410'].decode().splitlines()[41]
    if str(v)!='-':
        d=v/'cloud/048'/K
        for f in ['00 存本.txt','02 整理正文.txt','分章/001.txt','对照/旧页正文.txt']:
            assert (d/f).read_bytes()==b
        assert sha((d/'对照/未完标记.txt').read_bytes())==wh[1]['SHA256']
        pool=v/'library'
        orig,=(pool/'临高启明同人底稿总集/历史底稿/22xx').glob('2290 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2290 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==b for x in [*col,orig])
        note=(v/'cloud/027/S0474/附录/005.txt').read_bytes()
        assert sha(note)==author['SHA256']and AUTHOR in note.decode()and '三体-海人'in note.decode()
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2197 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert {k for k,r in records.items()if any(z in r['作品']for z in KEYS)}=={K,'2520','2518','2519','2278-04'}
        full_project(v,b);corpus(v,p,b)
    print(K,'一件3063字，五处试读逆验，四章累计同文647字。','048、总集、编校、续校、七表及27稿核合。'if str(v)!='-'else'公开核验。','旧页和正篇核合。'if wiki else'','总集3523件、445基线1624组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
