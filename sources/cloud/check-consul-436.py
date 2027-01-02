"""436复验。私库或 -、公库、可选暂存分书目录。--all 需私库与433历史。--wiki、--north 分别使用原书库、北朝本地镜像。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='6a65022c4a01498e3a27304b846449f8e4a75ede'
K='2775';AUTHOR='集团冲锋侯镜如';NAME='薛若望领事日记选，巴达维亚城笔记'
H='5cb3b31a4e782437d8f80f6c984a4adb4c68c4a38c414b5d4ffca79e458d95cd'
KEYS=['薛若望','集团冲锋侯镜如','巴达维亚','领事','巴城','22620','吧城琐记']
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
    assert same==[(K,'1',H,0,0,2876),('2785','1','c40a76d65f3e0c601d02bd80acb25ea71fdee63d6a39c9543def2a2311e5c158',2175,7884,17)],same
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
    assert len(ref)==1618 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1621 and hits==[('2785',2175,7547,17),('2785-01',2175,4803,17),(K,0,0,2876)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(key,r)for r in read(folder/name) for key,t in r.items() if K in str(t)] if name.endswith('.csv')else[]
        fields=sorted(key for key,_ in matches)
        if name=='逐集视频.csv':
            assert fields==['CID','SHA256','SHA256','SHA256']
            x,=[x for key,x in matches if key=='CID']
            assert x['卷号']=='1010'and x['分P']=='84'and '芳草地'in x['标题']
            note='编号仅为三项SHA256及1010分P84的CID子串'
        elif name=='底稿对照.csv':
            assert fields==['SHA256']
            note='编号仅为一项SHA256子串'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='署名、原帖号、官职、地名和姓名无命中'
        yield [name,sha(data),0,len(matches),note]

def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ['2257','2257-01','2257-02','2367','2785-01']:
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        if k.startswith('2257'):assert '薛若望'in data.decode()
        yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if v:
        for k,tag in [('2156','098'),('2785','009')]:
            r,=select(c/'catalog.csv',k)
            data=(v/'cloud'/tag/k/'02 整理正文.txt').read_bytes()
            assert sha(data)==r['存本SHA256']
            yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]

OLD=[18,20,23,25,27,29,32,35,37,39,41,44,47,49,51,53,55,57,60,63,65,67,69]
def target(c):
    q=select(c/'witnesses-066.csv',K)
    r,=[x for x in q if x['版本']=='旧页题署至分类']
    assert r['来源'].endswith('#L1-L75')
    return r['来源']
def stripwiki(t):
    return re.sub(r'<[^>]*>','',t).replace(chr(39)*3,'').strip('=').strip()
def positions(c,b,w=None):
    l=b.decode().splitlines();url=target(c).split('#')[0]
    if w:
        assert [i for i in range(18,75)if stripwiki(w[i])]==OLD
        assert w[3]==AUTHOR and 'tid=22620&page=1&authorid=11422' in w[8]and NAME in w[8]
        assert '2012-02-23' in w[13] and '2012-02-23'in w[15] and '未完结，已转正'in w[11]
    for j,i in enumerate(OLD):
        a=1+2*j;u=l[a-1]
        if w:assert stripwiki(w[i])==u,i
        yield [K,1+sum(i>=x for x in (32,44,60)),a,i,len(u),sha(u),url+f'#L{i}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'consul-{kind}-436.csv')]==[list(map(str,r))for r in lines]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def matches(x,y):
    pos={}
    for i in range(len(x)-14):pos.setdefault(x[i:i+15],[]).append(i)
    coverage=set();peak=0
    for j in range(len(y)-14):
        for i in pos.get(y[j:j+15],[]):
            if i and j and x[i-1]==y[j-1]:continue
            m=15
            while i+m<len(x)and j+m<len(y)and x[i+m]==y[j+m]:m+=1
            coverage.update(range(i,i+m));peak=max(peak,m)
    return len(coverage),peak,min(coverage)if coverage else None
def verify(v,p,stage=None,full=False,wiki=None,north=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';dest=target(c)
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';chapters=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';chapters=select(c/'chapters-436.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-436.csv',K)
        assert x['整理SHA256']==H and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha(b)==H and len(b)==9471 and length(b)==3186
    s=b.decode();l=s.splitlines();z=norm(s)
    assert len(z)==2876 and sha(z)=='ecec2428e745455944dc1bd2ff0ac876ae377e9eec8b820e414b0afe45e8ffbc'
    assert len(l)==45 and b.endswith('？\n'.encode())and l[0]=='薛若望领事日记选（巴达维亚城笔记）'
    assert all(bool(x)==bool(i%2)and x.count('“')==x.count('”')for i,x in enumerate(l,1))
    assert len(set(l[::2]))==23 and not re.search('[＊*□�]|待续|引唱|图片',s)
    assert '第二年3月底或4月初到任'in l[6]and '4月1日'in l[28] and '4月2日'in l[32]and '宣誓'in l[34]
    assert '4月3日'in l[38]and '4月4日'in l[42] and '参观炮台'in l[44] and l[44].endswith('袁崇焕是你徒弟么？')
    for line,col,t in [(17,219,'JY'),(21,159,'文德肆'),(33,292,'SPQS-'),(39,91,'性质'),(43,10,'佛朗索瓦')]:
        assert l[line-1][col-1:].startswith(t)
    assert [i+1 for i,t in enumerate(l)if '弗朗索瓦'in t]==[29,39,41,45]
    assert chapters==select(c/'chapters-066.csv',K)==select(ROOT/'chapters-436.csv',K)
    assert len(chapters)==4 and sorted(q.name for q in folder.glob('*.txt'))==[f'{i:03}.txt'for i in range(1,5)]
    parts=[]
    for i,(r,(a,end))in enumerate(zip(chapters,[(18,30),(32,42),(44,58),(60,69)]),1):
        raw=(folder/f'{i:03}.txt').read_bytes();parts.append(raw)
        assert sha(raw)==r['SHA256']and length(raw)==int(r['非空白字符'])
        assert int(r['顺序'])==i and r['分件名']==f'（{"一二三四"[i-1]}）'and r['分件名']in raw.decode().splitlines()
        assert r['来源']==dest.split('#')[0]+f'#L{a}-L{end}'
        assert raw==b''.join(b.splitlines(keepends=True)[int(r['起行'])-1:int(r['止行'])])
        assert raw.endswith(b'\n\n')==(i<4)
    assert b''.join(parts)==b
    for label,h in [('compare','f22fcbc9b056c341773ebc98d781728328c755f49011ebb2ae4f109443fb35c4'),('lines','23f873e8ffa68048f27ec257d02e600e3b461ab8e0a21a77bfbba3a50006256c'),('receipts','aaa7bf6d8ff117a4c2508103c2393efa8e2f0291fc1a098df9e1fcf836597b11')]:
        assert sha((ROOT/f'consul-{label}-436.csv').read_bytes())==h,label
    pairs=read(ROOT/'consul-compare-436.csv')
    assert [list(q.values())for q in pairs[:5]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',positions(c,b))
    wh={r['版本']:r['SHA256']for r in select(c/'witnesses-066.csv',K)}
    assert [q['SHA256']for q in select(ROOT/'witnesses-436.csv',K)]==[H,*wh.values()]
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-436.csv',K)}
    assert len(refs)==20 and refs['R0005/0065']==(99,46) and refs['R0007/0053']==(17,17)
    assert refs['2785']==refs['2785-01']==refs['W西加勒比公司']==refs['L2785/3358']==(17,17)
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert ref=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
        raw=blob(wiki,ref,file);w=['']+raw.decode().splitlines()
        assert sha('\n'.join(w[1:76])+'\n')==wh['旧页题署至分类']and proof('lines',positions(c,b,w))
        for key in ('W'+NAME,'W西加勒比公司','R0005/0065','R0007/0053'):
            if key.startswith('W'):other=blob(wiki,ref,'data/wikitext/'+key[1:]+'.txt').decode()
            else:other=blob(wiki,'d0792c9149e555cbb346868e5d5db5d8b63b2bad','content/'+key[1:]+'.md').decode().split('---',2)[-1]
            assert matches(z,norm(other))[:2]==refs[key],key
    if north:
        for key in refs:
            if not key.startswith('N'):continue
            txt=blob(north,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/'+key[1:]+'.md').decode()
            c1,c2,start=matches(z,norm(txt))
            assert (c1,c2)==refs[key]and start==(0 if key in ('N681988','N652460')else 2175),key
            if key=='N681988':assert sha(txt.splitlines()[49]+'\n')==wh['北朝目录']
            if key=='N652460':
                r=txt.splitlines()[1157]
                assert sha(r+'\n')==wh['北朝书单']and AUTHOR in r and '2012/2/25'in r
    if str(v)!='-':
        d=v/'cloud/066'/K
        assert (d/'00 存本.txt').read_bytes()==b==(d/'02 整理正文.txt').read_bytes()
        assert [(d/'分章'/f'{i:03}.txt').read_bytes() for i in range(1,5)]==parts
        for name,h in wh.items():assert sha((d/'对照'/(name+'.txt')).read_bytes())==h
        old=(d/'对照/旧页题署至分类.txt').read_bytes()
        assert proof('lines',positions(c,b,['']+old.decode().splitlines()))
        pool=v/'library'
        orig,=(pool/'临高启明同人底稿总集/历史底稿/27xx').glob('2775 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2775 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==b for x in [*col,orig])
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2194 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否' and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items() if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert {k for k,r in records.items()if re.search('薛若望|巴城|巴达维亚|吧城|领事',r['作品'])}=={K,'2367','2257','2156','S0324','2257-01','2257-02'}
        full_project(v,b);corpus(v,p,b)
    print(K,'日记选一至四，3186字23个非空行。','066、总集、编校、续校、七表及7稿核合。'if str(v)!='-'else'公开核验。','旧页与正篇核合。'if wiki else'','北朝题录及徽铭核合。'if north else'','总集3523件及433基线1621组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north)
