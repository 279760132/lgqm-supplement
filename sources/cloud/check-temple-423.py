"""423 复验。私库或 -、公库、可选暂存分书目录。--all 需私库与420历史。--wiki 与 --north 使用本地镜像，--thread 需 --north。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,gzip,json
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='41495a88d59c30976e28d1874ae8e8c4360404e9'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='2184';CHILD='2184-01';AUTHOR='无心法师'
PART='第一章：掌心雷'
NAME='兖州佛事·掌心雷'
H='0a855c365121d44d94214d6c82011149cf83356be2e7770da2e5c7b2727a6037'
M='99ee845c8ac916e46396e91b2521dfb4b78b8f76e23e581f98047b284a57e0cf'
F='de62648ad23438fe143a955f9d5232e2f6db82a4653145a3241a76b3e97422c8'
P17='7041805f7a5d7983b9fbeb30b8aeeef3cf9ee52dc57d6fedfc16fae768989241'
KEYS=['掌心雷','张英波','清华寺','定真','无妄','无心和尚','无心法师','兖州佛事','733092','兖州','容坦','君山','定慧','兴隆寺']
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
        keys=[t for t in KEYS if t in data.decode('utf-8-sig')]
        if name in ('底稿对照.csv','逐集视频.csv'):
            assert keys==['掌心雷']
            (j,r),=[(j,r)for j,r in enumerate(read(folder/name),2)if '掌心雷'in str(r)]
            assert r['卷号']=='2016' and r['书目']=='道长飞天记' and r.get('分P',r.get('原序'))=='17'
            if name=='底稿对照.csv':assert r['SHA256']==P17 and r['作者']=='崔汉唐'
            else:assert r['BV']=='BV11e1UzVEp6' and r['CID']=='44060836544'
            yield [name,sha(data),1,j,r['卷号'],r['标题'],17,'同题异作，原序17对应归档P17']
        else:
            assert not keys,(name,keys)
            yield [name,sha(data),0,'','','','','未见题名、帖号、署名或特征词']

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
    assert same==[(K,'1',F,0,0,1105)],same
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
    assert len(ref)==1615 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1618 and hits==[('2184',0,0,1105)],hits


def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ['S0098-C','2349','2142','S0853','S0876','2189-03']:
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [CHILD,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if not v:return
    root=v/'library/临高启明同人底稿总集'
    r,=[r for r in read(root/'底稿索引.csv') if r['卷号']=='2016'and r['原序']=='17']
    ref=(root/r['文件']).read_bytes()
    assert sha(ref)==P17==r['SHA256'] and longest(s,norm(ref.decode()))==(3,367,3)
    yield [CHILD,'2016-P17',r['作品']+'·'+r['篇名'],r['作者'],P17,3,367,3]
    r,=select(c/'catalog.csv',K)
    data=(v/'cloud/061'/K/'02 整理正文.txt').read_bytes()
    assert sha(data)==M and data.startswith(b)
    yield [CHILD,K,r['作品'],r['署名'],sha(data),0,0,len(s)]
POSTS=[
 (1,11036246,10,14,54,'原题与全篇，原楼后编辑，依原发文号'),
 (2,11036373,58,62,72,'三条注释、创作缘起及另谢，分见061附录一、四'),
 (10,11037715,120,132,132,'作者说明人物出场'),
 (11,11037721,136,144,144,'作者说明借名'),
 (14,11038298,166,174,174,'作者确认元老身份'),
 (49,11057217,704,712,714,'同意灰机收录的答复，按站点区分'),
 (52,11065997,744,746,796,'第四章762、788行交代身份与劫寺后果，仅作证据')]
def northurl(j,a,z):
    return f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/{j}.md#L{a}-L{z}'
def north(t,tid):
    return ['']+subprocess.check_output(['git','-C',t,'show',NR+f':content/beichao/{tid}.md']).decode().splitlines()
def postdata(thread,n):
    with gzip.open(thread)as f:
        g=next(z for y in f if b'733092'in y for z in [json.loads(y)]if str(z['tid'])=='733092')
    for no,pid,by,start,end,note in POSTS:
        r=g['posts'][no-1]
        assert r['uid']==g['author'] and r['pid']==pid and AUTHOR+' 于 '+r['post_time'] in n[by]
        h=re.sub(r'(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',r['content'])
        text=''.join(html.unescape(re.sub(r'<[^>]*>','',h)).split())
        assert ''.join(''.join(n[i].split()) for i in range(start,end+1,2))in text,pid
        yield [CHILD,733092,no,pid,AUTHOR,r['post_time'],by,start,end,sha(r['content']),note,northurl(733092,by,end)]
def target(c):
    r,=[x for x in select(c/'chapters-061.csv',K)if x['顺序']=='1']
    assert r['SHA256']==H and r['分件名']==PART and r['来源'].endswith('#L37-L115')
    return r['来源'].split('#')[0]+'#L37-L88'
OLD=[37,40,42,44,46,48,50,52,54,56,58,62,66,70,72,76,78,80,84,86,88]
def positions(c,b,w=None,n=None):
    l=b.decode().splitlines();url=target(c).split('#')[0]
    for j,i in enumerate(OLD):
        a=1+2*j;u=l[a-1];m=a+13
        assert u and not l[a]
        if w:assert w[i].strip('=')==u
        if n:assert n[m]==u
        yield [CHILD,a,i,m,11036246,len(u),sha(u),url+f'#L{i}',northurl(733092,m,m)]
TRIAL=[
(9,5,'一遍','一边','与同句后一边呼应，两动作同时进行'),
(15,24,'捣鼓写','捣鼓些','所指是耕田种菜的活计，些作不定量词'),
(17,49,'才买','采买','寺中委托兄弟二人代办采购'),
(21,67,'事例再前','事例在前','回指三师兄此前一事'),
(31,22,'观念','关念','上句担心无心受害，按同音的关心惦念理解'),
(35,150,'锁了贴了告示锁了寺门','贴了告示，锁了寺门','第7行先报张贴告示再报查验门锁。按此前后次序停顿，不复读前一个锁了'),
(35,176,'偷到','偷盗','前称偷钱财，后改明抢，语义对举')]
def trial(b):
    l=b.decode().splitlines(keepends=True);steps=[]
    # 同一行从右向左试校，保证原列号可用。按相反顺序回退，恢复原字节。
    for no,(j,col,a,z,why)in enumerate(sorted(TRIAL,key=lambda t:(t[0],-t[1])),1):
        t=l[j-1];i=col-1;assert t[i:i+len(a)]==a
        before=sha(''.join(l));l[j-1]=t[:i]+z+t[i+len(a):];after=sha(''.join(l))
        steps.append((j,i,a,z))
        yield [CHILD,no,j,col,OLD[(j-1)//2],j+13,a,z,why,before,after]
    for j,i,a,z in reversed(steps):
        t=l[j-1];assert t[i:i+len(z)]==z
        l[j-1]=t[:i]+a+t[i+len(z):]
    assert ''.join(l).encode()==b

def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'temple-{kind}-423.csv')]==[list(map(str,r))for r in lines]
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
        folder=parent/'chapters';row,=select(c/'chapters-423.csv',CHILD)
        data=select(c/'catalog.csv',CHILD)+select(c/'ready.csv',CHILD);assert len(data)==2
        now,=select(p/'production/list.csv',CHILD)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',CHILD)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-423.csv',CHILD)
        assert x['整理SHA256']==H and x['归一SHA256']==sha(norm(b.decode()))
    assert [r.name for r in folder.glob('*.txt')]==['001.txt']
    assert (folder/'001.txt').read_bytes()==b and sha(b)==H and len(b)==3688
    s=b.decode();l=s.splitlines();z=norm(s)
    assert length(b)==1226 and len(z)==1105 and sha(z)=='30533d0d929f1ee34e5047109e4f6a84ab42e775dd51b378be57cfb613cd2777'
    assert len(l)==42 and b.endswith(b'\n\n') and l[0]==PART
    assert all(bool(x)==bool(i%2)and x.count('“')==x.count('”')for i,x in enumerate(l,1))
    assert '多年后' in l[40] and l[40].endswith('莞尔。') and not re.search('[＊*□�]|未完|待续|引唱|图片',s)
    assert list(row.values())==[CHILD,'1',PART,'1','42','1226',H,dest]
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    for label,h in [('lines','afbf7c9bf1105f1549ac78802c369b720b00f4abe8c628f3d73949fdee020d3d'),('posts','fabc8eed402cfdcd2296588578b2291da802ba754011c483ca7cfc3a532928b9'),('trial','9d11145010b02d94f42d1367752cc4c13f8da4b22d3e6a764e891a40c24481a0'),('compare','b060f7c3ef053b0d158c292118b9bb3ca09384a44ebbd1932f61824911bbb634'),('receipts','3157d0818081916f9ba2be55426cf5fb2e4f98d0ca357fba369e596f9f41472f')]:
        assert sha((ROOT/f'temple-{label}-423.csv').read_bytes())==h,label
    pairs=read(ROOT/'temple-compare-423.csv')
    assert [list(q.values())for q in pairs[:6]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',positions(c,b))and proof('trial',trial(b))
    wh={r['版本']:r['SHA256']for r in select(c/'witnesses-061.csv',K)}
    ah={r['顺序']:r['SHA256']for r in select(c/'annex-061.csv',K)}
    assert wh['北朝第1章']==sha(b[:-1])
    assert ah['1']=='a51efb590185f2be75bc4068eb0bd95fd4c10661b587b67c422c48f9fb8ff449'
    assert ah['4']=='9e8485709600447795e87436866c4bc4e3581eabe7def4fe802088b18761a179'
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert re.fullmatch('[0-9a-f]{40}',ref)
        a=['']+subprocess.check_output(['git','-C',wiki,'show',ref+':'+file]).decode().splitlines()
        assert AUTHOR in a[7]and '733092' in a[8]and '未完结'in a[26]
        assert '第二章'in a[116] and '张英波元老'in a[233]and '容坦兄弟'in a[256]
        assert proof('lines',positions(c,b,a))
        assert [i for i in range(40,89)if a[i]]==OLD[1:]
    if t:
        n=north(t,733092)
        assert all(n[by].startswith(AUTHOR+' 于 ') for _,_,by,*rest in POSTS)
        assert '出场方式'in n[132]and '名字拿来用'in n[144]and n[174]=='元老'
        assert 'WIKI'in n[684] and '欢迎收录'in n[712]
        assert '张英波元老' in n[762] and '容坦兄弟' in n[788]
        assert proof('lines',positions(c,b,None,n))
        assert ('\n'.join(n[14:55])+'\n\n').encode()==b
        assert sha('\n'.join(n[62:71])+'\n')==ah['1'] and sha(n[72]+'\n')==ah['4']
    if thread:assert t and proof('posts',postdata(thread,n))
    if str(v)!='-':
        d=v/'cloud/061/2184'
        assert (d/'分章/001.txt').read_bytes()==b
        fulltext=(d/'02 整理正文.txt').read_bytes()
        assert sha(fulltext)==M and fulltext.startswith(b)
        raw=(d/'00 存本.txt').read_bytes()
        assert sha(raw)==F and raw.startswith(b)
        for f in ('旧页','北朝第1章','北朝第4章','北朝733092第58行起'):
            assert sha((d/'对照'/(f+'.txt')).read_bytes())==wh[f]
        assert (d/'对照/北朝第1章.txt').read_bytes()+b'\n'==b
        assert proof('lines',positions(c,b,['']+(d/'对照/旧页.txt').read_text().splitlines()))
        a=(d/'附录/001.txt').read_bytes()
        assert sha(a)==ah['1'] and raw.startswith(b+a) and sha((d/'附录/004.txt').read_bytes())==ah['4']
        pool=v/'library'
        orig,=(pool/'临高启明同人底稿总集/历史底稿/21xx').glob('2184 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/未完或缺文/2184 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==raw for x in [*col,orig])
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=subprocess.check_output(['git','-C',p,'show',BASE+':production/list.csv'])
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert CHILD not in records and len(records)==2191
        assert records[K]['可开始制作']=='否' and records[K]['版本指纹']==M[:12]
        assert records[K]['已生成音频']=='未见'
        assert records['2016']['已生成音频']=='是'and records['2016']['BV']=='BV11e1UzVEp6'
        assert not any(H.startswith(r['版本指纹'])for r in records.values() if len(r['版本指纹'])>=12)
        assert {k for k,r in records.items()if re.search('禅寺|法师|兖州|掌心雷|道长飞天|无心|定慧|张英波|君山|寺院|兴隆寺|清华寺',r['作品'])}=={'2184','2016'}
        full_project(v,b);corpus(v,p,b)
    print(CHILD,'1226字，七处试读回退通过。','061、总集、编校、续校、七表和2016分P17核合。'if str(v)!='-'else'公开核验。','原书库核合。'if wiki else'','北朝七楼核合。'if thread else'','总集3523件、420基线1618组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path);a.add_argument('--thread','--threads',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north,arg.thread)
