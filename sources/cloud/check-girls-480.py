'''480复核。私存根或 -、公库根、可选候选书目录。另可传 --wiki 旧库根，--all 查476基线。'''
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,json
from pathlib import Path
BASE='759722f910c1526e676c515f711286f480a4716b'
K='2370';AUTHOR='落洛的萧';NAME='广州女学堂'
H='d827078010f48f7eab269bd4efd907f843045a18c918a5b3beb363af5a64c184'
A='e10ece62cecdd59e6312f3013b327ae3d2350ecbe19672588c76827ca29461ce'
F='414a57d395d6adcc455effd361987a6c6b6fda331b7babc3af535a08d56fd827'
G='7d848675b8eb27df3fa21ea2e9e045934d28e3365e155703a50af3f90b488127'
W='77db217fe3a004e615465b5f1d88c7ea02f24c54cc8f1a8415a156bada46302d'
WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
KEYS=(NAME,AUTHOR,'广州女学','女学堂','落落的萧','罗红星','邓雨然','周小云','黄金珠','乌云花','小翠凤','5092175280','106651959596',H[:12])
ROOT=Path(__file__).resolve().parent
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def before(p,file):
    return {r['编号']:r for r in csv.DictReader(io.StringIO(blob(p,BASE,file).decode('utf-8-sig')))}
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
    assert same==[(K,'1',G,0,37,3334)],same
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
    assert len(ref)==1637 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1640 and hits==[(K,0,0,3334)],hits


def receipts(v):
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        f=v/'records/audio'/name
        text=f.read_text(encoding='utf-8-sig')
        if f.suffix=='.json':text=json.dumps(json.loads(text),ensure_ascii=False)
        assert not any(k in text for k in KEYS)
        hits=[(key,r['卷号'])for r in read(f)for key,t in r.items()if K in str(t)]if name.endswith('.csv')else[]
        expected={'底稿对照.csv':['1010','2008','2014','2024'],'逐集视频.csv':['1008','2019']}.get(name,[])
        assert sorted(hits)==[('SHA256',k)for k in expected] and text.count(K)==len(hits)
        reason='编号只在摘要中，涉及卷号'+'、'.join(expected)if hits else'题名署名人物均未命中'
        if '李子玉'in text:
            assert name.startswith('八部')
            z,=[r for r in read(f) if '李子玉'in str(r)]
            assert z['书名']=='人到中年' and (z.get('分集')or z.get('集号'))=='44'
            assert z['分集名']=='第四十四节 李子玉的新任务'
            reason='另有李子玉同名角色，2148第44集'
        yield [name,sha(f.read_bytes()),0,len(hits),reason]
def compare(p,v,b):
    cat=before(p,'sources/cloud/catalog.csv');t=norm(b.decode())
    for k in ('N0028','N0094','N0095','S0442','2374','2501','S0908'):
        z=cat[k]
        peer=blob(p,BASE,'sources/cloud/text/'+k+'/manuscript.txt')
        assert sha(peer)==z['存本SHA256']
        yield [K,k,z['作品'],z['署名'],sha(peer),*longest(t,norm(peer.decode()))]
    if str(v)=='-':return
    for k,root,f in [('2502','037','02 整理正文'),('2503','037','00 存本'),('2607','065','02 整理正文'),('2793','097','02 整理正文'),('2909','213','02 整理正文')]:
        z=cat[k];peer=(v/'cloud'/root/k/(f+'.txt')).read_bytes()
        assert sha(peer)==z['存本SHA256']
        yield [K,k,z['作品'],z['署名'],sha(peer),*longest(t,norm(peer.decode()))]
    index,=v.glob('library/*总集/底稿索引.csv')
    row,=[r for r in read(index)if r['卷号']=='2148']
    data=(index.parent/row['文件']).read_bytes()
    assert sha(data)==row['SHA256']
    z=data.decode().splitlines(keepends=True)
    assert z[2172].strip()=='第四十四节 李子玉的新任务'and z[2292].startswith('第四十五节')
    peer=''.join(z[2172:2292])
    yield [K,'2148/44',row['作品']+'·李子玉的新任务',row['作者'],sha(peer),*longest(t,norm(peer))]
def recover(b):
    x=b.decode();assert x.count('‘三百六十行’')==1 and '‘三百六十行’'in x.splitlines()[62]
    g=x.replace('‘三百六十行’','“三百六十行”').encode()
    assert sha(g)==F
    return g
def lines(c,b,a):
    raw=recover(b).decode().splitlines()
    marks={
        1:'母女讨论上学',3:'想上学',5:'家庭顾虑及年龄',7:'向巡警询问',9:'李子玉',11:'明确询问女学',13:'答应探询',
        15:'提案',17:'课程与目标',19:'来访者',21:'课程意见分歧',23:'基础课及分科建议',25:'邓雨然自述',
        27:'外貌',29:'杜雯印象',31:'课程建议',33:'主动请教识字课',35:'选师',37:'岗位分工',39:'思想要求',41:'培训',
        43:'李子玉报信',45:'黄金珠回应',47:'母女情绪',49:'珍藏传单',51:'入学感受，才艺列举无唱段',
        53:'育儿课示范',55:'课后发问',57:'连问',59:'教师答话',61:'继续询问',63:'工程师定义，沿027内引',65:'算学问题',67:'职业选择',
        69:'茶社会面',71:'善堂之问',73:'研究方向',75:'迟疑',77:'回应旧事',79:'体育课',81:'带课人选',83:'追问',85:'女学宗旨',
        87:'冲突现场',89:'询问双方',91:'发起者自述',93:'被打者报新名',95:'第一次制止粗话',97:'第二次制止，三星照符读，未认定原字',
        99:'点名双方',101:'双方申辩',103:'处境说明',105:'同学平等',107:'家庭经历',109:'追问归责',111:'另指其人',113:'辨明对象',115:'反应',117:'两人均为受害者',119:'受助之后',121:'主动关心',123:'教师处置，全文止'}
    idx=select(c/'school-113.csv',K)
    for n,z in enumerate(idx):
        start,end=int(z['起行']),int(z['止行'])
        for num,i in enumerate(range(start,end+1,2),1):
            x=(b if n else a).decode().splitlines()[i-1]
            y=raw[i-1] if n else x
            wl=i+46+2*(n-1) if n else i+36
            yield [K,z['用途'],i,n+1,z['PID'],num,i+4 if n else i,wl,length(x.encode()),sha(y),sha(x),marks[i]if n else '完结说明'if num==1 else'外一篇意向',z['快照定位']]
def verify(v,p,stage=None,full=False,wiki=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';d=c/'text'/K
    b=(stage/'02 整理正文.txt'if stage else d/'manuscript.txt').read_bytes()
    a=(stage/'附录/001.txt'if stage else d/'annex/001.txt').read_bytes()
    data=select(stage/'来源与校记.csv',K) if stage else select(c/'catalog.csv',K)+select(c/'ready.csv',K)
    assert len(data)==(1 if stage else 2)
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类']]==[NAME,AUTHOR,H,'A']for r in data)
    assert sha(b)==H and length(b)==3932 and len(b)==11914 and len(norm(b.decode()))==3334
    assert sha(a)==A and length(a)==45 and '完结了'in a.decode().splitlines()[0] and '外一篇'in a.decode().splitlines()[2]
    assert '没有就算了'in a.decode().splitlines()[2]
    raw=recover(b);g=a+b'\n'+raw;assert sha(g)==G
    chapters=select(c/'chapters-113.csv',K);notes=select(c/'annex-113.csv',K)
    assert len(chapters)==7 and len(notes)==1 and notes[0]['SHA256']==A
    if stage:
        assert read(stage/'目录.csv')==chapters and read(stage/'附录目录.csv')==notes
    else:
        assert select(c/'chapters-480.csv',K)==chapters and select(c/'annex-480.csv',K)==notes
        job,=select(p/'production/list.csv',K)
        assert job['版本指纹']in(H,H[:12])and job['可开始制作']=='是'
    parts=[((stage/'分章'if stage else d/'chapters')/f'{j:03}.txt').read_bytes()for j in range(1,8)]
    assert b''.join(parts)==b
    posts=select(c/'school-113.csv',K);assert len(posts)==8
    content=[]
    for n,(r,x,entry) in enumerate(zip(posts,[a]+parts,notes+chapters,strict=True)):
        assert r['作者']==AUTHOR and int(r['原楼'])==n+1 and r['快照定位']==entry['来源']
        assert sha(x)==entry['SHA256']==r['分件SHA256']and length(x)==int(entry['非空白字符'])
        u,w=int(r['起行']),int(r['止行'])
        if n:
            assert int(entry['起行'])==u and int(entry['止行'])==w+(n<7)
            assert ''.join(b.decode().splitlines(True)[u-1:w+(n<7)]).encode()==x
        q='<br>'.join((raw if n else a).decode().splitlines()[u-1:w:2])
        assert sha(q)==r['原发内容HTMLSHA256']and len(q.split('<br>'))==int(r['段数'])
        content.append(dict(pid=int(r['PID']),author=AUTHOR,floor=n+1,published=r['原页发文时间'],source=r['快照定位'],content=q))
    t=['']+b.decode().splitlines()
    assert len(t)==124 and len(set(r for r in t if r))==62
    assert all(r.count('“')==r.count('”') and r.count('‘')==r.count('’')for r in t)
    assert b.decode().count('“')==83 and b.decode().count('‘')==1
    assert b.count(b'*')==3 and t[97][1:4]=='***'and '你也不许'in t[97]
    assert content[-1]['content'].split('<br>')[5]==t[97]and content[-1]['pid']==106651959596
    assert [i for i,x in enumerate(t)if '唱'in x]==[51]and '会唱歌'in t[51]
    for i,w in [(11,'女学'),(25,'邓雨然'),(45,'上学'),(67,'豆腐'),(85,'女学堂'),(91,'小翠凤'),(93,'罗红星'),(95,'脏话'),(99,'周小云'),(99,'罗红星'),(101,'周小云'),(101,'罗红星'),(107,'我爹爹'),(109,'罗红星'),(111,'玉香'),(113,'冤有头'),(117,'受害者'),(121,'疼吗'),(123,'你们两个')]:assert w in t[i],i
    wb,=select(c/'wayback-121.csv',K)
    assert [wb[n]for n in ('修订号','旧页行','快照行','宽度')]==['14499','155','88','3']
    assert wb['快照行SHA256']==wb['旧行SHA256']==sha(t[97])
    records=list(lines(c,b,a))
    assert [list(z.values())for z in read(ROOT/'girls-lines-480.csv')]==[list(map(str,r))for r in records]
    hit=read(ROOT/'girls-hits-480.csv')
    assert len(hit)==3 and {r['对照']:int(r['对照归一偏移'])for r in hit}=={K:0,'L2370/2931':37,'W'+NAME:363}
    assert all(r['选本归一偏移']=='0'and r['连续字数']=='3334'for r in hit)
    comparisons=list(compare(p,v,b));assert all(r[-1]<15 for r in comparisons)
    assert [list(z.values())for z in read(ROOT/'girls-compare-480.csv')][:len(comparisons)]==[list(map(str,z))for z in comparisons]
    if str(v)!='-':
        d0=v/'cloud/027'/K;d1=v/'cloud/113'/K
        assert (d0/'00 存本.txt').read_bytes()==raw and json.loads((d1/'2370-author.json').read_text())==content
        for z in [d0,d1]:assert (z/'02 整理正文.txt').read_bytes()==b and (z/'附录/001.txt').read_bytes()==a
        assert parts==[x.read_bytes()for x in sorted((d1/'分章').glob('*.txt'))]
        assert [list(z.values())for z in read(ROOT/'girls-receipts-480.csv')]==[list(map(str,z))for z in receipts(v)]
        idx,=v.glob('library/*总集/底稿索引.csv');r=read(idx)[2929]
        assert r['卷号']==K and (idx.parent/r['文件']).read_bytes()==g and norm(g.decode())[37:]==norm(b.decode())
    if wiki or str(v)!='-':
        w=blob(wiki,WR,'data/wikitext/'+NAME+'.txt')if wiki else(d0/'对照/旧页.txt').read_bytes()
        if str(v)!='-':assert w==(d0/'对照/旧页.txt').read_bytes()
        assert sha(w)==W and norm(w.decode())[363:3697]==norm(b.decode())
        orig=['']+w.decode().splitlines()
        assert '未完结'in orig[26]and AUTHOR in orig[10]and '5092175280'in orig[11]
        assert all(sha(orig[r[7]])==r[9]for r in records)
    jobs=before(p,'production/list.csv')
    assert len(jobs)==2213 and [k for k,r in jobs.items()if any(q in r['作品'] for q in KEYS)]==[K]
    assert [k for k,r in jobs.items()if r['版本指纹']in(H,H[:12])]==[K]
    assert jobs[K]['可开始制作']=='待核'and all(jobs[K][n]=='未见'for n in ['已生成音频','已制成视频','已上传B站'])
    assert all(jobs[k]['已生成音频']=='是'for k in ('N0028','N0094','N0095','2148'))
    if full:
        assert str(v)!='-'
        full_project(v,b);corpus(v,p,b)
    print('2370 原发八楼，七件62段3932字，附录45字。异作比对',len(comparisons),'项。全库复验',bool(full))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
