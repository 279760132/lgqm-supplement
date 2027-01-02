"""460复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与457历史。--wiki 另核本地原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='3266bb34b9ad3fcbdd825d27bc6d186333cf122e'
K='2931';AUTHOR='林登万球';NAME='澳宋与纸甲·附篇'
H=F='c38464776d77b6ebcd8d82715d722dba046ffedc07d85061103f18accd85c011'
A='c494277d0ef7c4949c1d05fd7f74c69b436a2a10656a237950f9e78f90b52aa7'
KEYS=['林登万球','澳宋与纸甲','纸甲','防暴甲','5763410826']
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
    assert same==[(K,'1',F,0,0,826)],same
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
    assert len(ref)==1627 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1630 and hits==[(K,0,0,826)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(key,r)for r in read(folder/name) for key,t in r.items() if K in str(t)] if name.endswith('.csv')else[]
        if name=='逐集视频.csv':
            assert sorted((r['卷号'],r['分P'],t)for t,r in matches)==[('1006','2','CID'),('1008','24','SHA256'),('2025','79','SHA256')]
            note='1006第2集CID、1008第24集与2025第79集SHA256内有2931'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='未见署名、原帖号、题名及防暴甲'
        yield [name,sha(data),0,len(matches),note]
def compare(p,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ('2516',):
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
def target(c):
    return select(c/'chapters-047.csv',K)[0]['来源']
def wikirow(i):return i+87
def positions(c,b,a):
    url=target(c).split('#')[0]
    for kind,d,n in [('附录',a,37),('正文',b,87)]:
        for i,t in enumerate(d.decode().splitlines(),1):
            if not t:continue
            j=n+i
            if kind=='附录':
                mark='沿革与用途'if j<=58 else '说明与试验'
                if j==46:mark+='，仅去一对small标记'
            else:
                mark='检视与发问'if j<=94 else '马强出示瓦片，北纬质疑'if j<=98 else '解释与追问'if j<=108 else '北纬心想，马强点明，北纬领会'
            yield [K,kind,i,j,len(''.join(t.split())),sha(t),mark,url+f'#L{j}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'paper-{kind}-460.csv')]==[list(map(str,r))for r in lines]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
TRIAL=[(15,3,'不法否认','无法否认','第17行接得到肯定后，结合点头动作及语法，试读无法否认。未见异本，选本原字不动')]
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
        folder=parent/'chapters';chapters=select(c/'chapters-460.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-460.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    a=(stage/'附录/001.txt' if stage else parent/'annex/001.txt').read_bytes()
    assert sha(a)==A and length(a)==1235 and len(a)==3686
    assert sha(b)==H and length(b)==961 and len(b)==2910
    assert b.endswith(b'\n') and a.endswith(b'\n')
    assert [q.name for q in folder.glob('*.txt')]==['001.txt'] and (folder/'001.txt').read_bytes()==b
    assert chapters==select(c/'chapters-047.csv',K)==select(ROOT/'chapters-460.csv',K)
    assert list(chapters[0].values())==[K,'1','北纬与马强的对话','1','27','961',H,dest]
    annex=select(ROOT/'annex-460.csv',K)
    assert annex==select(c/'annex-047.csv',K)
    if stage:assert read(stage/'附录目录.csv')==annex
    assert list(annex[0].values())==[K,'1','纸甲背景与材料说明','1235',A,dest.split('#')[0]+'#L38-L84']
    assert [q['SHA256']for q in select(ROOT/'witnesses-460.csv',K)]==[H,F,A]
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==826 and sha(z)=='d58f6aa3ef432543fd7a46da89faad0e985d56cda27dac35b8d6cb3e7f7652e2'
    for doc,n in [(a,24),(b,14)]:
        t=doc.decode().splitlines()
        assert len(t)==2*n-1 and len(set(t[::2]))==n
        assert all(bool(x)==(i%2==0)for i,x in enumerate(t))
    assert all(x.count('“')==x.count('”')for x in l)and s.count('“')==12
    assert not re.search('[＊*□�]|待续|引唱|图片',s)
    for i,t in [(1,'北纬拿起'),(3,'插芯呢'),(9,'瓦片'),(15,'不法否认'),(17,'得到肯定后'),(23,'北纬心想'),(25,'我的意思了吧'),(27,'北纬就明白了')]:assert t in l[i]
    # 以旧页38至114的完整文本框为界，回添原46的字号标记及两块之间旧85至87空行。
    seg=a.decode().splitlines();t=seg[8]
    seg[8]=t[:90]+'<small>'+t[90:100]+'</small>'+t[100:]
    frame='\n'.join(seg)+'\n'*4+s
    assert sha(frame)=='22ed8d6329cdc260ed022d890d2e76340a3da8991fdccdfeaf974a5becf78d8d'
    for label,h in [('compare', '1e4c96289d0fcebd3ba86f002ca10d37ee04ca2cf31346c7d524b83027c17362'), ('hits', 'b701c220f775e4e62275c77fd99096283ec28a6c7f23b919ae9da19451cff2a9'), ('lines', '3548d1b3352a39ef0ac751865025d7b58004d9d36c89b77f4f8df1bbf119aef3'), ('receipts', '8029e09c8382db2d3bff7901abcd6137735d58524525d105dd18507e6f8d2e89'), ('trial', '3995474eda0b982237516dae15c7e8ecfb88e5580700512a8c279bef260ad31b')]:
        assert sha((ROOT/f'paper-{label}-460.csv').read_bytes())==h,label
    assert proof('lines',positions(c,b,a))and proof('trial',trial(b))and proof('compare',compare(p,b))
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-460.csv',K)}
    assert refs==dict.fromkeys((K,'L2931/3513','W澳宋与纸甲'),(826,826))
    assert proof('hits',[[K,key,0,1364 if key.startswith('W')else 0,826]for key in ('L2931/3513','W澳宋与纸甲',K)])
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert ref=='a4f7b3385a6ddd115abd1633f8e205a67c60076f' and file=='data/wikitext/澳宋与纸甲.txt'
        raw=blob(wiki,ref,file)
        assert sha(raw)=='93322ee24723a8eb08880ed951ab14ef319b6590733cc0f4c0d0c6ba12c71478'
        w=['']+raw.decode().splitlines()
        assert AUTHOR in w[10]and '5763410826'in w[11]and '【同人短篇】澳宋与纸甲'in w[11]
        assert '未完结'in w[26]and '2.2'in w[27]and '待转正'in w[28]
        assert '\n'.join(w[38:115])+'\n'==frame and norm(raw.decode())[1364:1364+826]==z
        assert [(j,w[j].strip())for j in range(115,len(w))if w[j].strip()]==[(124,'</div>'),(126,'{{首行缩进end}}'),(142,'[[分类:同人作品]]')]
        prev,=select(c/'release-047.csv',K)
        for i,(m,n)in zip('一二三四',[(10,11),(26,26),(84,88),(112,114)]):
            assert prev['行段'+i+'SHA256']==sha('\n'.join(w[m:n+1])+'\n')
    if str(v)!='-':
        d=v/'cloud/047'/K
        for f in ['00 存本.txt','02 整理正文.txt','分章/001.txt','对照/旧页-88.txt']:
            assert (d/f).read_bytes()==b
        assert (d/'附录/001.txt').read_bytes()==a
        assert read(d/'目录.csv')==chapters and read(d/'附录目录.csv')==annex
        directory=(v/'cloud/135/directory.tmp').read_text().splitlines()[14816:14826]
        assert sha('\n'.join(directory)+'\n')=='04174070ff453974da0123c209c7439731c41bd2ca896ae2c1de6f5cdc4d9ab6'
        assert [re.sub('<[^>]+>','',t).strip()for t in directory]==['1113','澳宋与纸甲',AUTHOR,'科技、护具、防暴甲、插芯','临高','2018-06-23','2018-06-26','未完结','待转正','2.2']
        pool=v/'library';root=pool/'临高启明同人底稿总集'
        orig,=(root/'历史底稿/29xx').glob('2931 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2931 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==b for x in [*col,orig])
        idx=read(root/'底稿索引.csv')
        row=idx[3511]
        assert [row[t]for t in ('卷号','原序','作品','作者','分类','SHA256')]==[K,'1',NAME,AUTHOR,'附篇·场景',H]
        assert [r['卷号']for r in idx if any(t in r['篇名']for t in ('纸甲','林登万','北纬','马强','盔甲','甲衣'))]==['2516',K]
        assert proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2203 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert {k for k,r in records.items()if any(z in r['作品']for z in KEYS)}=={K}
        full_project(v,b);corpus(v,p,b)
    print(K,'正文14段961字，背景24段1235字，旧38至114逐字可逆。','047、历史稿、目录1113及项目七表核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','总集3523件及457基线1630组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
