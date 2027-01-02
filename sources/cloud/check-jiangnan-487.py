"""487复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与484历史。--wiki 另核本地原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='5b37e78f7caf698dabb18bfcb2314e221d07ef03'
K='2031';AUTHOR='月夜深人静';NAME='1645之江南攻略'
H=F='171b051a60173e5e933240357c29c1dbdf4eab00d145a85936847a8113b904e8'
W='6b44a3f9000849251fd9ffb639fbcb605a251b3e8894363a9e8aa323e4d8f5e0'
WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
KEYS=[NAME,AUTHOR,'4870324932','江南攻略','张静宜','叶孟言','多铎','高杰','徐州']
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
    assert same==[(K,'1',F,0,0,5219)],same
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
    assert len(ref)==1641 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1644 and sorted(hits)==[(K,0,0,5219),("S0377",1173,4232,56)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(tag,key,r)for r in read(folder/name)for key,t in r.items() for tag in [K,'1645']if tag in str(t)]if name.endswith('.csv')else[]
        if name=='逐集视频.csv':
            assert len(matches)==12 and all(k in ('CID','SHA256')for _,k,r in matches)
            note='七处摘要、五处CID含编号或年份'
        elif name=='底稿对照.csv':
            assert [(tag,k,r['卷号'],r['原序'])for tag,k,r in matches]==[(K,'SHA256','2026','22')]
            note='2026原序22摘要含本号'
        elif name=='八部制作清单.csv':
            assert [(tag,k,r['卷号'])for tag,k,r in matches]==[(K,'朗读正文SHA256','2621'),('1645','朗读正文SHA256','2844')]
            note='2621及2844两处朗读正文摘要'
        else:
            assert not matches and all(tag not in data.decode('utf-8-sig')for tag in [K,'1645'])
            note='未见本题、署名、原帖号及特征人地名'
        yield [name,sha(data),0,len(matches),note]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def compare(p,v,b):
    c=p/'sources/cloud'
    other={'S0013':'library/临高启明同人官坛三辑/分书/S0013 */02 校读正文.txt','S0377':'cloud/405/S0377/02 整理正文.txt',
           '2684':'cloud/016/2684/02 整理正文.txt','2535':'cloud/091/2535/02 整理正文.txt','2536':'cloud/188/2536/02 整理正文.txt'}
    for key in ['S0012','S0010','2728',*other]:
        if key in other and not v:break
        r,=select(c/'catalog.csv',key)
        if key in other:f,=v.glob(other[key])
        else:f=c/'text'/key/'manuscript.txt'
        data=f.read_bytes()
        assert sha(data)==r['存本SHA256'],key
        yield [K,key,r['作品'],r['署名'],sha(data),*longest(norm(b.decode()),norm(data.decode()))]
def episodes(v,b):
    store=v/'library/临高启明同人底稿总集'
    rows=read(store/'底稿索引.csv')
    videos=read(v/'records/audio/逐集视频.csv')
    for pos,key,num in [(66,'1001','65'),(67,'1001','66'),(1102,'1031','54'),(1282,'2003','42'),(1304,'2003','64')]:
        item=rows[pos-2];assert item['卷号']==key
        data=(store/item['文件']).read_bytes()
        m,=[r for r in videos if r['卷号']==key and r['分P']==num]
        assert '攻略'in item['篇名']and '攻略'in m['标题']and sha(data)==item['SHA256']
        yield [K,key,pos,item['原序'],item['篇名'],num,m['BV'],m['CID'],sha(data),*longest(norm(b.decode()),norm(data.decode()))]
def target(c):
    return select(c/'chapters-012.csv',K)[0]['来源']
WW=[37,41,45,49,53,55,57,59,61,65,67,69,71,73,75,79,81]
def positions(c,b):
    url=target(c).split('#')[0]
    marks=['南明局势、江北四镇与入主南京','原注说明柳如嫣与柳如是的关系','南京市政厅','原注保留作者插话','张静宜任南京市长','张文通报，插叙吴思南经历','急报与安定南京的任务','钱谦益到市政厅','往制置使衙门','房产与借贷','银行取款，两人告辞','高杰部议事及军饷','高杰答复','银行与现银','部署防务，叶孟言启程','徐州解围、多铎被俘','高杰领悟削藩用意，原括注收尾']
    for n,(t,j,note)in enumerate(zip(b.decode().splitlines()[::2],WW,marks,strict=True)):
        yield [K,1+2*n,j,len(''.join(t.split())),sha(t),t.count('“'),t.count('（')+t.count('('),note,url+f'#L{j}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'jiangnan-{kind}-487.csv')]==[list(map(str,r))for r in lines]
def wikirow(i):
    return WW[i//2]
TRIAL=[(1,56,'咋们','咱们','对话指己方，口语试读'),
       (1,198,'形式','形势','承局势变化，同音试读'),
       (1,344,'带还是','但还是','前约殉国，后写未敢投水，据转折试读'),
       (1,348,'谁太凉','水太凉','后接未敢投水，仅作语境推校'),
       (3,20,'后背钱','后被钱','说明由钱谦益赎身，被动结构备读'),
       (11,208,'即合','既合','后接也安抚了，按并列试读'),
       (13,729,'来不来','来不了','同段已明确清军进不了南京，仅备校'),
       (23,110,'、徐州','徐州','并列地名第二个顿号保留，首个作停顿，试校不添地名'),
       (23,201,'那有如何','那又如何','反问，按语境试读'),
       (25,113,'逼近都','毕竟都','句中为解释语，试校同音'),
       (29,24,'怒喝到','怒喝道','标示说话，按原音'),
       (31,352,'联通','连同','多铎与数十名将官同被俘')]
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
        folder=parent/'chapters';chapters=select(c/'chapters-487.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-487.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha(b)==H and length(b)==5757 and len(b)==17233 and b.endswith(b'\n')
    assert chapters==select(ROOT/'chapters-487.csv',K)
    assert list(chapters[0].values())==[K,'1',NAME,'1','33','5757',H,dest]
    old,=select(c/'chapters-012.csv',K)
    assert list(old.values())==[K,'1',NAME,'单篇','1','33',H,'5757',H,dest]
    assert [f.name for f in folder.glob('*.txt')]==['001.txt'] and (folder/'001.txt').read_bytes()==b
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==5219 and sha(z)=='bc9d967065bca34816f19630814d14f13be3aa2901618752af91a5e2f39043b1'
    assert len(l)==34 and len(set(l[1::2]))==17 and all(bool(t)==bool(i%2)for i,t in enumerate(l))
    for x,y,m in [('“','”',1),('（','）',11),('(',')',1)]:
        assert s.count(x)==s.count(y)==m and all(t.count(x)==t.count(y)for t in l)
    assert not re.search('[＊*□�]|待续|引唱|未完|第.章',s)
    for i,t in [(1,'入主南京'),(3,'柳如嫣是柳如是义妹'),(9,'南京市长'),(11,'吴思南'),(13,'务必安定人心'),(21,'目的达到了'),(23,'泸州'),(23,'成为了、徐州、归德一线的重要屏障'),(25,'徐州一线'),(29,'叶孟言'),(31,'徐州城外'),(33,'活捉多铎'),(33,'削藩的效果')]:assert t in l[i],(i,t)
    assert l[31].count('徐州一线')==2 and l[23][109]=='、'
    refs=select(ROOT/'witnesses-487.csv',K)
    assert [r['SHA256']for r in refs]==[H,W,'cedfe2a6d8a9b1f12b65a4d757c01ee2615934d50b21140142affb1165e1429e']
    assert dest.endswith('#L37-L81')and unquote(urlsplit(dest).path).endswith(WR+'/data/wikitext/'+NAME+'.txt')
    for label,h in [('compare', '95620da4c5b41e58020ad661dc00a6ecc0d72ae5c77542e6f73cbe01021816b0'), ('episodes', 'f574a752d5276880e67c79293c998ef5f0beae9b7d9c26bb069fdf1c3ee222bd'), ('hits', '72d4da1dee6c7fce939a42b0bb351d8b9638790ebf4f36f74cda7c38a68bdcc7'), ('lines', '422e2d27b80e11df61ea0160e404355fc9c3729860d0f2d6e9549cecbaf6a848'), ('receipts', '2bd6b7b67bef64b486c9224a000c9c25e9839f3916b92a1c2bfb207057c3535e'), ('trial', '01da48a91099a988bc43cc8ddd864b67264b7d12b3193c5d786ba19fb7a2f389')]:
        assert sha((ROOT/f'jiangnan-{label}-487.csv').read_bytes())==h,label
    assert proof('lines',positions(c,b)) and proof('trial',trial(b))
    assert [list(r.values())for r in read(ROOT/'jiangnan-compare-487.csv')[:3]]==[list(map(str,q))for q in compare(p,None,b)]
    books={K:z,'L2031/2586':z}
    if wiki:
        raw=blob(wiki,WR,'data/wikitext/'+NAME+'.txt')
        assert sha(raw)==W and length(raw)==6306
        w=['']+raw.decode().splitlines()
        assert w[10].endswith(AUTHOR)and '4870324932 【同人】'+NAME in w[11]
        assert w[19].endswith('2016-11-21')and w[20].endswith('2016-12-25')
        assert w[26].endswith('未完结') and w[28].endswith('待转正')
        assert [j for j,t in enumerate(w)if j>=37 and t and not t.startswith(('<','[['))]==WW
        assert ('\n\n'.join(w[j]for j in WW)+'\n').encode()==b
        assert w[38:41]==w[46:49]and w[42:44]==w[50:52]
        books['W'+NAME]=norm(raw.decode())
    if north:
        raw=blob(north,NR,'content/beichao/760377.md').decode()
        t=['']+raw.splitlines()
        assert '往事如风2002'in t[172] and '静候'in t[174]and sha(t[176])==refs[-1]['SHA256']
        assert all(x in t[176]for x in ['高校','设计工作'])and all(x in l[11]for x in ['工科学校','技术工作'])
        books['N760377']=norm(raw)
    if str(v)!='-':
        d=v/'cloud/012'/K
        assert all((d/t).read_bytes()==b for t in ['00 存本.txt','02 整理正文.txt','分章/001.txt'])
        assert sha((d/'来源/旧页.txt').read_bytes())==W
        item=(v/'cloud/135/directory.tmp').read_text().splitlines()[9590:9600]
        assert sha('\n'.join(item)+'\n')=='21535a516bb106faa8b234fb570d3939e6ff45b8429fa8eae847f150713f2e38'
        assert [re.sub('<[^>]+>','',t).strip()for t in item]==['711',NAME,AUTHOR,'酱油做市长、军队','江南、南京','2016-11-21','2016-12-25','未完结','待转正','5.8']
        pool=v/'library';root=pool/'临高启明同人底稿总集'
        orig,=(root/'历史底稿/20xx').glob('2031 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2031 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==b for x in [orig,*col])
        idx=read(root/'底稿索引.csv');row=idx[2584]
        assert [row[t]for t in ('卷号','原序','作品','作者','SHA256')]==[K,'1',NAME,AUTHOR,H]
        assert [r['卷号']for r in idx if r['作者']==AUTHOR]==[K,'2684']
        assert sum(r['卷号']=='2001'and bool(r['文件'])for r in idx)==50
        vids=[r for r in read(v/'records/audio/逐集视频.csv')if r['卷号']=='2001']
        assert len(vids)==38 and {bv:sum(t['BV']==bv for t in vids)for bv in set(t['BV']for t in vids)}=={'BV1WX1ozAEuM':9,'BV1bt1Uz7E5R':29}
        assert proof('receipts',project_receipts(v))and proof('episodes',episodes(v,b))and proof('compare',compare(p,v,b))
        d2=(v/'cloud/405/S0377/02 整理正文.txt').read_text()
        assert sha(d2.splitlines()[44])==refs[-1]['SHA256']
        books['S0377']=norm(d2)
    coverage={};longs={}
    for q in read(ROOT/'jiangnan-hits-487.csv'):
        i,j,m=map(int,[q['选本归一偏移'],q['对照归一偏移'],q['连续字数']]);k=q['对照']
        if k in books:assert z[i:i+m]==books[k][j:j+m],(k,i,j,m)
        coverage.setdefault(k,set()).update(range(i,i+m));longs[k]=max(m,longs.get(k,0))
    overlap={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-487.csv',K)}
    assert overlap=={k:(len(t),longs[k])for k,t in coverage.items()}
    assert overlap=={K:(5219,5219),'L2031/2586':(5219,5219),'W'+NAME:(5219,4724),'N760377':(71,56),'S0377':(71,56)}
    assert coverage['N760377']==coverage['S0377']==set(range(1155,1170))|set(range(1173,1229))
    if full:
        assert str(v)!='-'
        records={q['编号']:q for q in csv.DictReader(io.StringIO(blob(p,BASE,'production/list.csv').decode('utf-8-sig')))}
        assert len(records)==2217 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert records['2001']['制作范围']=='归档版 38P'
        data=csv.DictReader(io.StringIO(blob(p,BASE,'sources/cloud/catalog.csv').decode('utf-8-sig')))
        assert {r['编号']:r['分类']for r in data if '江南攻略'in r['作品']and r['署名']=='school7'}=={'S0085':'E','S0012':'A','S0021':'E','S0010':'A','S0013':'D'}
        full_project(v,b);corpus(v,p,b)
    print(K,'一件十七段5757字及两处括注。','012、目录711、七表及异篇核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','北朝人物小传核合。'if north else'','总集3523件及484基线1644组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north)
