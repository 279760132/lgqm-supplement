"""467复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与464历史。--wiki 另核本地原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='3ca6b594ced298de0ee5375f9b1705a8e7bb44bd'
K='2830';AUTHOR='3jsos';NAME='钢与火的躯壳'
H='746ae95f7d71b7a05d4323d732a9b9f190cb91e8c3f6adda2a0f6bea31049d00'
F='319c3e110408d877f064e58424950e6ccc3fab91bb6b88f527866fc7e9d4635c'
A='2db35520fa799540112c781317580341404f8f32868e825bc5ffb08f4901ebf0'
W='f35b399ce86d6ca24e11b575835b87ec2e94429bc466353c2ccb96561511c4ef'
WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
RR='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
KEYS=['3jsos','沈昌杰','钢与火','元技委','元老院技术统筹委员会','元老院统筹技术委员会']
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
    assert same==[(K,'1',F,0,71,1994)],same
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
    assert len(ref)==1630 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1633 and hits==[(K,0,0,1994)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(tag,key,r)for r in read(folder/name)for key,t in r.items() for tag in [K,'3425']if tag in str(t)]if name.endswith('.csv')else[]
        if name=='逐集视频.csv':
            assert len(matches)==9 and all(key in ('CID','SHA256')for _,key,_ in matches)
            note='2830七处、3425两处，仅CID及摘要内'
        elif name=='底稿对照.csv':
            assert len(matches)==4 and all(key=='SHA256'or key=='阅读地址' and r[key].endswith('#L3401-L3425')for _,key,r in matches)
            note='2003原序57链接末行3425，另三处仅摘要'
        else:
            assert not matches and all(tag not in data.decode('utf-8-sig')for tag in [K,'3425'])
            note='未见原题、元技委、署名或沈昌杰'
        yield [name,sha(data),0,len(matches),note]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def episodes(v,wiki,b):
    root=v/'library/临高启明同人底稿总集'if v else None
    if v:
        idx=read(root/'底稿索引.csv')
        vids=read(v/'records/audio/逐集视频.csv')
    for q in read(ROOT/'club-episodes-467.csv'):
        h=q['总集原稿SHA256'];order=q['总集原序'];vol=q['卷号'];n=int(q['归一字符'])
        z=None
        if v:
            it=idx[int(q['总集索引行'])-2]
            assert it['卷号']==vol and it['原序']==order and it['篇名']==q['篇名']
            raw=(root/it['文件']).read_bytes();assert sha(raw)==h==it['SHA256']
            z=norm(raw.decode())
            r,=[x for x in vids if x['卷号']==vol and x['分P']==q['分P']]
            assert (r['BV'],r['CID'])==(q['BV'],q['CID']) and it['篇名']in r['标题']
        if wiki:
            md=blob(wiki,RR,'content/'+vol+'/'+order+'.md')
            assert sha(md)==q['原书库文档SHA256']
            y=norm(md.decode())[45:45+n]
            if z:assert y==z
            z=y
        if z:
            assert len(z)==n and list(map(str,longest(norm(b.decode()),z)))==list(q.values())[-3:]
def compare(p,v,b):
    c=p/'sources/cloud'
    for key in ['2726','S0749']:
        if key=='S0749' and not v:break
        r,=select(c/'catalog.csv',key)
        data=((v/'cloud/035/S0749/02 整理正文.txt')if key=='S0749'else c/'text/2726/manuscript.txt').read_bytes()
        assert sha(data)==r['存本SHA256']
        yield [K,key,r['作品'],r['署名'],sha(data),*longest(norm(b.decode()),norm(data.decode()))]
def target(c):
    return select(c/'chapters-103.csv',K)[0]['来源'].split('#')[0]+'#L42-L89'
def wikirow(i):
    return {1:42,5:45,7:47,9:49,11:50}.get(i,i+38)
def positions(c,b,a):
    url=target(c).split('#')[0]
    for kind,x in [('附录',a),('正文',b)]:
        for i,t in enumerate(x.decode().splitlines(),1):
            if not t:continue
            j=wikirow(i)if kind=='正文'else (38 if i==1 else 39)
            pos=i+4 if kind=='正文' else i
            label='简介及开坑说明'if kind=='附录'else '居中题名，另有存本第7行闭合符'if i==1 else '史论和内部题署'if i<=13 else '聚会与倒叙'if i<=25 else '首次入会至进入包厢'
            yield [K,kind,i,pos,j,len(''.join(t.split())),sha(t),label,url+f'#L{j}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'club-{kind}-467.csv')]==[list(map(str,r))for r in lines]
TRIAL=[(7,117,'的的','的','连续两字为同一处定语标记，试读一次'),
 (7,224,'被理所当然被','理所当然被','同一被动式两处被，连读保留后者'),
 (25,13,'拉近','拉进','下段说加入，同音只作参校'),
 (25,41,'的时提起','时提起','指查资料时提起，或为时候脱字，未据推测补字'),
 (25,75,'”直到','”。直到','引语止，转叙述者，试加句间停顿')]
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
        folder=parent/'chapters';chapters=select(c/'chapters-467.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-467.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    a=(stage/'附录/001.txt' if stage else parent/'annex/001.txt').read_bytes()
    assert sha(b)==H and length(b)==2162 and len(b)==6515 and b.endswith(b'\n')
    assert sha(a)==A and length(a)==79
    assert chapters==select(c/'chapters-103.csv',K)==select(ROOT/'chapters-467.csv',K)
    files=sorted(folder.glob('*.txt'));assert [q.name for q in files]==['001.txt','002.txt']
    assert b==b''.join(q.read_bytes()for q in files)
    for i,(q,row)in enumerate(zip(files,chapters,strict=True)):
        y=q.read_bytes()
        assert sha(y)==row['SHA256'] and length(y)==int(row['非空白字符'])
        assert y==b''.join(b.splitlines(keepends=True)[int(row['起行'])-1:int(row['止行'])])
        assert row['来源'].endswith(['#L42-L50','#L51-L89'][i])
    annex=select(ROOT/'annex-467.csv',K)
    assert annex==select(c/'annex-103.csv',K)
    if stage:assert read(stage/'附录目录.csv')==annex
    assert annex[0]['SHA256']==A and annex[0]['来源'].endswith('#L38-L39')
    assert [q['SHA256']for q in select(ROOT/'witnesses-467.csv',K)]==[H,F,A,W]
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==1994 and sha(z)=='3b80ae1a374cddae2280ac94b9998f3876501477ff5aba61beb91cc9ca18f013'
    assert len(l)==52 and len({t for t in l if t})==25 and all(bool(t)==bool(i%2 and i!=3)for i,t in enumerate(l))
    assert all(t.count('“')==t.count('”')for t in l)and s.count('“')==14
    assert not re.search('[＊*□�]|待续|引唱|图片',s)
    for i,t in [(1,NAME),(11,'技术统筹委员会'),(13,'沈昌杰著'),(15,'132包厢'),(19,'工业党人'),(25,'罗海涛'),(27,'伏波军技术本部'),(39,'工业党的战车'),(41,'新人就欢迎完了'),(49,'132包厢'),(51,'第一次进入'),(51,'工业党的战车')]:assert t in l[i]
    f=a+b'\n=='+NAME.encode()+b'\n\n==\n\n'+s.split('\n',4)[4].encode()
    assert sha(f)==F and length(f)==2245 and norm(f.decode())[71:]==z
    old,=select(c/'editions-103.csv',K)
    assert old['归一SHA256']==sha(norm(f.decode()))and old['基线SHA256']==F and old['整理SHA256']==H
    ed,=select(ROOT/'editions-467.csv',K)
    assert ed==old|{'归一SHA256':sha(z)}
    link,=select(p/'sources/links.csv',K)
    assert link['原题']=='钢与火的躯壳 ——元技委纪事'and link['署名或账号']==AUTHOR and 'thread-3425-'in link['入口']
    for label,h in [('compare', '7c1ead2e020d4d8b5d33ff686dd93fb137b314e3185f31fa1b6ed197c89ab745'), ('episodes', '75951382acbb92e735e725ff7706761fd2ae734328a8d849e3a614c9e7130e7d'), ('hits', 'a4186901732c8bb5de71891d931c5bcbd15300aecde3df0153c3e9073ed9426b'), ('lines', '094db3bb0434d15b7c98e45a4a4ef03d0450c9d291e12f6a83278e7fa4855d49'), ('receipts', '97e4acc343343b4ec9ce799b7427dd2b857e6d9f88bfd18d1715b9b1d5d28690'), ('trial', '1e06e76fcb49c228e747ae8c922120fb36acc5ee523f89c74b2bfe31afc980b5')]:
        assert sha((ROOT/f'club-{label}-467.csv').read_bytes())==h,label
    assert proof('lines',positions(c,b,a))and proof('trial',trial(b))
    assert list(read(ROOT/'club-compare-467.csv')[0].values())==list(map(str,next(compare(p,None,b))))
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-467.csv',K)}
    assert refs=={K:(1994,1994),'L2830/3405':(1994,1994),'W'+NAME:(1988,1988)}
    assert proof('hits',[[K,'L2830/3405',0,71,1994],[K,'W'+NAME,6,362,1988],[K,K,0,0,1994]])
    episodes(v if str(v)!='-'else None,wiki,b)
    def old_page(raw):
        assert sha(raw)==W
        w=['']+raw.decode().splitlines()
        assert AUTHOR in w[15]and 'thread-3425-'in w[16]and '第一章更新中'in w[16]
        assert '2019年11月8日'in w[16]and '2020-03-08'in w[20]and '2020-03-08'in w[21]
        assert '未完结'in w[27]and '待转正'in w[29]
        assert (w[38].strip("'")+'\n\n'+w[39]+'\n').encode()==a
        assert w[42]=='==<center>'+NAME+'</center>=='and w[90]=='{{首行缩进end}}'
        assert [w[i]for i in range(43,len(w))if w[i]and i<90]==[t for t in l[2:]if t]
        assert all(t==w[wikirow(i)]for i,t in enumerate(l)if i>=5 and t)
        assert norm(raw.decode())[362:362+1988]==z[6:]
    if wiki:
        assert unquote(urlsplit(dest).path).endswith(WR+'/data/wikitext/'+NAME+'.txt')
        old_page(blob(wiki,WR,'data/wikitext/'+NAME+'.txt'))
        t=blob(wiki,WR,'data/wikitext/结局之外的结局.txt').decode().splitlines()
        assert AUTHOR in t[14]and 'tid=3427'in t[15]
    if str(v)!='-':
        d=v/'cloud/103'/K
        assert (d/'00 存本.txt').read_bytes()==f and (d/'02 整理正文.txt').read_bytes()==b and (d/'附录/001.txt').read_bytes()==a
        assert all((d/'分章'/q.name).read_bytes()==q.read_bytes()for q in files)
        old_page((d/'对照/旧页原档.txt').read_bytes())
        assert read(d/'目录.csv')==chapters and read(d/'附录目录.csv')==annex
        directory=(v/'cloud/135/directory.tmp').read_text().splitlines()
        for start,no,name,h in [
            (16832,'1268',NAME,'ed9b24d5e769c05b7b7edc3db5570104187f2c15d8c3700324ca8cdba9c7c674'),
            (16845,'1269','结局之外的结局','236b6278fcfcc2f1150ccc741a64eb21e79bb021558931ad92c8b4920c7d71d2'),
            (17248,'1300','科技杂论','c25502842a0d96c86d29b51c0623f5ad94efe28c10bcd15739f6c6ea0e25dcf7')]:
            item=directory[start-1:start+9]
            assert sha('\n'.join(item)+'\n')==h
            cols=[re.sub('<[^>]+>','',t).strip()for t in item]
            assert cols[:3]==[no,name,AUTHOR]
            if no=='1268':assert cols[5:]==['2019-11-05','2019-11-06','未完结','待转正','1.3']
        pool=v/'library';root=pool/'临高启明同人底稿总集'
        orig,=(root/'历史底稿/28xx').glob('2830 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2830 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==f for x in [*col,orig])
        idx=read(root/'底稿索引.csv');row=idx[3403]
        assert [row[t]for t in ('卷号','原序','作品','作者','SHA256')]==[K,'1',NAME,AUTHOR,F]
        assert [r['卷号']for r in idx if re.search('3jsos|元技委|工业党|沈昌杰|钢与火|技术本部',r['篇名']+r['作者'])]==['1008','1008','2726',K]
        assert proof('receipts',project_receipts(v)) and proof('compare',compare(p,v,b))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2206 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert records['2726']['制作范围']=='音频 1/1 集'and records['2726']['版本指纹']=='bcfafc12a43d'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        full_project(v,b);corpus(v,p,b)
    print(K,'正文两件2162字，简介79字，五处试校及总集回拼核合。','103、历史存稿、目录及七表核合。'if str(v)!='-'else'公开核验。','旧页与1008两章核合。'if wiki else'','总集3523件及464基线1633组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
