"""503复验。参数为私库根目录或 -、公库根目录、可选暂存分书目录。--all 核500基线及私库，--wiki 核原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,json,runpy
from pathlib import Path
BASE='e9e5c71c856582904a92981261a51accd3ddf819'
A=K='S0508';NAME='澳宋华尔街';AUTHOR='我锄禾o你当午'
OR='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
H='82463508b7ba59827e5afca316cae4ad916b900aa5802d9fe85dc93f57be0c44'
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
    assert same==[],same
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

def longest(s,y):
    if s in y:return 0,y.index(s),len(s)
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
    assert len(ref)==1653 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1656 and sorted(hits)==EXPECTED,(n,hits)
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'finance-{kind}-503.csv')]==[list(map(str,r))for r in lines]
EXPECTED=[('S0477',7410,24827,190),(K,0,0,16113)]
TOPIC=['楚河从济州返临高，提出向南洋公司交方案求职','提议在BBS遇冷，决定找周围','到广州，获约谈并介绍融资目标','提出股债并举，周围接受继续讨论','受托研究股权架构，职位尚无承诺','结构确定，带方案赴金融口，募集计划基本按楚河设计','协商分工，周围表态支持，孟贤答应承销，费用未定']
TRIAL=[(1,'言言自语','自言自语','惯用语校读提示'),(112,'虚伪的的道别','虚伪的道别','连续的字重排，校读可并读'),(208,'印花税你到不用担心','印花税你倒不用担心','语气副词，读音同'),(210,'风险最大风险的环节','风险最大的环节','按上下句主干合读重复词'),(212,'则无旁贷','责无旁贷','固定词，读音同')]
COMMENTS=[
(7,'方案与求职两层动机。'),(11,'BBS遇冷。'),(35,'决定直接找周围。'),(59,'收到约谈。'),(61,'提案预算目标。'),(96,'两本共用融资方案内容之一。'),(98,'股票和债券金额，两本细节有别。'),(102,'22万与8万合30万。'),(103,'另10万来自元老院，共40万。'),(110,'周围要楚河进一步研究股权。'),(113,'无职位承诺，不推定任命。'),(130,'节点455前半。'),(131,'节点455内换行后半。'),(142,'备注一的数字属作者虚构。'),(144,'节点469前半。'),(145,'节点469内换行后半。'),(146,'原指示15％，作者指出合计110%，留备注二，不改为5%。'),(147,'与S0477有原始持股比例同文。'),(151,'楚河按元老个人5%推算。'),(152,'回引146行原指示后半，重复47归一字有意。'),(157,'股权结构方案定下，向金融口送审。'),(159,'新方案51、5、5、39合100%，有别于146行旧指示。'),(161,'按楚河设计的计划，尚未发行。'),(163,'总筹资额为计划数。'),(184,'股票简称与称为相邻。'),(196,'做市商一词前另有做字。'),(197,'做做市商与196同义。'),(199,'每日日终指每日交易结束。'),(209,'登记过户与交易分工。'),(211,'周围明确支持，建议立即开始。'),(212,'孟贤代表德隆表示同意，提出费用问题。'),(213,'对谈止于答允商谈承销费，未交代数额。')]
def source_map(c,b,parts,ann):
    pos=select(c/'positions-142.csv',K);ch=select(c/'chapters-142.csv',K)
    assert len(pos)==9 and len(ch)==7
    lines=['']+b.decode().splitlines();mapped={}
    for j,r in enumerate(pos[:7]):
        head=int(ch[j]['起行']);end=int(ch[j]['止行'])
        raw=list(map(int,r['旧页行'].split(',')))
        assert sha(parts[j])==r['SHA256']
        for no in raw:
            for at in range(1+int(no in [455,469])):
                assert head not in mapped
                mapped[head]=(no,at);head+=1
        assert head-1==end
    assert len(mapped)==207 and sorted(mapped)==[i for i,y in enumerate(lines)if y]
    assert all(sha(v)==r['SHA256']for r,v in zip(pos[7:],ann))
    return mapped
def chapters(c,b,parts,ann):
    mp=source_map(c,b,parts,ann)
    for j,r in enumerate(select(c/'chapters-142.csv',K)):
        i=int(r['起行']);k=int(r['止行']);a=mp[i][0];z=mp[k][0]
        yield [K,j+1,r['分件名'],a-1,a,z,i,k,k+(j<6),len(set(mp[m][0]for m in range(i,k+1))),k-i+1,r['SHA256'],TOPIC[j]]
def notes(c,b,parts,ann):
    mp=source_map(c,b,parts,ann)
    x=['']+b.decode().splitlines()
    for i,msg in COMMENTS:
        no,j=mp[i]
        yield [K,i,no,j+1,sha(x[i]),msg]
def trial(b):
    l=['']+b.decode().splitlines(True);rev=[]
    for i,a,z,msg in TRIAL:
        assert l[i].count(a)==1
        start=l[i].index(a)
        before=sha(''.join(l));l[i]=l[i].replace(a,z)
        yield [K,i,start+1,a,z,msg,before,sha(''.join(l))]
        rev.append((i,start,a,z))
    for i,j,a,z in rev[::-1]:
        assert l[i][j:j+len(z)]==z
        l[i]=l[i][:j]+a+l[i][j+len(z):]
    assert ''.join(l).encode()==b
def receipts(v):
    words=[K,NAME,'华尔街','楚河','我锄禾','你当午','南洋公司','31043','南洋债','东南亚控股','利益分配','股权架构','政治素人','股票交易所','南洋股份','金融','重回临高']
    for k in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        p=v/'records/audio'/k;data=p.read_bytes();y=data.decode('utf-8-sig')
        assert not any(s in y for s in words)
        num=y.count('7442');rg=[]
        if num:
            for j,r in enumerate(read(p),2):
                for col,val in r.items():
                    if '7442'in val:
                        assert col in ['CID','朗读正文SHA256','SHA256']
                        rg.append(str(j)+'行 '+r['卷号']+' '+col)
        assert len(rg)==num
        yield [k,sha(data),0,num,'、'.join(rg)]
    root=v/'library/临高启明同人底稿总集'
    assert not any(s in (r['作品']+r['作者']+r['篇名'])for r in read(root/'底稿索引.csv')for s in words)
RELATED={
 'S0477':'同一融资办法，交谈人物及金额不同，分列',
 'S0477-A':'另署续篇，不属于7442',
 'S0348':'同署，楚河出场，议题为披肩争吵',
 'S0220':'同署另作',
 'S0039':'同署未取，标题及帖号不同',
 'S0156':'同署未取，标题及帖号不同',
 'S0536':'同署同人物，原帖7833未取，不能推定同作',
 'S0789':'金融街题材，另署采访稿',
 'N0004-29':'重回临高近章题，另署战后返程',
 'S0215':'万鲸游另署，第85行仅在对话中提及书名'}
def related(v,p,b):
    cat={r['编号']:r for r in csv.DictReader(io.StringIO(blob(p,BASE,'sources/cloud/catalog.csv').decode('utf-8-sig')))}
    li={r['编号']:r for r in csv.DictReader(io.StringIO(blob(p,BASE,'production/list.csv').decode('utf-8-sig')))}
    assert len(li)==2230 and li[K]['已生成音频']=='未见'
    for k,msg in RELATED.items():
        r=cat[k];i=j=m=''
        if r['存本SHA256']:
            if k=='S0215':
                buf=(v/'cloud/043/S0215/02 整理正文.txt').read_bytes()
                assert NAME in buf.decode().splitlines()[84]
            else:buf=blob(p,BASE,'sources/cloud/text/'+k+'/manuscript.txt')
            assert sha(buf)==r['存本SHA256']
            if k=='S0348':assert buf.decode().count('楚河')==7
            i,j,m=longest(norm(b.decode()),norm(buf.decode()))
            assert (m==190 if k=='S0477'else m<15)
        else:assert r['分类']=='E'
        yield [K,k,r['作品'],r['署名'],r['分类'],li[k]['已生成音频'],r['存本SHA256'],i,j,m,msg,r['来源']]
def line(s,j):
    count=0
    for i,y in enumerate(s.splitlines(),1):
        count+=len(norm(y))
        if j<count:return i
    raise ValueError(j)
def hit_detail(b,extra,pairs):
    m=b.decode();u=extra.decode();s=norm(m);z=norm(u)
    for k,o,i,j,n in pairs:
        i,j,n=map(int,(i,j,n));assert k==K and o in (K,'S0477')
        a=m if o==K else u
        assert s[i:i+n]==(s if o==K else z)[j:j+n]
        yield [k,o,i,j,n,line(m,i),line(m,i+n-1),line(a,j),line(a,j+n-1),sha(s[i:i+n])]
def formal(wiki,b):
    buf=blob(wiki,OR,'content/0007/0296.md')
    assert sha(buf)=='af8f5fb5e09b8372e8016e1a3d1c92f8f13e26745ef47b642a70e0e3e3f779e3'
    y=buf.decode();assert 'title: 报喜'in y and '楚河'not in y
    i,j,n=longest(norm(b.decode()),norm(y.split('---',2)[-1]))
    assert n<15
    yield [K,'31043','已转正','第七卷　大陆-两广攻略篇 二百九十六节','报喜',i,j,n,sha(buf),'https://github.com/lzjluzijie/lgqm/blob/'+OR+'/content/0007/0296.md']

HASHES={'finance-chapters-503.csv': 'ba2070034cf43151d2c26dd27bb9b75a14323ec4e64a49be2610af0b604c7625', 'finance-formal-503.csv': '3101b7e8e70474485a7f9e30d915ffe7dba4cde071d4aa4e6d951da20070ec95', 'finance-hits-503.csv': '1c2b532719f1cf5d3c03b68ea26b0a3bfbc0a303e651462d946be57bfd02bbc2', 'finance-notes-503.csv': '2dc40f79c96339daf54a3f640bfaf8839cb25cd5a7f12c0b9009b6950643437a', 'finance-receipts-503.csv': '558873838631d86a4d72f9f903919b183ff6e0b344d5399aea31ac0446ac9b5d', 'finance-related-503.csv': 'b65890e61e5e5af190b0456492bb3cb6c8f3cdb2a3b8ed35fe640bf1e5f11a65', 'finance-trial-503.csv': '0c23cd8da1cecaf3b5461bb1229f3709afd6788be210ec0c2f615d7ff798e072'}
def verify(v,p,stage=None,full=False,wiki=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        f=stage/'分章';a=stage/'附录'
        ch=read(stage/'目录.csv');ax=read(stage/'附录目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        f=parent/'chapters';a=parent/'annex'
        ch=select(c/'chapters-503.csv',K);ax=select(c/'annex-503.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['可开始制作']=='是'and H.startswith(now['版本指纹'])and len(now['版本指纹'])>=12
    assert all(r['作品']==NAME and r['署名']==AUTHOR and r['存本SHA256']==H and r['分类']=='A'for r in data)
    assert sha(b)==H and length(b)==18180 and len(norm(b.decode()))==16113
    assert ch==select(ROOT/'chapters-503.csv',K)and ax==select(ROOT/'annex-503.csv',K)==select(c/'annex-142.csv',K)
    old=select(c/'chapters-142.csv',K)
    assert len(old)==7 and len(ax)==2
    assert ch==[dict(r,止行=str(int(r['止行'])+(i<6)))for i,r in enumerate(old)]
    assert len(list(f.glob('*.txt')))==7 and len(list(a.glob('*.txt')))==2
    x=['']+b.decode().splitlines();z=norm(b.decode());parts=[];ann=[]
    assert len(x)==214 and [i for i in range(1,len(x))if not x[i]]==[9,40,73,104,156,186]
    assert len(set(x))-1==207 and not re.search('[*＊□■�]',b.decode())
    assert all(y.count('“')==y.count('”')and y.count('（')==y.count('）')for y in x)
    assert '110%'in x[146]and '15％'in x[146]and '51%：5%：5%：39%'in x[159]
    assert '按照楚河的设计'in x[161]and '支持按照这个方案来'in x[211]and '没问题'in x[212]and '承销费用'in x[212]
    assert '好说好说'in x[213]and b.decode().count('楚河')==118
    assert not re.search('未完待续|下回分解|第八章',b.decode())
    start=1
    for j,(r,end,nq)in enumerate(zip(ch,[9,40,73,104,156,186,213],[5,29,30,30,44,19,24]),1):
        q=(f/f'{j:03}.txt').read_bytes()
        assert q==b''.join(b.splitlines(True)[start-1:end])
        assert [int(r[k])for k in ['顺序','起行','止行','非空白字符']]==[j,start,end,length(q)]
        assert sha(q)==r['SHA256']and q.decode().count('“')==nq
        assert len(q)-len(q.rstrip(b'\n'))==(2 if j<7 else 1)
        parts.append(q);start=end+1
    for j,(r,n) in enumerate(zip(ax,[148,58]),1):
        y=(a/f'{j:03}.txt').read_bytes()
        assert length(y)==int(r['非空白字符'])==n and sha(y)==r['SHA256']
        ann.append(y)
    assert b''.join(parts)==b and '融资'in ann[0].decode()and '应为5%？'in ann[1].decode()
    for file,h in HASHES.items():assert sha((ROOT/file).read_bytes())==h,file
    assert proof('chapters',chapters(c,b,parts,ann))and proof('notes',notes(c,b,parts,ann))and proof('trial',trial(b))
    assert select(ROOT/'witnesses-503.csv',K)==select(c/'witnesses-142.csv',K)
    assert select(ROOT/'editions-503.csv',K)==select(c/'editions-142.csv',K)
    e,=select(c/'serial-ends-350.csv',K)
    assert e['末非空行']=='213' and e['选本SHA256']==H and sha(x[213])==e['该行SHA256']
    listing,=select(c/'directory-135.csv',K)
    assert listing['目录状态']=='未完结'and listing['目录序号']=='1414'and listing['目录署名']==AUTHOR
    extra=(c/'text/S0477/manuscript.txt').read_bytes()
    assert sha(extra)=='8714f960fed3aba394f45ec90a41988b9d886a1fabb51f5d8914976f1ad3f0b6'
    assert '20万'in extra.decode().splitlines()[934] and '多了10万'in extra.decode().splitlines()[934]
    pairs=[list(row.values())[:5]for row in read(ROOT/'finance-hits-503.csv')]
    assert proof('hits',hit_detail(b,extra,pairs))
    covered={};mx={}
    for k,r,i,j,m in pairs:
        i,j,m=map(int,(i,j,m));covered.setdefault(r,set()).update(range(i,i+m));mx[r]=max(m,mx.get(r,0))
    overlap={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-503.csv',K)}
    assert overlap=={k:(len(t),mx[k])for k,t in covered.items()}=={K:(16113,16113),'S0477':(436,190)}
    if str(v)!='-':
        d=v/'cloud/142'/K
        assert b==(d/'00 存本.txt').read_bytes()==(d/'02 整理正文.txt').read_bytes()
        assert all(y==(d/f'分章/{j:03}.txt').read_bytes()for j,y in enumerate(parts,1))
        assert all(y==(d/f'附录/{j:03}.txt').read_bytes()for j,y in enumerate(ann,1))
        assert read(d/'目录.csv')==old and read(d/'附录目录.csv')==ax
        rec,=select(c/'witness-142.csv',K)
        raw=(d/'原页.json').read_bytes();g=json.loads(raw)
        assert sha(raw)==rec['归档SHA256']and g['原响应SHA256']==rec['响应SHA256']
        assert rec['修订']==g['版本']=='31043'and g['旧页']==rec['快照']
        assert all(u in g['页头']for u in [AUTHOR,NAME,'未完结','已转正','二百九十六节'])
        assert any('thread-7442-1-1' in q for q in g['引用'])
        assert len(g['节点'])==218
        assert [s for kind,s in g['节点'].values()if kind=='h2']==[q['分件名']for q in ch]
        assert runpy.run_path(str(c/'check-serials-142.py'))['build'](K,d)==[list(r.values()) for r in select(c/'positions-142.csv',K)]
        for j,(key,off)in source_map(c,b,parts,ann).items():assert x[j]==g['节点'][str(key)][1].splitlines()[off]
        assert proof('receipts',receipts(v))
    if wiki:assert proof('formal',formal(wiki,b))
    if full:
        assert str(v)!='-'
        assert proof('related',related(v,p,b))
        full_project(v,b);corpus(v,p,b)
    print(K,'七章18180字、两附206字核合。','142原档218节点及七表核合。'if str(v)!='-'else'','第七卷同序章核合。'if wiki else'','总集3523件及500基线1656组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path);a.add_argument('stage',type=Path,nargs='?')
    a.add_argument('--all',action='store_true');a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
