"""440复验。私库或 -、公库、可选暂存分书目录。--all 需私库与437历史。--wiki、--north 分别使用原书库、北朝本地镜像。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='884d40eaf6d905b4cfa556323007c1c2d334f225'
K='2065';AUTHOR='zltts1';NAME='三八节特别篇'
H='c8e343c8c6f787cc41a46539a70274c0de9ce095234a9c47b0abad6f9cf24d59'
KEYS=['三八节','妇女节','2891866229','zltts1','杜雯','移风易俗','钱水延']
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
    assert same==[(K,'1',H,0,0,1104)],same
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
    assert n==1621 and hits==[(K,0,0,1104)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig').casefold()],name
        matches=[(key,r)for r in read(folder/name) for key,t in r.items() if K in str(t)] if name.endswith('.csv')else[]
        fields=sorted(key for key,_ in matches)
        if name=='逐集视频.csv':
            assert fields==['CID','CID','CID','SHA256']
            assert [(r['卷号'],r['分P'])for key,r in matches if key=='CID']==[('1001','35'),('1001','36'),('1010','51')]
            note='编号偶合于一项SHA256及1001分P35、36和1010分P51的CID'
        elif name=='底稿对照.csv':
            assert fields==['SHA256']
            note='编号偶合于一项SHA256'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='署名、原帖号、提案题词和人名均无命中'
        yield [name,sha(data),0,len(matches),note]

def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ['2277','2371','2466','2518','2501','2376','2080']:
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']and r['署名']==AUTHOR
        yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if v:
        for k,tag in [('2156','098'),('2669','097'),('2486','188')]:
            r,=select(c/'catalog.csv',k)
            data=(v/'cloud'/tag/k/'02 整理正文.txt').read_bytes()
            assert sha(data)==r['存本SHA256']and r['署名']==AUTHOR
            yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]

OLD=[33,*range(37,64,2),70,*range(74,83,2),*range(88,95,2)]
def target(c):
    r,=select(c/'review-047.csv',K)
    return r['来源'].split('#')[0]+'#L33-L94'
def positions(c,b,w=None):
    l=b.decode().splitlines();url=target(c).split('#')[0]
    if w:
        assert [i for i in range(33,114)if re.sub(r'<[^>]*>','',w[i]).strip()]==OLD
        assert AUTHOR in w[10] and '2014-02-27'in w[19]and '2014-02-27'in w[20]and '未完结'in w[26]
        assert not w[11].split('=')[-1].strip()and '<hr>'in w[84]
    for j,i in enumerate(OLD):
        a=1+2*j;u=l[a-1]
        if w:assert w[i].strip('=')==u,i
        yield [K,1+(i>=70),a,i,len(u),sha(u),url+f'#L{i}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'meeting-{kind}-440.csv')]==[list(map(str,r))for r in lines]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def north_data(folder):
    for tid,i,num,end in [('613300',1384,684,'题录第684项补原帖号2891866229，前缀“同人第2篇”指该题，不能据此前缀补出第三节'),('652460',1962,526,'书单第526项核同署、日期及未完结状态')]:
        f='content/beichao/'+tid+'.md'
        text=blob(folder,NR,f).decode().splitlines()[i-1]
        assert NAME in text and str(num) in text
        if tid=='613300':assert '2891866229'in text and '同人第2篇'in text
        else:assert AUTHOR in text and '未完结'in text and '2014/2/27'in text
        yield [K,tid,i,num,sha(text+'\n'),end,f'https://github.com/lzjluzijie/beichao/blob/{NR}/{f}#L{i}']
TRIAL=[(15,29,'激励','激烈','修饰赞反双方辩论的程度，与39行作名词的激励区分'),
 (33,34,'面上目无表情','面无表情','马总开口时的神态。可略去重叠的上目二字，另有面上毫无表情等读法，正文保留'),
 (33,41,'说到','说道','后接冒号及马总直接引语'),
 (35,24,'说到','说道','后接冒号及文总直接引语')]
def trial(b):
    l=b.decode().splitlines(keepends=True);steps=[]
    for no,(j,col,a,z,why)in enumerate(sorted(TRIAL,key=lambda t:(t[0],-t[1])),1):
        t=l[j-1];i=col-1;assert t[i:i+len(a)]==a
        before=sha(''.join(l));l[j-1]=t[:i]+z+t[i+len(a):];after=sha(''.join(l))
        steps.append((j,i,a,z))
        yield [K,no,j,col,OLD[(j-1)//2],a,z,why,before,after]
    for j,i,a,z in reversed(steps):
        t=l[j-1];assert t[i:i+len(z)]==z
        l[j-1]=t[:i]+a+t[i+len(z):]
    assert ''.join(l).encode()==b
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
        folder=parent/'chapters';chapters=select(c/'chapters-440.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-440.csv',K)
        assert x['整理SHA256']==H and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha(b)==H and len(b)==3706 and length(b)==1235
    s=b.decode();l=s.splitlines();z=norm(s)
    assert len(z)==1104 and sha(z)=='26d2bba61caead44664713edbb3c5009c1c263e6fec226dd551321336caf95a0'
    assert len(l)==49 and b.endswith('杜雯。\n'.encode())and l[0]=='（一）'and l[30]=='（二）'
    assert all(bool(x)==bool(i%2)and x.count('“')==x.count('”')and x.count('（')==x.count('）')for i,x in enumerate(l,1))
    assert len(set(l[::2]))==25 and not re.search('[＊*□�]|待续|引唱|图片',s)
    assert '三八妇女节'in l[10]and '马总理'in l[32]and '文总长'in l[34]and '钱水延'in l[42]
    assert '反对'in l[44]and '同意'in l[44]and '署名'in l[48]and s.count('杜雯')==1
    assert chapters==select(c/'chapters-047.csv',K)==select(ROOT/'chapters-440.csv',K)
    assert len(chapters)==2 and sorted(q.name for q in folder.glob('*.txt'))==['001.txt','002.txt']
    parts=[]
    for i,(r,(a,end))in enumerate(zip(chapters,[(33,63),(70,94)]),1):
        raw=(folder/f'{i:03}.txt').read_bytes();parts.append(raw)
        assert sha(raw)==r['SHA256']and length(raw)==int(r['非空白字符'])
        assert int(r['顺序'])==i and r['分件名']==f'（{"一二"[i-1]}）'and r['分件名']==raw.decode().splitlines()[0]
        assert r['来源']==dest.split('#')[0]+f'#L{a}-L{end}'
        assert raw==b''.join(b.splitlines(keepends=True)[int(r['起行'])-1:int(r['止行'])])
        assert raw.endswith(b'\n\n')==(i==1)
    assert b''.join(parts)==b
    for label,h in [('compare','26780e1cc92aed24bf460d63b9624d0e505840ecda332411417281230001bb1c'),('lines','2f4a90f8fde6f82ce1100dabe4669d3725b069378c70a4778149aa74cd1f9a41'),('north','3925e4b27c1027ab887b8f7773f9d6b334636888741abf5c2fb8b6620859693b'),('receipts','5563fcba0feee6c3e4c67ffc9baafdb4515a3db0e0d9b6b3259a3aacf9bcad7c'),('trial','74e9bc75c21cf28f219b55c584210f67ac9c2e154097904b6d40538b923da2a2')]:
        assert sha((ROOT/f'meeting-{label}-440.csv').read_bytes())==h,label
    pairs=read(ROOT/'meeting-compare-440.csv')
    assert [list(q.values())for q in pairs[:7]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',positions(c,b))and proof('trial',trial(b))
    wh={r['版本']:r['SHA256']for r in select(c/'witnesses-047.csv',K)}
    assert [q['SHA256']for q in select(ROOT/'witnesses-440.csv',K)]==[H,*wh.values()]
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-440.csv',K)}
    assert refs=={'L2065/2620':(1104,1104),'W'+NAME:(1102,685),K:(1104,1104)}
    spans=[(37,63,3,29),(74,82,33,41),(88,94,43,49)]
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert ref=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
        raw=blob(wiki,ref,file);w=['']+raw.decode().splitlines()
        assert proof('lines',positions(c,b,w))
        for a,end,i,j in spans:
            assert sha('\n'.join(w[a:end+1])+'\n')==wh['旧页-'+str(a)]
        old=norm(raw.decode())
        for i,j,n in [(1,206,685),(687,941,224),(911,1167,193)]:
            assert z[i:i+n]==old[j:j+n]
    if north:assert proof('north',north_data(north))
    if str(v)!='-':
        d=v/'cloud/047'/K
        assert (d/'00 存本.txt').read_bytes()==b==(d/'02 整理正文.txt').read_bytes()
        assert [(d/'分章'/f'{i:03}.txt').read_bytes() for i in range(1,3)]==parts
        for a,end,i,j in spans:
            name='旧页-'+str(a)
            data=(d/'对照'/(name+'.txt')).read_bytes()
            assert sha(data)==wh[name] and data.decode().splitlines()==l[i-1:j]
        pool=v/'library'
        orig,=(pool/'临高启明同人底稿总集/历史底稿/20xx').glob('2065 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2065 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==b for x in [*col,orig])
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2194 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否' and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items() if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert {k for k,r in records.items()if re.search('三八|妇女节|杜雯|特别篇',r['作品'])}=={K,'2277','2625','S0473','S0568'}
        full_project(v,b);corpus(v,p,b)
    print(K,'两节1235字25行，四处试读已逆验。','047、总集、编校、续校、七表及同署十稿核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','北朝双目录核合。'if north else'','总集3523件及437基线1621组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north)
