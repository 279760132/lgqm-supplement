"""475复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与472历史。--wiki 另核本地原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='adb2d7a1729851ef0ffc588a8ff403fd554bac7a'
K='2618';AUTHOR='look234';NAME='王者之霸'
H='5b895c154cc4a83a25640f4bebe102d35d6cc4fdec1e66e22c9af0a03e1d21aa'
A='34222a320dbc87cf8f81b3bb55cacc7d4de5a4f5a65f52b82d5e1d8b72806fcc'
F='654cba96d7c075fb8ea58592e98fb2564ad3c63ba29055d5d83d62434dd8fa63'
G='8d619d8085326a6b753e831623930c4aa3b551e1e258090b6ea2b15e96b4f33a'
W='30b245794fa383f577692d7c0e518286a1c5ec65601116afbb3076f2b5956c2b'
WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
KEYS=[NAME,AUTHOR,'136640','2394762612','飞鱼呼叫','龙头已斩首','中左所洋面','高雄海面']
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
    assert same==[(K,'1',G,0,0,3631)],same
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
    assert len(ref)==1635 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1638 and hits==[(K,0,0,3631)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(key,r)for r in read(folder/name)for key,t in r.items() if K in str(t)]if name.endswith('.csv')else[]
        if name=='逐集视频.csv':
            assert sorted((k,r['卷号'],r['分P'])for k,r in matches)==[('SHA256','1003','1'),('SHA256','2013','38')]
            note='1003第1、2013第38分P的摘要偶含编号'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='题名、作者、北朝及贴吧帖号、地名和剧情关键词均未命中'
        yield [name,sha(data),0,len(matches),note]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def compare(p,v,b):
    c=p/'sources/cloud'
    for key in ['S0920','2247','N0081','2030']:
        if key=='2030' and not v:break
        r,=select(c/'catalog.csv',key)
        data=((v/'cloud/098/2030/02 整理正文.txt')if key=='2030'else c/'text'/key/'manuscript.txt').read_bytes()
        assert sha(data)==r['存本SHA256']
        yield [K,key,r['作品'],r['署名'],sha(data),*longest(norm(b.decode()),norm(data.decode()))]
def target(c):
    return select(c/'chapters-034.csv',K)[0]['来源'].split('#')[0]+'#L12-L44'
def wikirow(i):
    return i+24 if i<=5 else i+26
def positions(c,b,a):
    url=target(c).split('#')[0]
    wiki=select(c/'witnesses-034.csv',K)[0]['来源']
    marks=['叙事开端','计划之一','计划之二','中左所出海','郑芝龙处境','收到消息','进一步消息','决定出动','临高筹备','船队出发回报','高雄海面','前锋船长视角','北炜和吕洋','转回郑芝龙','郑芝龙结局','呼应出发回报','作者后记']
    for n,(t,mark)in enumerate(zip(b.decode().splitlines()[::2]+[a.decode().strip()],marks,strict=True)):
        i=1+2*n;j=wikirow(i)if i<=31 else 61
        yield [K,'正文'if i<33 else '附录',i if i<33 else 1,i,j-24,j,j-13,len(''.join(t.split())),sha(t),t.count('“'),mark,url+f'#L{j-13}',wiki+f'#L{j}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'voyage-{kind}-475.csv')]==[list(map(str,r))for r in lines]
def northposts(north,threads):
    import gzip,json
    with gzip.open(threads,'rb')as f:
        doc=next(json.loads(t)for t in f if re.search(rb'"tid":\s*136640\b',t[:1200]))
    d=['']+blob(north,NR,'content/beichao/136640.md').decode().splitlines()
    assert len(doc['posts'])==43 and doc['title']==NAME+'（同人原创，可随意使用而无需通告）'
    for i,post in zip([q for q,z in enumerate(d)if '于 'in z and '发表了：'in z],doc['posts'],strict=True):
        if not d[i].startswith(AUTHOR+' 于 '):continue
        assert d[i]==AUTHOR+' 于 '+post['post_time']+' 发表了：'and post['uid']==doc['author']
        j=next((n-2 for n in range(i+1,len(d))if d[n]=='---------'),len(d)-1)
        if i==10:
            assert all(t in post['content']for t in [*d[12:17:2],*d[20:45:2],d[48]])
        note={10:'原题、正文及停笔说明',152:'作者说明写作缘由及转正态度',502:'另提构想，未写成续篇'}.get(i,'回应讨论，非后续叙事')
        yield [K,'136640',post['pid'],AUTHOR,post['post_time'],i,j,sha(post['content']),sha('\n'.join(d[i:j+1])+'\n'),note,f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/136640.md#L{i}-L{j}']
TRIAL=[(5,1,'于此同时','与此同时','两项计划并行，按固定搭配试校'),
 (11,1,'正这','正值','后接忧虑难安之时，句首表时间，亦可存疑'),
 (23,47,'地的','地','同句前置状语重复助词，试读一次'),
 (23,95,'地的','地','同段相同状语两见，均保留原字，另试读一次'),
 (23,126,'作到','做到','承前做梦，按同音试校'),
 (23,138,'发下','发现','承手下禀报、下句看船，按语境试校')]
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
        folder=parent/'chapters';chapters=select(c/'chapters-475.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-475.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    a=(stage/'附录/001.txt' if stage else parent/'annex/001.txt').read_bytes()
    assert sha(a)==A and length(a)==137 and a.count(b'\n')==1 and a.endswith(b'\n')
    assert sha(b)==H and length(b)==3994 and len(b)==11991 and b.endswith(b'\n')
    assert chapters==select(c/'chapters-034.csv',K)==select(ROOT/'chapters-475.csv',K)
    assert sorted(q.name for q in folder.glob('*.txt'))==['001.txt','002.txt','003.txt']
    parts=[(folder/f'{i:03}.txt').read_bytes()for i in range(1,4)]
    assert b''.join(parts)==b
    for i,(part,r,span)in enumerate(zip(parts,chapters,[(12,16),(20,32),(34,44)],strict=True),1):
        assert part==b''.join(b.splitlines(keepends=True)[int(r['起行'])-1:int(r['止行'])])
        assert [str(i),sha(part),str(length(part))]==[r['顺序'],r['SHA256'],r['非空白字符']]
        assert r['来源']==dest.split('#')[0]+f'#L{span[0]}-L{span[1]}'
    annex=select(ROOT/'annex-475.csv',K)
    assert annex==select(c/'annex-034.csv',K)
    if stage:assert read(stage/'附录目录.csv')==annex
    assert annex[0]['SHA256']==A and annex[0]['来源']==dest.split('#')[0]+'#L48'
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==3631 and sha(z)=='8dc394832372ad27c03f271f50dc065d5218f8e0f1e206bfbb9f9c222c3036e9'
    assert len(l)==32 and len(set(l[1::2]))==16 and all(bool(t)==bool(i%2)for i,t in enumerate(l))
    assert all(t.count('“')==t.count('”')and t.count('（')==t.count('）')for t in l)
    assert s.count('“')==30 and s.count('（')==4 and not re.search('[＊*□�]|待续|引唱|图片',s)
    for i,t in [(1,'王者之霸'),(7,'中左所洋面'),(19,'准备烟火'),(21,'高雄海面'),(27,'此人正是郑芝龙'),(29,'魂归故里'),(31,'烟火可释放')]:assert t in l[i]
    assert all(x in a.decode()for x in ['写出了一篇','后面的海战和陆战','没有写出','搁置此处不写','随意续写或另起炉灶'])
    f=b+b'\n'+a
    sep=('—'*40+'\n\n').encode()
    g=parts[0]+sep+parts[1]+parts[2]+b'\n'+sep+a
    assert sha(f)==F and length(f)==4131 and sha(g)==G and length(g)==4211
    refs=select(ROOT/'witnesses-475.csv',K)
    assert [q['SHA256']for q in refs]==[H,F,A,G,W,'216bffa07d0518dca4ce70b7c12c4581335bcbb51057082c522b5dc891f9483a']
    assert refs[-2:]==select(c/'witnesses-034.csv',K)
    links=select(p/'sources/links.csv',K)
    assert all(any(r['署名或账号']==AUTHOR and x in r['入口']for r in links)for x in ['2394762612','136640'])
    for label,h in [('compare', '44561a09d076e91cac8f5f827c8ba225a1d6dc1e296a092736614f3e92240ee9'), ('hits', '7e421dbef8d4ee0d7fd238a510b0c4781c85618ac89f5f3a2a1c031e637b62f7'), ('lines', '1fc7732a14ed5f9d815b225220e55cf5d83882cc9fe5a0b45aec1808058e02e9'), ('posts', '6ac6e4a2ae18ac51af6f14cbf43bedd24bfaa554408952b582c64337da30d372'), ('receipts', '4d1b85c8287cbaf6a821837abd8f2accfbc854b2cc29e49e2619587f5150832f'), ('trial', '32ffb636ec87504b49cbc775144bc46a27afb5083fda3aefdf8f3d075ea51827')]:
        assert sha((ROOT/f'voyage-{label}-475.csv').read_bytes())==h,label
    assert proof('lines',positions(c,b,a))and proof('trial',trial(b))
    assert [list(r.values())for r in read(ROOT/'voyage-compare-475.csv')[:3]]==[list(map(str,q))for q in compare(p,None,b)]
    hits=read(ROOT/'voyage-hits-475.csv')
    books={K:z,'L2618/3187':norm(g.decode())}
    if wiki:
        raw=blob(wiki,WR,'data/wikitext/'+NAME+'.txt');assert sha(raw)==W
        w=['']+raw.decode().splitlines()
        assert w[4]==AUTHOR and 'tid=136640'in w[10]and '可随意使用而无需通告'in w[10]
        assert w[15]=='完结，待转正。'and '2013-6-13'in w[17] and '2013-6-13'in w[19]
        assert w[25:62]==g.decode().splitlines()
        books['W'+NAME]=norm(raw.decode())
    if north:
        raw=blob(north,NR,'content/beichao/136640.md').decode();d=['']+raw.splitlines()
        assert sha('\n'.join(d[4:49])+'\n')==refs[-1]['SHA256']
        assert '同人原创，可随意使用而无需通告'in d[4]and AUTHOR in d[10]
        assert d[12:17]+['']+d[20:45]==l[1:] and d[48]+'\n'==a.decode()
        assert '一口气写出来'in d[166]
        for r in read(ROOT/'voyage-posts-475.csv'):
            i,j=int(r['署名行']),int(r['止行'])
            assert sha('\n'.join(d[i:j+1])+'\n')==r['备份段含末LF的SHA256']
        books['N136640']=norm(raw)
    if threads:assert north and proof('posts',northposts(north,threads))
    overlap={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-475.csv',K)}
    assert overlap=={k:(3631,3631) for k in [K,'L2618/3187','W'+NAME,'N136640']}
    assert {r['对照']for r in hits}==set(overlap)and len(hits)==4
    for r in hits:
        k=r['对照'];i,j,n=[int(r[x])for x in ('选本归一偏移','对照归一偏移','连续字数')]
        assert i==0 and n==3631
        if k in books:assert z==books[k][j:j+n],(k,i,j,n)
    if str(v)!='-':
        d=v/'cloud/034'/K
        assert (d/'00 存本.txt').read_bytes()==f and (d/'02 整理正文.txt').read_bytes()==b
        assert (d/'附录/001.txt').read_bytes()==a
        assert [q.read_bytes()for q in sorted((d/'分章').glob('*.txt'))]==parts
        assert read(d/'目录.csv')==chapters and read(d/'附录目录.csv')==annex
        assert sorted(sha(x.read_bytes())for x in (d/'对照').glob('*txt'))==sorted(r['SHA256']for r in refs[-2:])
        item=(v/'cloud/135/directory.tmp').read_text().splitlines()[2168:2178]
        assert sha('\n'.join(item)+'\n')=='3a165819a41e240ebb9075d2dafcb30da70ee9252798b535ce5c6ca0d1cb4358'
        assert [re.sub('<[^>]+>','',t).strip()for t in item]==['141',NAME,AUTHOR,'海战、击毙郑芝龙','高雄海面','2013-06-13','2013-06-13','完结','待转正','4.3']
        pool=v/'library';root=pool/'临高启明同人底稿总集'
        orig,=(root/'历史底稿/26xx').glob('2618 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2618 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==f for x in col)and orig.read_bytes()==g
        idx=read(root/'底稿索引.csv');row=idx[3185]
        assert [row[t]for t in ('卷号','原序','作品','作者','SHA256')]==[K,'1',NAME,AUTHOR,G]
        assert [r['卷号']for r in idx if re.search('王者之霸|look234|郑芝龙|高雄海|中左所|飞鱼呼叫',r['篇名']+r['作者'])]==[K]
        for key,hist,pub,bv in [('1011',22,22,'BV1Kqsr6xEq4'),('1013',11,6,'BV1Azsz6jEMa')]:
            assert sum(q['卷号']==key and bool(q['文件'])for q in idx)==hist
            entry,=[q for q in read(v/'records/audio/公开稿件.csv')if q['卷号']==key]
            assert entry['BV']==bv and int(entry['分P数'])==pub
            assert len([q for q in read(v/'records/audio/逐集视频.csv')if q['卷号']==key and q['BV']==bv])==pub
        assert proof('receipts',project_receipts(v)) and proof('compare',compare(p,v,b))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2211 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        full_project(v,b);corpus(v,p,b)
    print(K,'三件3994字及附录137字，034及总集原排可逆。','私稿及项目七表核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','北朝核合。'if north else'','发文号核合。'if threads else'','总集3523件及472基线1638组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path);a.add_argument('--threads',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north,arg.threads)
