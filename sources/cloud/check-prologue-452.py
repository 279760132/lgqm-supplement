"""452《二世三书》序章。私库或 -、公库、可选暂存目录。另可指定 --all、--wiki、--north、--threads。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,gzip,json
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='68c08ba93dfdfccb927db5bdc95aa817940deccd'
K='2139';AUTHOR='guojiageyan / 国家格言 / 天王云国度';NAME='二世三书'
H='5428e6c251f01199333fe28b5192cf97b4fb2ae89b583979ba19fb3a0ada94de'
F='b6f33c1c474fe9e6613ac08dec98eadd3c21bfc67c386ab15468f9dd27f56bf9'
KEYS=['guojiageyan','国家格言','天王云国度','723350','5403771135','30740902','二世三书','吴炬','吴萌萌']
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
    assert same==[(K,'1',F,0,228,5075)],same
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
    assert len(ref)==1623 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1626 and hits==[(K,0,0,6459)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(key,r)for r in read(folder/name) for key,t in r.items() if K in str(t)] if name.endswith('.csv')else[]
        fields=sorted(key for key,_ in matches)
        assert all(k=='SHA256'for k in fields)
        if name=='逐集视频.csv':
            assert sorted((r['卷号'],r['分P'])for _,r in matches)==[('0102','18'),('1010','22'),('2019','42')]
            note='编号仅在0102分P18、1010分P22及2019分P42的摘要内偶合'
        elif name=='底稿对照.csv':
            assert [(r['卷号'],r['原序'])for _,r in matches]==[('2014','34'),('2024','5')]
            note='编号仅在2014原序34及2024原序5的摘要内偶合'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='未见题名、署名、原帖号、专栏号或吴炬及吴萌萌'
        yield [name,sha(data),0,len(matches),note]
def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ('2577','2737','2186','2262'):
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if v:
        for t,k in zip(['065','049','095'],['2625','N0079','2168']):
            r,=select(c/'catalog.csv',k)
            data=(v/'cloud'/t/k/'02 整理正文.txt').read_bytes()
            assert sha(data)==r['存本SHA256']
            yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
def target(c):
    return select(c/'chapters-091.csv',K)[0]['来源']
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def dense(s):return ''.join(s.split())
def wikirow(i):
    return i+(56 if i==1 else 55 if i<25 else 54 if i<65 else 55 if i<71 else 54 if i<189 else 53)
def positions(c,b):
    l=['']+b.decode().splitlines();url=target(c).split('#')[0]
    for i in range(1,250,2):
        j=wikirow(i);u=l[i]
        frame='原题'if i==1 else('访马千瞩'if i<55 else '文澜江'if i<65 else '吴炬离馆'if i<167 else '归家及晚餐'if i<243 else '书房')
        post=''if i==1 else(10753304 if i<55 else 10768510 if i<65 else 10778563)
        yield [K,1,i,j,len(u),sha(u),frame,post,url+f'#L{j}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'prologue-{kind}-452.csv')]==[list(map(str,r))for r in lines]
ALT=[(73,'拿回明信片','他拿回明信片'),(79,'书架上的报纸编号，听到这里，哑然失笑','书架上报纸编号，听到这里，他哑然失笑'),
 (101,'愿天主保佑你','愿上帝保佑你'),(153,'他回头看','回头看'),(175,'白定窑瓶','定窑白'),(187,'炒三黄','炒三黄①'),
 (209,'他翻下一页时','他要翻下一页的时候'),(215,'她摘下套袖','摘下套袖'),(231,'她的傻儿子一下','这傻儿子一下子'),(243,'陇右事件调查报告”','陇右事件调查报告”②')]
def changes(b):
    lines=b.decode().splitlines(keepends=True)
    for i,a,z in ALT:
        u=lines[i-1];assert u.count(a)==1
        before=sha(''.join(lines));lines[i-1]=u.replace(a,z);after=sha(''.join(lines))
        yield [K,i,u.index(a)+1,wikirow(i),a,z,10778563,'注号还原'if i in(187,243)else '北朝异文',before,after]
    for i,a,z in reversed(ALT):
        assert lines[i-1].count(z)==1
        lines[i-1]=lines[i-1].replace(z,a)
    assert ''.join(lines).encode()==b
def layer(b,notes,alt=False):
    l=['']+b.decode().splitlines()
    for i,a,z in ALT:
        if alt or i in (187,243):l[i]=l[i].replace(a,z)
    if alt:return l
    f=notes[0]+b'\n'+('\n'.join(l[1:])+'\n\n').encode()+notes[1]+b'\n'+notes[2]
    assert sha(f)==F
    return f
def wcheck(data,b):
    assert sha(data)=='18c60e200106e0ce3cc54ed9f9d51a38a17d530d1e3c8fef86674ad900d51c45'
    w=['']+data.decode().splitlines()
    assert all(t in w[i]for i,t in [(7,'guojiageyan'),(8,'723350'),(10,'国家格言'),(11,'5403771135'),(16,'天王云国度'),(17,'30740902'),(27,'未完结'),(40,'三部'),(46,'图片形式'),(57,'==序章=='),(319,'序章已经更完')])
    assert [i for i in range(57,303)if w[i]]==[wikirow(i)for i in range(1,250,2)]
    c=lambda j: ('\n\n'.join(w[i].strip('=').replace("'''",'')for i in j)+'\n').encode()
    notes=[c(range(38,47,2)),c([309,311]),c([319])]
    assert c([wikirow(i)for i in range(1,250,2)]).decode().replace('①','').replace('②','').encode()==b
    return layer(b,notes)
POSTS={10:(12,'写作计划'),114:(116,'杜雯拜访'),184:(186,'文澜江'),284:(292,'当日计划'),296:(298,'吴炬归家'),302:(304,'二注'),308:(310,'明示序章已完且可能断更'),330:(336,'答疑'),340:(350,'答疑')}
def fixed(n,doc):
    z=dict(zip([i for i,t in enumerate(n)if '于 'in t and '发表了：'in t],doc['posts'],strict=True))
    assert [i for i in z if i>308 and z[i]['uid']==doc['author']]==[330,340]
    for i,(j,label) in POSTS.items():
        x=z[i];assert x['uid']==doc['author'] and n[i]=='guojiageyan 于 '+x['post_time']+' 发表了：'
        url=f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/723350.md#L{i}-L{j}'
        yield [K,x['pid'],x['post_time'],i,j,sha(x['content']),sha(n[j]),label,url]
def ncheck(n,b):
    assert '三部'in n[12] and '序章已经更完'in n[310] and '断更'in n[310] and '6月22日'in n[304]
    q=layer(b,None,True)
    for i,a,z in [(116,3,53),(186,55,63),(298,65,249)]:
        assert dense(n[i].split(' 编辑 ',1)[1])==dense(''.join(q[a:z+1]))
    for r in read(ROOT/'prologue-posts-452.csv'):
        assert sha(n[int(r['证据行'])])==r['行SHA256']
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
        folder=parent/'chapters';chapters=select(c/'chapters-452.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-452.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)


    assert sha(b)==H and len(b)==22946 and length(b)==7579
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==6459 and sha(z)=='2d7b327dd509b8604d375717102206be988e2a2d736365ad5f3c02d4c1396728'
    assert len(l)==250 and b.endswith('……”\n'.encode())
    assert all(bool(x)==bool(i%2)and x.count('“')==x.count('”')for i,x in enumerate(l))
    assert len(set(l[1::2]))==125 and not re.search('[＊*□�]|待续|引唱|图片',s)
    assert l[1]=='序章'and '杜雯'in l[3]and '文澜江'in l[55]and '吴炬'in l[67]and '二叔'in l[249]
    assert chapters==select(c/'chapters-091.csv',K)==select(ROOT/'chapters-452.csv',K)
    assert len(chapters)==1 and [q.name for q in folder.glob('*.txt')]==['001.txt']
    assert (folder/'001.txt').read_bytes()==b
    assert list(chapters[0].values())==[K,'1','序章','1','249','7579',H,dest]
    for label,h in [('compare', '217e65a98701c3de848a5792d01eee84a7615e8e04f19b07255a30474a91778d'), ('hits', '01b8690ca1248ae851af3d3ed7cc18b10e1441b4f08ae658f331b31118d252e8'), ('lines', '74d77fbfaabbcd8ba85addab0cdaee12c0b61d5411cedd5947c62df075360771'), ('posts', '0c4c4a18b2572c9b346dafd382b554a84923f206cbf77e9f08f32d22bd01b36e'), ('receipts', '281e231f6cd351eaeaaec0e23a37960ed4619fc858d58182e031f2f34ffa44ca'), ('variants', '03b7fed35100e8008010435ad139c551d00a4a4fdc332659a09bbb7fe6c622f6')]:
        assert sha((ROOT/f'prologue-{label}-452.csv').read_bytes())==h,label
    pairs=read(ROOT/'prologue-compare-452.csv')
    assert [list(q.values())for q in pairs[:4]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',positions(c,b))and proof('variants',changes(b))
    wh=select(c/'witnesses-091.csv',K)
    assert [q['SHA256']for q in select(ROOT/'witnesses-452.csv',K)]==[H,F]+[q['SHA256']for q in wh]
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-452.csv',K)}
    assert refs=={'L2139/2696':(6459,5075),'W'+NAME:(6459,5075),K:(6459,6459),'N723350':(6428,1373)}
    unions={};mx={};books={K:z}
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert ref=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
        raw=blob(wiki,ref,file);books['L2139/2696']=norm(wcheck(raw,b).decode())
        books['W'+NAME]=norm(raw.decode())
    if north:
        nn=blob(north,NR,'content/beichao/723350.md').decode()
        books['N723350']=norm(nn);n=['']+nn.splitlines()
        ncheck(n,b)
    if threads:
        assert north
        with gzip.open(threads,'rb')as f:
            doc=next(obj for row in f if b'723350'in row and str((obj:=json.loads(row))['tid'])=='723350')
        assert proof('posts',fixed(n,doc))
    if str(v)!='-':
        d=v/'cloud/091'/K
        f=(d/'00 存本.txt').read_bytes()
        assert sha(f)==F and (d/'分章/001.txt').read_bytes()==b and (d/'02 整理正文.txt').read_bytes()==b
        assert wcheck((d/'对照/旧页原档.txt').read_bytes(),b)==f
        notes=[(d/'附录'/f'{i:03}.txt').read_bytes()for i in (1,2,3)]
        assert [sha(note)for note in notes]==[q['SHA256']for q in select(c/'annex-091.csv',K)]
        assert layer(b,notes)==f
        for r in wh:
            assert sha((d/'对照'/(r['版本']+'.txt')).read_bytes())==r['SHA256']
        pool=v/'library'
        orig,=(pool/'临高启明同人底稿总集/历史底稿/21xx').glob('2139 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2139 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==f for x in [*col,orig])
        books['L2139/2696']=norm(f.decode())
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    for q in read(ROOT/'prologue-hits-452.csv'):
        key=q['对照'];i,j,n=[int(q[t])for t in ('选本归一偏移','对照归一偏移','连续字数')]
        assert n>=15 and 0<=i<=len(z)-n
        unions.setdefault(key,set()).update(range(i,i+n));mx[key]=max(mx.get(key,0),n)
        if key in books:assert z[i:i+n]==books[key][j:j+n],(key,i,j,n)
    assert len(unions)==4 and all((len(u),mx[k])==refs[k] for k,u in unions.items())
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2199 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert {k for k,r in records.items()if any(z in r['作品']for z in KEYS)}=={K}
        full_project(v,b);corpus(v,p,b)

    print(K,'序章7579字，八段异文两注逆验。','091、总集、编校、续校、七表及七稿核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','北朝三帖与声明核合。'if north else'','发文号核合。'if threads else'','总集3523件、449基线1626组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path);a.add_argument('--threads',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north,arg.threads)
