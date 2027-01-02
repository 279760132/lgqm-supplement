"""464复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与461历史。--wiki 另核本地原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='bcb7375e3059ab87c666b5166ccf1009082fe3f4'
K='2098';AUTHOR='KIDSS433';NAME='临高启明 楔子 张天师祈禳天灾 庞公公误开封印'
H=F='21fe0e8673995cad119dca3daae84dac03b3fee4225f5730d7794d2826845a53'
KEYS=['KIDSS433','庞公公','祈禳天灾','误开封印','张天师','4960357347']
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
    assert same==[(K,'1',F,0,0,3204)],same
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
    assert len(ref)==1629 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1632 and hits==[(K,0,0,3204)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(key,r)for r in read(folder/name) for key,t in r.items() if K in str(t)] if name.endswith('.csv')else[]
        if name=='逐集视频.csv':
            assert sorted((r['卷号'],r['分P'],t)for t,r in matches)==[('1007','10','SHA256'),('1010','98','SHA256'),('2023','4','SHA256')]
            note='第1007卷分P10、1010分P98及2023分P4摘要内有2098'
        elif name=='底稿对照.csv':
            assert sorted((r['卷号'],r['原序'],t)for t,r in matches)==[('2004','43','阅读地址'),('2019','16','SHA256'),('2024','4','SHA256')]
            assert any(q['阅读地址'].endswith('#L2098-L2126')for t,q in matches)
            note='2004原序43链接起始行号2098，2019原16及2024原4在摘要内偶合'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='未见作者、原帖号、庞公公、祈禳天灾、误开封印或张天师'
        yield [name,sha(data),0,len(matches),note]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def episodes(v,p,b):
    folder=v/'library/临高启明同人底稿总集' if v else None
    idx=read(folder/'底稿索引.csv')if v else []
    def row(name,**q):
        r,=[r for r in read(v/'records/audio'/(name+'.csv'))if all(r[j]==x for j,x in q.items())]
        return r
    for r in read(ROOT/'seal-episodes-464.csv'):
        k=r['项目卷号'];part=r['分P'];seq=r['原序'];bv=r['BV']
        raw=(p/r['公库原稿']).read_bytes()
        z=b''.join(raw.splitlines(keepends=True)[13:])
        assert sha(z)==r['制作底稿SHA256']
        assert [str(x)for x in longest(norm(b.decode()),norm(z.decode()))]==list(r.values())[-3:]
        if v:
            vid=row('逐集视频',卷号=k,分P=part)
            assert vid['BV']==bv and vid['CID']==r['CID']and vid['标题']==r['分集名']
            assert row('公开稿件',卷号=k,BV=bv)['分P数']==r['分P数']
            prod=row('底稿对照',卷号=k,原序=seq,标题=idx[int(r['索引行'])-2]['篇名'])
            assert prod['SHA256']==sha(z)and prod['阅读地址'].endswith('/'+r['公库原稿'])
            q=idx[int(r['索引行'])-2]
            assert q['卷号']==k and q['原序']==seq and q['作品']==r['项目作品'] and q['作者']==r['署名']
            data=(folder/q['文件']).read_bytes()
            assert sha(data)==q['SHA256']==r['历史总集SHA256']
            assert norm(data.decode('utf-8-sig'))==norm(z.decode())
def compare(p,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ('2101','2825'):
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
def target(c):
    return select(c/'chapters-048.csv',K)[0]['来源']
def wikirow(i):return i+37
def positions(c,b):
    url=target(c).split('#')[0]
    marks=['熹宗遣庞雨赴广州请天师','抵越秀山三元宫','问张真人行踪、请法','斋戒登山','山间遇道人','返宫得知错过天师','游山见藏经阁','违劝执意开门','见书匣、铁船，以为题字应己名','移铁船误开封印','马亲王镇锁秘籍的说法及回京','天师禳灾，庞复职']
    for i,(t,mark)in enumerate(zip(b.decode().splitlines()[::2],marks,strict=True)):
        j=38+2*i
        yield [K,2*i+1,j,len(''.join(t.split())),sha(t),t.count('“'),t.count('‘'),t.count('"'),mark,url+f'#L{j}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'seal-{kind}-464.csv')]==[list(map(str,r))for r in lines]
TRIAL=[(1,97,'倾复','倾覆','房屋倒塌义，复与覆同音，原字保留'),
 (19,210,'园镜','圆镜','同一段先称圆镜，后写园镜，同音保留'),
 (21,28,'"','“','胖真人答庞公公，引语外层起'),
 (21,56,'"','‘','胖真人转述马亲王嘱付，内引起'),
 (21,125,'"','’','大变局后内引止'),
 (21,147,'"','”','后患后胖真人答语止'),
 (23,124,'"','“','庞公公回朝奏报起'),
 (23,149,'"','”','奏报止，转回叙述')]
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
        folder=parent/'chapters';chapters=select(c/'chapters-464.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-464.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha(b)==H and length(b)==3829 and len(b)==11470 and b.endswith(b'\n')
    assert [q.name for q in folder.glob('*.txt')]==['001.txt'] and (folder/'001.txt').read_bytes()==b
    assert chapters==select(c/'chapters-048.csv',K)==select(ROOT/'chapters-464.csv',K)
    assert list(chapters[0].values())==[K,'1',NAME+'（现存段）','1','23','3829',H,dest]
    assert select(ROOT/'witnesses-464.csv',K)[1:]==select(c/'witnesses-048.csv',K)
    assert [q['SHA256']for q in select(ROOT/'witnesses-464.csv',K)]==[H,H,'4c84a7a48e545b14823e960ae328a897fa6143c3a54c549c90fa63624ccc11e1']
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==3204 and sha(z)=='39c9ea3f76eb26d3c4b8791d228ccbaa18df986b59554b856c64694ec43dc3fa'
    assert len(l)==24 and len(set(l[1::2]))==12 and all(bool(t)==bool(i%2)for i,t in enumerate(l))
    assert all(x.count('“')==x.count('”')and x.count('‘')==x.count('’')for x in l)
    assert s.count('“')==46 and s.count('‘')==3 and s.count('"')==6 and l[21].count('"')==4 and l[23].count('"')==2
    assert not re.search('[＊*□�]|待续|引唱|图片',s)
    for i,t in [(1,'庞雨'),(1,'越秀山'),(5,'盗泉子'),(11,'腐道长'),(13,'马亲王'),(17,'启明星合当出世'),(19,'不翼而飞'),(21,'三十九个大类'),(23,'军民安泰'),(23,'复还旧职，亦没有下文。')]:assert t in l[i]
    for label,h in [('compare', 'd43cfdb138d30eff86868eb00cabffa124ce04afe6f70f23e1d5e129869c5410'), ('episodes', '350eb57e77c3ddb11595d886cea3b520039b5072433608b88d4c511a45c89951'), ('hits', '58bf56410af9b721ed1e6f56d210926c7ef466419f179ca85101ce038dba2c6a'), ('lines', '2f02c3224dbe6242b4855732f5683552662f4154f783a2911a851de554d6dc3f'), ('receipts', 'f00fe25198e2603834bf93e6390f20edadd4475a2d1436be671cbdba06bbc116'), ('trial', '320f81a4d2d33b5003dd81881e39f5d49f28bf3f6321479de0b8eeb0afe4744e')]:
        assert sha((ROOT/f'seal-{label}-464.csv').read_bytes())==h,label
    assert proof('lines',positions(c,b))and proof('trial',trial(b))and proof('compare',compare(p,b))
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-464.csv',K)}
    assert refs==dict.fromkeys((K,'L2098/2654','W'+NAME),(3204,3204))
    assert proof('hits',[[K,key,0,265 if key.startswith('W')else 0,3204]for key in ('L2098/2654','W'+NAME,K)])
    episodes(v if str(v)!='-'else None,p,b)
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert ref=='a4f7b3385a6ddd115abd1633f8e205a67c60076f' and file=='data/wikitext/'+NAME+'.txt'
        raw=blob(wiki,ref,file)
        assert sha(raw)=='7da5f6f8097c67b83b6a67f34e4a71f778b51fe257630b31837b28d2c6498489'
        w=['']+raw.decode().splitlines()
        assert AUTHOR in w[10]and '4960357347'in w[11]and NAME in w[11]
        assert '未完结'in w[26]and '3.9'in w[27]and '待转正'in w[28]and '2017-01-30'in w[19]and '2017-01-30'in w[20]
        assert '\n'.join(w[38:61])+'\n'==s and norm(raw.decode())[265:265+3204]==z
        assert [(j,w[j].strip())for j in range(61,len(w))if w[j].strip()]==[(65,'</div>'),(66,'</div>'),(80,'[[分类:同人作品]]')]
        assert sha(w[26]+'\n')==select(ROOT/'witnesses-464.csv',K)[2]['SHA256']
    if str(v)!='-':
        d=v/'cloud/048'/K
        for f in ['00 存本.txt','02 整理正文.txt','分章/001.txt','对照/旧页正文.txt']:
            assert (d/f).read_bytes()==b
        assert sha((d/'对照/未完标记.txt').read_bytes())==select(ROOT/'witnesses-464.csv',K)[2]['SHA256']
        assert read(d/'目录.csv')==chapters
        directory=(v/'cloud/135/directory.tmp').read_text().splitlines()
        for start,no,name,by,h in [
            (6996,'512','临高启明演义版楔子','陈子精','d178b1ceeea893c95f96ddb67292ebff2cd855ea2d70714a3ae5c8e88b5c08ab'),
            (9080,'672','采生案大结局漫画',AUTHOR,'8d4aaedc5096d8320d9cdef9ba1e2a902a2f00fd9dcc46acdee635134d592295'),
            (10410,'774','采生篇第n.5章，驱魔',AUTHOR,'598ef8b49b958935a0dfb0cf2f7a56fb3667c336bafa7ad7a1fc5797667d16d4'),
            (10514,'782',NAME,AUTHOR,'3fbc7042d323f5e331bf38fd9192f753bbda84b9946f42262c2631e41922170b')]:
            item=directory[start-1:start+9]
            assert sha('\n'.join(item)+'\n')==h
            cols=[re.sub('<[^>]+>','',t).strip().replace('_',' ')for t in item]
            assert cols[:3]==[no,name,by]
            if no=='782':assert cols[5:]==['2017-01-30','2017-01-30','未完结','待转正','3.9']
        pool=v/'library';root=pool/'临高启明同人底稿总集'
        orig,=(root/'历史底稿/20xx').glob('2098 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2098 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==b for x in [*col,orig])
        idx=read(root/'底稿索引.csv');row=idx[2652]
        assert [row[t]for t in ('卷号','原序','作品','作者','SHA256')]==[K,'1',NAME,AUTHOR,H]
        assert [r['卷号']for r in idx if re.search('楔子|庞公公|误开封印|张天师|KIDSS433',r['篇名']+r['作者'])]==['2005','2012','2017',K,'2101','2825']
        assert proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2205 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert records['2101']['制作范围']=='音频 3/3 集'and records['2101']['版本指纹']=='26af0c0d33b1'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert {k for k,r in records.items()if re.search('楔子|庞公公|误开封印|张天师|驱魔',r['作品'])}=={K,'2101','2825'}
        full_project(v,b);corpus(v,p,b)
    print(K,'楔子一件十二段3829字，八处试读逆验。','048、总集、四条目录及七表核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','总集3523件及461基线1632组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
