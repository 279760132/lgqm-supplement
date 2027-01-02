"""416 复核。私库或 -、公库、可选暂存分书目录。--all 需私库与413历史，--thread 需 --north。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,gzip,json
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='cadd44631b7a620822b4c5a2c7a9db51e963e89b'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='2233';CHILD='2233-10';AUTHOR='真红骑士'
NAME='南明黄昏·大阶梯事件（1639年上访篇）'
H='fe59c96137a6444b23205847e38c074d00b91f184cb3c87cf71a8ed8b48c6bce'
M='dae9fd76af565ffff58908b3f89dda93db733ac0bddd8ecdaa5a389166e083d9'
F='2a7b49361ccb89923d342291fac5bd064140a1ee8f09a7540c9f76f009cf0505'
KEYS=[AUTHOR,'大阶梯事件','秋赋案','南明黄昏','南明的黄昏','秋赋在即','裔凡','九门提督孙元化','秋粮案','522458','大阶梯广场','南京政事堂镇压儒生']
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

def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not any(t in data.decode('utf-8-sig')for t in KEYS)
        yield [name,sha(data),0]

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
    assert same==[('2229','1','f39ac80917abe4487f26f3d810faa13deaa9f529c3a11669d6bf1785ee13cc31',1465,339,111),(K,'1',F,0,18162,2740)],same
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
    assert len(ref)==1612 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1615 and hits==[('2229',1465,337,111)],hits


def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ['2233-06','2229','2243','2327']:
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [CHILD,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if not v:return
    for k,t in [(K,'023')]:
        r,=select(c/'catalog.csv',k)
        data=(v/'cloud'/t/k/'02 整理正文.txt').read_bytes()
        assert sha(data)==r['存本SHA256']
        yield [CHILD,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]

POSTS=[
(147,5081527,2038,2044,2060,'动员与欠债，正文3至19'),
(149,5083851,2078,2086,2086,'澄清林老爷，非正文'),
(150,5089243,2090,2100,2114,'财税监管分队，正文21至35'),
(153,5090146,2130,2138,2138,'作者解释契卡带队，非正文'),
(154,5090158,2142,2150,2150,'回应读者旧引，多字不补回正文35'),
(159,5094978,2186,2194,2220,'御花园商议，正文37至63'),
(161,5098109,2230,2238,2238,'动机说明，非正文'),
(162,5098135,2242,2248,2248,'动机补述，非正文'),
(165,5098815,2270,2276,2280,'辨明非士子散步，正文65、67。2280指明对应年表，不入读本'),
(167,5101548,2296,2302,2306,'农场安置，正文69至73'),
(184,5264703,2482,2488,2498,'孙元化，正文75至85'),
(189,5329939,2530,2538,2546,'登记与初步平息，正文87至95'),
(190,5329968,2550,2558,2558,'另起秋赋案预告，非正文')]
def northurl(j,a,z):
    return f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/{j}.md#L{a}-L{z}'
def north(t,tid):
    return ['']+subprocess.check_output(['git','-C',t,'show',NR+f':content/beichao/{tid}.md']).decode().splitlines()
def postdata(thread,n):
    with gzip.open(thread)as f:
        g=next(z for y in f if b'522458'in y for z in [json.loads(y)]if str(z['tid'])=='522458')
    for no,pid,by,start,end,note in POSTS:
        r=g['posts'][no-1]
        assert r['uid']==g['author'] and r['pid']==pid and AUTHOR+' 于 '+r['post_time'] in n[by]
        h=re.sub(r'(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',r['content'])
        text=''.join(html.unescape(re.sub(r'<[^>]*>','',h)).split())
        assert ''.join(''.join(n[i].split()) for i in range(start,end+1,2))in text,pid
        yield [CHILD,522458,no,pid,AUTHOR,r['post_time'],by,start,end,sha(r['content']),note,northurl(522458,by,end)]
def target(c):
    r,=[x for x in select(c/'annex-023.csv',K)if x['顺序']=='7']
    assert r['分件名']=='大阶梯事件' and r['SHA256']==H and r['来源'].endswith('#L680-L778')
    return r['来源']
def positions(c,b,old=None,n=None):
    src=target(c).split('#')[0];s=b.decode().splitlines()
    for j in range(1,96,2):
        a=j+(679 if j<37 else 681 if j<65 else 683)
        m=j+next(k for l,k in [(19,2041),(35,2079),(63,2157),(67,2211),(73,2233),(85,2413),(95,2451)] if j<=l)if j>1 else 0
        p=next((pid for no,pid,by,start,end,note in POSTS if start<=m<=end),'')
        if old:
            u=old[a]
            if j==1:u=u.strip('=')
            if j in (37,65,75):u=u.strip(chr(39))
            assert u.replace('[[','').replace(']]','')==s[j-1],j
        if n and m:assert p and ''.join(n[m].split())==''.join(s[j-1].split()),m
        yield [CHILD,j,622+j,a,m or '',p,sha(s[j-1]),src+f'#L{a}',northurl(522458,m,m)if m else '']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'petition-{kind}-416.csv')]==[list(map(str,r))for r in lines]
def verify(v,p,stage=None,full=False,wiki=None,t=None,thread=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';dest=target(c)
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';row,=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',CHILD);assert len(data)==1
    else:
        parent=c/'text'/CHILD
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';row,=select(c/'chapters-416.csv',CHILD)
        data=select(c/'catalog.csv',CHILD)+select(c/'ready.csv',CHILD);assert len(data)==2
        now,=select(p/'production/list.csv',CHILD)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',CHILD)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-416.csv',CHILD)
        assert x['整理SHA256']==H and x['归一SHA256']==sha(norm(b.decode()))
    assert [r.name for r in folder.glob('*.txt')]==['001.txt']
    assert (folder/'001.txt').read_bytes()==b and sha(b)==H and len(b)==8984
    s=b.decode();ls=['']+s.splitlines();z=norm(s)
    assert length(b)==3014 and len(z)==2740 and sha(z)=='bf5ceb4d58603805bc81635d8667e9b857e0830655c3c156dc1446167ac2c60c'
    assert len(ls)==96 and b.endswith(b'\n') and ls[1]=='大阶梯事件'
    assert all(bool(x)==bool(i%2)and x.count('“')==x.count('”')for i,x in enumerate(ls))
    assert ls[95].endswith('秋赋在即。') and not re.search('[＊*□�]|未完|待续|引唱|图片',s)
    assert list(row.values())==[CHILD,'1',ls[1],'1','95','3014',H,dest]
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    for j,col,x in [(15,3,'挑明了了'),(17,34,'极大的的'),(19,12,'高利贷关不上'),(19,32,'林老爷'),(23,44,'已经绝顶'),(23,54,'江南积销案'),(27,11,'江南积销案'),(27,4,'别的的'),(33,4,'财税财税'),(35,9,'豪言'),(87,53,'---。'),(89,43,'既')]:
        assert ls[j][col-1:].startswith(x)
    assert ls[65]=='这次不是士子散步' and z[1461:1576]==norm(ls[67])
    other=(c/'text/2229/manuscript.txt').read_text().splitlines()
    assert other[12].startswith('1640年三月') and other[14].startswith('当年10月6日') and other[16].startswith('次年3月15日')
    assert norm(other[14])[1:112]==z[1465:1576]
    for label,h in [('lines','148ec3edb3a269ac518ca99a1b5957736781c7140635e0d27582e32f02108cde'),('posts','dc6faed710c3dbe6ef3f3c6dafe53602470247dbee699f80ee3ee6ce639bb67a'),('compare','c6987a783092878b082e5eda78502f2882cbd88123e036f488b6abede556b825'),('receipts','b5b5abed455dc8cdc1a62cac04aa4e4a6fcab41c2b124b6019fd2793977f141d')]:
        assert sha((ROOT/f'petition-{label}-416.csv').read_bytes())==h,label
    pairs=read(ROOT/'petition-compare-416.csv')
    assert [list(q.values())for q in pairs[:4]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',positions(c,b))
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert re.fullmatch('[0-9a-f]{40}',ref)
        a=['']+subprocess.check_output(['git','-C',wiki,'show',ref+':'+file]).decode().splitlines()
        assert AUTHOR in a[7]and '522458' in a[9]and a[48]==a[750]==ls[67] and a[52].startswith('1640')
        assert not a[716]and not a[746] and a[780]=='</div>'
        assert proof('lines',positions(c,b,a))
    if t:
        n=north(t,522458)
        assert all(n[by].startswith(AUTHOR+' 于 ') for _,_,by,*rest in POSTS)
        assert '林深河'in n[2086]and '好养豪言'in n[2146]and '错别字'in n[2150]and '对应的是这段'in n[2280] and '秋赋案'in n[2558]
        assert proof('lines',positions(c,b,None,n))
        for tid,idx,off,ln in [(104113,70,1461,115),(65746,18,1461,115),(223411,32,1556,17),(32109,16,1465,111)]:
            assert z[off:off+ln] in norm(north(t,tid)[idx]),tid
    if thread:assert t and proof('posts',postdata(thread,n))
    if str(v)!='-':
        old=v/'cloud/023/2233'
        assert (old/'附录/007.txt').read_bytes()==b and sha((old/'02 整理正文.txt').read_bytes())==M
        raw=(old/'对照/旧页引唱位置留空.txt').read_bytes()
        assert sha(raw)=='6a8df4891029f517d6f0fc3dffbc9c2fef50dbee1197f1dff6e3ea4b37fe99b3'
        assert proof('lines',positions(c,b,['']+raw.decode().splitlines()))
        h=(v/'library/临高启明同人底稿总集/历史底稿/22xx/2233 南明黄昏.txt').read_bytes()
        assert sha(h)==F and b''.join(h.splitlines(True)[622:])==b
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=subprocess.check_output(['git','-C',p,'show',BASE+':production/list.csv'])
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert CHILD not in records and len(records)==2188
        assert records[K]['可开始制作']=='否' and records[K]['版本指纹']==M[:12]
        assert all(records[k]['已生成音频']=='未见' for k in ('2233','2233-06','2229','2243','2327'))
        assert not any(H.startswith(r['版本指纹'])for r in records.values() if len(r['版本指纹'])>=12)
        assert {k for k,r in records.items()if re.search('南明黄昏|大阶梯|儒生|秋赋|南明的黄昏',r['作品'])}=={'2233','2233-06','2229'}
        full_project(v,b);corpus(v,p,b)
    print(CHILD,'3014字，48行非空，年表保留。','023、总集、七表核合。'if str(v)!='-'else'公开核验。','原书库核合。'if wiki else'','北朝13楼核合。'if thread else'','总集3523件、413基线1615组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path);a.add_argument('--thread','--threads',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north,arg.thread)
