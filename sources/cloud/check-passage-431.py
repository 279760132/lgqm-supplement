"""431 复验。私库或 -、公库、可选暂存分书目录。--all 需私库与428历史。--wiki 使用本地原库镜像。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='af6ed0c08798195d13428e3b514c3dc3eca60deb'
K='2080';AUTHOR='zltts1';NAME='东方见闻录（节选）'
H='914aa037fd37701b7d496c535852ed8f3b6273695e00eb24150922fd3eada46a'
F='e61992f53a6fb0b83f1617de32fd651b5cb407637a6a40df36c2d116eb8e40bf'
A='1455e819d65fa5a178f36b1e89df2e3a362cfab9e567a49b0bbd27cc7adae6e3'
KEYS=['zltts1','东方见闻录','崖山灯塔','天字码头','4372772611','4394513614','意大利神甫的中国游记']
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
    assert same==[(K,'1',F,0,0,2921)],same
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
    assert n==1621 and hits==[(K,0,0,2921)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        keys=[t for t in KEYS if t in data.decode('utf-8-sig').casefold()]
        assert not keys,(name,keys)
        matches=[k for r in read(folder/name) for k,t in r.items() if K in str(t)] if name.endswith('.csv')else[]
        assert matches==['SHA256']*(5 if name in ('底稿对照.csv','逐集视频.csv')else 0)
        yield [name,sha(data),0,len(matches),'号码仅见于摘要，未命中书名、人物身份、署名、两帖号或特征词'if matches else'书名、人物身份、署名、两帖号、特征词无命中']

def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ['2277','2371','2466','2518','2501','2376','2300']:
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if not v:return
    for k,tag in [('2728','031'),('2065','047'),('2300-02','051'),('2669','097'),('2156','098'),('2486','188')]:
        r,=select(c/'catalog.csv',k)
        data=(v/'cloud'/tag/k/'02 整理正文.txt').read_bytes()
        if k=='2156':
            lines=['']+data.decode().splitlines()
            assert '郑芝龙'in lines[3] and '陈华民'in lines[237] and '李尚堂'in lines[243]and '厦门已经完了'in lines[245]
            assert not any(t in data.decode()for t in ('天字码头','崖山灯塔','意大利神甫'))
        if k=='2728':assert '南京' in data.decode() and '弗朗切斯科'in data.decode()
        yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]

OLD=[37,39,41,45,47,49,51,57,61,63,65,67,74,78,80,82,84,86,88,90,92,94,96,102,106,108,110,112,114,116,118,122,126,128,130,132,134,136,138,140,153,157,159,161,163]
def target(c):
    r,=select(c/'witnesses-053.csv',K)
    assert r['版本']=='旧页37' and r['来源'].endswith('#L37-L163')
    return r['来源']
def stripwiki(t):
    return re.sub(r'<[^>]*>','',t).replace(chr(39)*3,'').replace('{{quote|','').removesuffix('}}').strip('=').strip()
def positions(c,b,w=None):
    l=b.decode().splitlines();url=target(c).split('#')[0]
    if w:
        assert [i for i in range(37,164)if stripwiki(w[i])]==OLD
    for j,i in enumerate(OLD):
        a=1+2*j;u=l[a-1]
        if w:assert stripwiki(w[i])==u,i
        yield [K,1+sum(i>=x for x in (57,74,102,153)),a,i,len(u),sha(u),url+f'#L{i}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'passage-{kind}-431.csv')]==[list(map(str,r))for r in lines]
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
        folder=parent/'chapters';chapters=select(c/'chapters-431.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-431.csv',K)
        assert x['整理SHA256']==H and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha(b)==H and len(b)==9719 and length(b)==3234
    s=b.decode();l=s.splitlines();z=norm(s)
    assert len(z)==2921 and sha(z)=='f62a08cf76e294b2450e7a9cf0b91caf827f2323a2fafa339ac3718cd2860248'
    assert len(l)==89 and b.endswith('。'.encode()+b'\n') and l[0]=='新东方见闻录'
    assert all(bool(x)==bool(i%2)and x.count('“')==x.count('”')for i,x in enumerate(l,1))
    assert len(set(l[::2]))==45 and not re.search('[＊*□�]|未完|待续|引唱|图片',s)
    assert '报了名'in l[6]and '此处省去一万字'in l[8] and '巴达维亚'in l[10] and '巴达维亚'in l[16]
    assert '崖山灯塔'in l[36]and '虎门要塞'in l[56]and '我此程的目的地--天字码头'in l[88]
    assert chapters==select(c/'chapters-053.csv',K)==select(ROOT/'chapters-431.csv',K)
    assert len(chapters)==5 and sorted(q.name for q in folder.glob('*.txt'))==[f'{i:03}.txt'for i in range(1,6)]
    parts=[]
    for i,(r,(a,z))in enumerate(zip(chapters,[(37,55),(57,72),(74,100),(102,140),(153,163)]),1):
        raw=(folder/f'{i:03}.txt').read_bytes();parts.append(raw)
        assert sha(raw)==r['SHA256'] and length(raw)==int(r['非空白字符'])
        assert int(r['顺序'])==i and f'（{"一二三四五"[i-1]}）'in raw.decode().splitlines()
        assert r['来源']==dest.split('#')[0]+f'#L{a}-L{z}'
        assert raw==b''.join(b.splitlines(keepends=True)[int(r['起行'])-1:int(r['止行'])])
        assert raw.endswith(b'\n\n')==(i<5)
    assert b''.join(parts)==b
    for label,h in [('compare','d09323f9ed7b8f7bae763e76099726b14b6b328396b73ddcd1576971f9d9d46f'),('lines','16b316e8d429be8d6fc0e172e567bfbb1af36d56762134ee1616d15722f07fff'),('receipts','34badd858de893c0d9af972826c72687c079b3d124260932f19d9ed6346c05c9')]:
        assert sha((ROOT/f'passage-{label}-431.csv').read_bytes())==h,label
    pairs=read(ROOT/'passage-compare-431.csv')
    assert [list(q.values())for q in pairs[:7]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',positions(c,b))
    wh,=select(c/'witnesses-053.csv',K)
    assert [q['SHA256']for q in select(ROOT/'witnesses-431.csv',K)]==[H,wh['SHA256'],A]
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert ref=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
        w=['']+subprocess.check_output(['git','-C',wiki,'show',ref+':'+file]).decode().splitlines()
        assert AUTHOR in w[10]and '4372772611'in w[11]and '4394513614'in w[12]
        assert '2016-02-25' in w[20] and '2016-03-06'in w[21] and not w[27].split('=')[1].strip()
        assert sha(w[170]+'\n')==A and '坑挖深'in w[170]
        assert sha('\n'.join(w[37:164])+'\n')==wh['SHA256']and proof('lines',positions(c,b,w))
        assert [i for i in range(164,193) if stripwiki(w[i])]==[170]
    if str(v)!='-':
        d=v/'cloud/053'/K
        assert (d/'00 存本.txt').read_bytes()==b==(d/'02 整理正文.txt').read_bytes()
        assert [(d/'分章'/f'{i:03}.txt').read_bytes() for i in range(1,6)]==parts
        old=(d/'对照/旧页37.txt').read_bytes()
        assert sha(old)==wh['SHA256']and proof('lines',positions(c,b,['']*37+old.decode().splitlines()))
        pool=v/'library'
        orig,=(pool/'临高启明同人底稿总集/历史底稿/20xx').glob('2080 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2080 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==b for x in col)
        for x in col:
            ann=x.with_name('03 附录.txt').read_bytes()
            assert sha(ann)==A and b+b'\n'+ann==orig.read_bytes()and sha(orig.read_bytes())==F
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=subprocess.check_output(['git','-C',p,'show',BASE+':production/list.csv'])
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2194 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否' and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items() if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert {k for k,r in records.items()if '见闻录'in r['作品']}=={K,'2300','2300-02','1001'}
        full_project(v,b);corpus(v,p,b)
    print(K,'五节3234字，旧页45行逐项映射。','053、总集、编校、续校、七表及13稿核合。'if str(v)!='-'else'公开核验。','原书库核合。'if wiki else'','总集3523件及428基线1621组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
