"""456《铁甲舰》。私库或 -、公库和可选暂存目录。--all 需要私库和453公库基线。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,gzip,json
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='6eb183bd194306003f322bfa3f73605bb97573d0'
K='2834';AUTHOR='猫头鹰快艇';NAME='铁甲舰'
H='bfffe3e313929c8e59facb51f25b14e6e7bb3fad294830b5a3f00d33746bfd5d'
F='83ba48b07de54083c78eeff8bf3cf2019e4cc5b6a2227c9694ac940b3fb6607b'
MAN='a22862b02420eec633b4a88d8c304367ddabadbfb647a6ae204468cb1e319dc7'
YI='241508cee20f0806e1bef98e62078050a5585b66cdf2f43c30eee33f7f90a164'
KEYS=['猫头鹰快艇','铁甲舰','34299','29444','钟子衡',K]
WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
RR='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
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

def audit_norm(s):return re.sub(r'[\W_]+','',''.join(unicodedata.normalize('NFKC',s).casefold()))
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
    assert same==[('1031','0021',MAN,869,2167,24),(K,'1',F,0,0,7223)],same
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
    assert len(ref)==1625 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1628 and hits==[(K,0,0,7223)],hits


def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def zhash(s):return sha(s+'\n')
def target(c):return select(c/'chapters-195.csv',K)[0]['来源']
def wikirow(i):return 26+2*i
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'dock-{kind}-456.csv')]==[list(map(str,r))for r in lines]
def positions(c,b):
    url='https://github.com/lzjluzijie/lgqm/blob/'+WR+'/data/wikitext/%E9%93%81%E7%94%B2%E8%88%B0.txt'
    for i,t in enumerate(b.decode().splitlines(),1):
        frame='设计与审议'if i<18 else('细化方案'if i<40 else'核算与定稿'if i<52 else'下水与夜谈')
        yield [K,i,2*i-1,476+i,wikirow(i),len(''.join(t.split())),sha(t),frame,url+'#L'+str(wikirow(i))]
def project_receipts(v):
    a=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(a/name).read_bytes()
        x=[(k,q)for q in read(a/name)for k,v0 in q.items() if any(t in str(v0)for t in KEYS)]if name.endswith('.csv')else[]
        y=[(k,q)for k,q in x if 'SHA256'not in k]
        if name=='逐集视频.csv':
            assert len(y)==2 and all(q['卷号']=='2014'and q['分P']=='76'for _,q in y)
            assert sorted((r['卷号'],r['分P'])for k,r in x if k=='SHA256')==[('2025','125'),('2025','133')]
            note='2014原76近题，编号仅在2025分P125、133的散列内偶合'
        elif name=='底稿对照.csv':
            assert len(y)==2 and all(q['卷号']=='2014'and q['原序']=='76'and q['SHA256']==YI for _,q in y)
            assert [r['卷号']for k,r in x if k=='SHA256']==['2001']
            note='2014原76近题，编号仅在2001的散列内偶合'
        elif name=='八部制作清单.csv':
            assert len(x)==1 and x[0][0]=='朗读正文SHA256'and x[0][1]['卷号']=='2621'and x[0][1]['分集']=='34'
            note='帖号29444仅在2621第34集的散列内偶合'
        else:
            assert not x and not any(t in data.decode('utf-8-sig')for t in KEYS)
            note='未见目标题名、署名、人物、编号或帖号'
        yield [name,sha(data),len(y),len(x)-len(y),note]
def episodes(v,b):
    a=v/'records/audio';folder=v/'library/临高启明同人底稿总集'
    idx=read(folder/'底稿索引.csv')
    def row(name,**q):
        r,=[r for r in read(a/(name+'.csv'))if all(r[j]==x for j,x in q.items())]
        return r
    for key,ix,rk,part,n,bv,cid,h in [('1031',1070,'0021','21','54','BV1u5sY6uEZ7','43744954041',MAN),('2014',1906,'76','76','139','BV1nz12zwEnt','44042619762',YI)]:
        vid=row('逐集视频',卷号=key,分P=part);title=vid['标题']
        assert vid['BV']==bv and vid['CID']==cid
        assert row('公开稿件',卷号=key,BV=bv)['分P数']==n
        vol=row('全书总表',卷号=key);assert vol['公开分P']==n
        if key=='2014':
            assert '缺原目录89'in vol['范围与差异'] and row('底稿对照',卷号=key,原序='76')['SHA256']==YI
        r=idx[ix-2]
        z=(folder/r['文件']).read_bytes();assert r['卷号']==key and r['原序']==rk and sha(z)==r['SHA256']==h
        assert r['篇名']in title
        yield [K,key,r['作品'],rk,r['篇名'],part,n,bv,cid,h,*longest(norm(b.decode()),norm(z.decode('utf-8-sig')))]
def compare(c,b):
    for key in ['2178-04','2178-07']:
        r,=select(c/'text/index.csv',key)
        assert r['署名']=='1452696488'and NAME in r['作品']
        q=(c/'text'/key/'manuscript.txt').read_bytes();assert sha(q)==r['选本SHA256']
        yield [K,key,r['作品'],r['署名'],sha(q),*longest(norm(b.decode()),norm(q.decode()))]
def posts(north,threads):
    refs=[('652460',766,812,8600989,'xuelindiao','目录121号，设计建造、作者及年月'),('19444',9180,9182,7855045,'兰度','马尼拉谍影第二十一章同一处数字说明')]
    docs={}
    with gzip.open(threads,'rb')as f:
        for line in f:
            t=re.search(rb'"tid":\s*(\d+)',line[:1200])
            if not t or t[1]not in [b'19444',b'652460']:continue
            doc=json.loads(line);docs[str(doc['tid'])]=doc
            if len(docs)==2:break
    for key,i,j,pid,author,label in refs:
        n=['']+blob(north,NR,f'content/beichao/{key}.md').decode().splitlines()
        x=dict(zip([a for a,t in enumerate(n)if '于 'in t and '发表了：'in t],docs[key]['posts'],strict=True))[i]
        assert x['pid']==pid and n[i]==author+' 于 '+x['post_time']+' 发表了：'
        yield [K,key,pid,author,x['post_time'],i,j,sha(x['content']),zhash(n[j]),label,f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/{key}.md#L{j}']
TRIAL=[(9,8,'蒸刚','蒸钢','多铆蒸钢常见写法，同音，不推定所用谐字无意'),
(9,13,'马千嘱','马千瞩','同一元老通用名，同音'),
(11,1,'相比前19世纪','相比19世纪','时间指近代，首处前字疑衍，留旧字'),
(12,26,'马千嘱','马千瞩','与第9行同一人，同音'),
(25,12,'跑的快','跑得快','补语助词，同音'),
(45,86,'的的','的','两处相邻同作定语助词，试读一遍'),
(46,10,'公关','攻关','承前文处理难题，同音'),
(51,0,'……。','……','句末叠用，作一次停顿'),
(56,86,'科技书','科技树','与攀登搭配，同音，照录')]
def trial(b):
    l=b.decode().splitlines(keepends=True);steps=[]
    for no,(j,col,a,z,why)in enumerate(sorted(TRIAL,key=lambda t:(t[0],-t[1])),1):
        t=l[j-1];col=col or t.index(a)+1;i=col-1;assert t[i:i+len(a)]==a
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
        folder=parent/'chapters';chapters=select(c/'chapters-456.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-456.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)



    assert sha(b)==H and len(b)==23449 and length(b)==7905
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==7223 and sha(z)=='706e941456cfd9c5e15570b93dd6c2406a61f2d4e5e809a8b7691692dff711fa'
    assert len(l)==64 and l[62].endswith(l[63])and l[63]=='“到那个时候……”'
    assert all(x.strip()and x.count('“')==x.count('”')for x in l[1:])
    assert len(set(l[1:]))==63 and not re.search('[＊*□�]|待续|引唱|图片',s)
    assert '设计图'in l[1]and '下水'in l[52]and '打开水闸'in l[54] and '半夜'in l[60]and '海试'in l[62]
    assert chapters==select(c/'chapters-195.csv',K)==select(ROOT/'chapters-456.csv',K)
    assert len(chapters)==1 and [q.name for q in folder.glob('*.txt')]==['001.txt']
    assert (folder/'001.txt').read_bytes()==b
    assert list(chapters[0].values())==[K,'1',NAME,'1','63','7905',H,dest]
    for label,h in [('compare', 'c35129f4d92e4b6c5c032f66e7718fb5e36fc22927d5b3045cc409ff8a0c0152'), ('episodes', '3d46ee59456b2dbb459886410d6b6c29c55bc6319471eb89855e5af1e18e98ff'), ('hits', '7dde2bf484e3560e56f4adf2bca3b549abd02c199294066618b67422440798ae'), ('lines', 'a998dae3370d0dd34166075fcf06597666783bf1a8f2d18d0709ba0d3b4ece7d'), ('posts', '2541946e3da45eabf9b983326e731e8bf4ef633b04d7730d3c8037062245711d'), ('receipts', '8ff7003240f63e02d589d659c9a67721325907f5dd1a9494ff652997dca860b1'), ('trial', '0453e0304eb872192efe22571168095f7801c8eb9a976e96899742e6ba86ed2c')]:
        assert sha((ROOT/f'dock-{label}-456.csv').read_bytes())==h,label
    assert proof('lines',positions(c,b))and proof('trial',trial(b))and proof('compare',compare(c,b))
    assert [q['SHA256']for q in select(ROOT/'witnesses-456.csv',K)]==[H,F,F]
    f=('\n\n'.join(l[1:])+'\n').encode();assert sha(f)==F
    assert select(c/'editions-195.csv',K)==select(ROOT/'editions-456.csv',K)
    assert [(int(q['页行']),q['段落SHA256'])for q in select(c/'nodes-195.csv',K)]==[(476+i,sha(l[i]))for i in range(1,64)]
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-456.csv',K)}
    assert refs==dict.fromkeys((K,'L2834/3409','W'+NAME),(7223,7223))|dict.fromkeys(('L1031/1070','R1031/0021','W马尼拉谍影','N19444'),(24,24))
    books={K:z,'L2834/3409':norm(f.decode())}
    if wiki:
        raw=blob(wiki,WR,'data/wikitext/铁甲舰.txt')
        assert sha(raw)=='61d26cf47c191b6a5f7114498d2bb7e9cb5a5961ecf6f94a88f5bc6bc5160612'
        w=['']+raw.decode().splitlines()
        assert w[4]==AUTHOR and '34299'in w[10]and '（全）'in w[10]and '29444'in w[12]and '未完结'in w[17]
        assert ('\n'.join(w[28:153])+'\n').encode()==f
        books['W'+NAME]=norm(raw.decode())
        for k,rev,fn,i in [('W马尼拉谍影',WR,'data/wikitext/马尼拉谍影.txt',2505),('R1031/0021',RR,'content/1031/0021.md',38)]:
            raw=blob(wiki,rev,fn).decode()
            assert z[869:893]in norm(raw.splitlines()[i-1])
            books[k]=norm(raw.split('---',2)[-1] if k.startswith('R')else raw)
    if north:
        for q in read(ROOT/'dock-posts-456.csv'):
            key=q['北朝主题'];raw=blob(north,NR,f'content/beichao/{key}.md').decode()
            t=raw.splitlines()[int(q['实证行'])-1];assert zhash(t)==q['行含LF的SHA256']
            if key=='19444':
                assert z[869:893]in norm(t)
                books['N19444']=audit_norm(raw)
            else:assert all(a in t for a in ('121',AUTHOR,NAME,'设计建造','2012/4/4','2012/4/28','7.9'))
    if threads:assert north and proof('posts',posts(north,threads))
    if str(v)!='-':
        d=v/'cloud/195'/K
        assert (d/'00 存本.txt').read_bytes()==f and (d/'分章/001.txt').read_bytes()==b and (d/'02 整理正文.txt').read_bytes()==b
        raw=(d/'对照/450-539.html').read_bytes()
        assert sha(raw)=='be9457f00dedbe07639ea5b1ee41b0e384cf9cdf28c3eac5e3c7512017fbda53'
        doc=['']*450+raw.decode().splitlines()
        assert AUTHOR in doc[452] and '34299'in doc[460] and '（全）'in doc[460]and '29444'in doc[461] and '未完结'in doc[467]
        assert [html.unescape(re.sub('<[^>]+>','',t))for t in doc[477:540]]==l[1:]
        directory=(v/'cloud/135/directory.tmp').read_text().splitlines()[1908:1918]
        assert sha('\n'.join(directory)+'\n')=='8ab7107fd177c31011a1f3d99333930e14434725f19ddbb772a7c05c082c1eff'
        assert [re.sub('<[^>]+>','',t).strip()for t in directory]==['121',NAME,AUTHOR,'科技、战舰、设计建造','执委会、造船厂','2012-04-04','2012-04-28','未完结','待转正','7.9']
        pool=v/'library'
        orig,=(pool/'临高启明同人底稿总集/历史底稿/28xx').glob('2834 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2834 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==f for x in [*col,orig])
        assert proof('episodes',episodes(v,b))and proof('receipts',project_receipts(v))
        root=pool/'临高启明同人底稿总集'
        idx=read(root/'底稿索引.csv')
        books['L1031/1070']=norm((root/idx[1068]['文件']).read_text(encoding='utf-8-sig'))
        assert '0075 髡人铁甲舰'in idx[1904]['文件']
    found={}
    for q in read(ROOT/'dock-hits-456.csv'):
        key=q['对照'];i,j,n=[int(q[t])for t in ('选本归一偏移','对照归一偏移','连续字数')]
        assert (i,n)in [(0,7223),(869,24)]
        if key in books:assert z[i:i+n]==books[key][j:j+n],(key,i,j,n)
        found[key]=(n,n)
    assert refs==found
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2201 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert {k for k,r in records.items()if any(z in r['作品']for z in KEYS)}=={K,'2178-04','2178-07'}
        full_project(v,b);corpus(v,p,b)


    print(K,'一件63段7905字，原字与九处试校可逆。','195、历史库、七表、分集及目录121核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','北朝目录、异篇核合。'if north else'','发文号核合。'if threads else'','总集3523件、453基线1628组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path);a.add_argument('--threads',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north,arg.threads)
