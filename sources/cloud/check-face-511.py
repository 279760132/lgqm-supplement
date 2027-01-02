"""511复验。参数为私库根目录或 -、公库根目录、可选暂存分书目录。--all 核509基线及私库，--wiki 核原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,json
from pathlib import Path
BASE='6bec5043cb6acbf3d3fc861ac8598121d46c3cde'
K='2791';NAME='计算机三维颅面复原';AUTHOR='h754321'
OR='d0792c9149e555cbb346868e5d5db5d8b63b2bad';WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
H='ab4ccd2b0b8ee9adbc186543e6e0beeba127152ed18e8929ec43bc0a36a8fc3b'
F='2acc6ed345a18a00505b1a914c877b28513d9c9a139f5228d0902a540c6f8602'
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
    assert [(u[0],u[1],u[3],u[4],u[5])for u in same]==[("2524","1",1600,59,30),(K,"1",0,144,2553)],same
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
    assert len(ref)==1657 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1660 and sorted(hits)==[("2524",1600,17,30),(K,0,0,2553)],(n,hits)
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'face-{kind}-511.csv')]==[list(map(str,r))for r in lines]
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def lines(b):
    for i,x in enumerate(b.decode().splitlines(),1):
        old=x[:-1] if i in (1,9) else x
        wi=47+2*i+2*(i>12)
        yield [K,i,i*2+9,wi,len(''.join(x.split())),sha(old),sha(x),'沿209补闭引' if i in (1,9) else '原字']
def receipts(v):
    terms=['h754321','颅面','颅骨','三维','计算机','枯木再逢春','双山寺','崔道长','苏菀','法医','慕敏','六脉渠','4828140730','4829774861']
    for key in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        p=v/'records/audio'/key;data=p.read_bytes();y=data.decode('utf-8-sig')
        assert not any(s in y for s in terms)
        rg=[]
        if K in y or '2524'in y:
            assert p.suffix=='.csv'
            for j,r in enumerate(read(p),2):
                for col,val in r.items():
                    if K in val or '2524'in val:
                        assert col in ['CID','SHA256','秒数']
                        rg.append(f'{j}行 {col}')
        yield [key,sha(data),0,y.count('仵作'),'、'.join(rg)]
def episodes(v,b):
    lg=v/'library/临高启明同人底稿总集'
    for j,r in enumerate(read(lg/'底稿索引.csv'),2):
        if AUTHOR not in r['作者']and not re.search('颅面|三维|颅骨|计算机|枯木再逢春|双山寺|崔道长|苏菀|法医|慕敏|仵作|六脉渠',r['篇名']):continue
        raw=(lg/r['文件']).read_bytes()
        assert sha(raw)==r['SHA256']
        a,l,m=longest(norm(b.decode()),norm(raw.decode('utf-8-sig')))
        code=''
        if j==1861:
            assert '博铺'in raw.decode() and '吴某'in raw.decode() and '双山寺'not in raw.decode()
            g,=[q for q in read(v/'records/audio/逐集视频.csv')if '髡人仵作苏氏'in q['标题']]
            assert (g['卷号'],g['分P'],g['CID'])==('2014','30','44041375316')
            code=g['B站']
        yield [K,r['卷号'],j,r['原序'],r['篇名'],r['SHA256'],a,l,m,code]
def related(p):
    cat=list(csv.DictReader(io.StringIO(blob(p,BASE,'sources/cloud/catalog.csv').decode('utf-8-sig'))))
    li={r['编号']:r for r in csv.DictReader(io.StringIO(blob(p,BASE,'production/list.csv').decode('utf-8-sig')))}
    assert len(li)==2234 and li[K]['已生成音频']=='未见'
    for r in cat:
        if AUTHOR not in r['署名']:continue
        k=r['编号']
        yield [K,k,r['作品'],r['署名'],r['分类'],li[k]['已生成音频'],r['存本SHA256'],r['来源']]
def ann_rows(d):
    for j,r in enumerate(read(d/'附录目录.csv'),1):
        raw=(d/f'附录/{j:03}.txt').read_bytes()
        assert sha(raw)==r['SHA256']
        yield [K,j,r['分件名'],length(raw),sha(raw),'1–9'if j==1 else'81',r['来源']+('#L36-L44'if j==1 else'#L128')]

HASHES={'face-appendix-511.csv': '44724620f41797ca089758b0b3e2549cc5530389a19e3117eb1cdb00b1256cb8', 'face-episodes-511.csv': '312a56007d55bb2c04dfbe8f296358317b6002f4dafaa4a49e0c6842b09bddd5', 'face-hits-511.csv': '4148d0178020d6942434765aec2036d63b35b475c3fdd596ca87aa88bfa8fe83', 'face-lines-511.csv': '70e91267fafe3711c74a161b67289122b66fb8898e627a309b8da0c34570d87a', 'face-receipts-511.csv': '0498d047a147d519ce866b3b8cfc6803a7bdecb29ee9e9fae70af3e128fc0864', 'face-related-511.csv': '0bc3eb73d0b77b6bad772e10ce6791b34dc43e6df2421694b896c449a58b3c76'}
def verify(v,p,stage=None,full=False,wiki=None,north=None,):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        f=stage/'分章';ch=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        f=parent/'chapters';ch=select(c/'chapters-511.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['可开始制作']=='是'and H.startswith(now['版本指纹'])and len(now['版本指纹'])>=12
    assert all(r['作品']==NAME and r['署名']==AUTHOR and r['存本SHA256']==H and r['分类']=='A'for r in data)
    z=norm(b.decode());x=['']+b.decode().splitlines()
    assert sha(b)==H and length(b)==2908 and len(z)==2553
    original,=select(c/'chapters-209.csv',K)
    assert ch==select(ROOT/'chapters-511.csv',K)==[dict(original,来源=original['来源']+'#L49-L119')]
    assert len(list(f.glob('*.txt')))==1 and (f/'001.txt').read_bytes()==b
    assert len(x)==36 and all(x[1:])and len(set(x))==36 and b.endswith(b'\n')
    assert not re.search('[*＊□■�]',b.decode())and b.decode().count('“')==21
    assert all(q.count('“')==q.count('”')and q.count('（')==q.count('）')for q in x)
    assert '慕敏'in x[1]and '面部重建'in x[6]and '苏菀'in x[3]and '苏菀'in x[29]
    assert '立体图像'in x[33]and '做好之后'in x[34]and x[35].endswith('像崔道长呢？”')
    for file,h in HASHES.items():assert sha((ROOT/file).read_bytes())==h,file
    assert proof('lines',lines(b))
    for key in ('editions','witnesses'):
        assert select(ROOT/(key+'-511.csv'),K)==select(c/(key+'-209.csv'),K)
    old=[a[:-1]if i in (1,9)else a for i,a in enumerate(x)]
    for i,r in zip([1,9],select(c/'edits-209.csv',K),strict=True):
        assert int(r['旧行'])==2*i+9 and len(old[i])+1==int(r['旧列'])
        assert sha(old[i])==r['改前段SHA256'] and sha(x[i])==r['改后段SHA256']
    def reconstruct(aa):
        data=('\n\n'.join(aa[0].decode().splitlines()+old[1:]+aa[1].decode().splitlines())+'\n').encode()
        assert length(data)==3143 and sha(data)==F
        assert [sha(r)for r in aa]==[r['SHA256']for r in read(ROOT/'face-appendix-511.csv')]
        return data
    book={K:z}
    if str(v)!='-':
        d=v/'cloud/209'/K
        assert b==(d/'02 整理正文.txt').read_bytes()==(d/'分章/001.txt').read_bytes()
        assert read(d/'目录.csv')==[original]
        assert proof('appendix',ann_rows(d))and proof('receipts',receipts(v)) and proof('episodes',episodes(v,b))
        raw=reconstruct([(d/f'附录/{j:03}.txt').read_bytes() for j in [1,2]])
        assert raw==(d/'00 存本.txt').read_bytes()
        lg=v/'library/临高启明同人底稿总集'
        idx=read(lg/'底稿索引.csv')
        assert raw==(lg/idx[3362]['文件']).read_bytes()
        book['L2791/3364']=norm(raw.decode())
        book['L2524/3091']=norm((lg/idx[3089]['文件']).read_text())
        book['2524']=norm((v/'cloud/098/2524/02 整理正文.txt').read_text())
    def search(repo,rev,path):
        q=subprocess.run(['git','-C',repo,'-c','core.quotepath=false','grep','-n','-E','4828140730|4829774861|三维颅面复原|枯木再逢春|三维颅骨|颅面复原',rev,'--',path],stdout=subprocess.PIPE)
        assert q.returncode in (0,1)
        return sorted((row.split(':',3)[1].split('/')[-1],int(row.split(':',3)[2])) for row in q.stdout.decode().splitlines())
    if wiki:
        for title,post,day in [(NAME,'4828140730','19'),('枯木再逢春','4829774861','20')]:
            page=blob(wiki,WR,'data/wikitext/'+title+'.txt').decode()
            w=['']+page.splitlines()
            assert AUTHOR in w[10]and post in w[11]and title in w[11]and '未完结'in w[26]and all('2016-10-'+day in w[i] for i in [19,20])
            if title==NAME:
                assert '已转正'in w[28]and '未完待续'in w[128]and '胡扯'in w[128]
                assert w[36]in w[11]and w[36]!=w[11]
                assert [v for v in w[49:120]if v.strip()]==old[1:]
                assert all(w[i*2+47+2*(i>12)]==old[i]for i in range(1,36))
                reconstruct([('\n'.join(w[36:45:2])+'\n').encode(),(w[128]+'\n').encode()])
            else:
                assert '玄幻'in w[23]and '苏法师'in w[44]and '是谁杀了你'in w[112]and '魔尊送回地府'in w[114]
            book['W'+title]=norm(page)
        for no,title in [(189,'广州风水学'),(190,NAME),(191,'招供')]:
            k=f'R0007/0{no}';page=blob(wiki,OR,'content/'+k[1:]+'.md').decode()
            assert ('title: '+title)in page and '像崔道长呢'not in page
            book[k]=norm(page.split('---',2)[-1])
        assert search(wiki,WR,'data/wikitext/')==sorted([(NAME+'.txt',i)for i in [11,83,85]]+[('枯木再逢春.txt',i)for i in [11,108]])
    if north:assert not search(north,NR,'content/beichao/')
    covered={};mx={}
    for r in read(ROOT/'face-hits-511.csv'):
        k=r['对照'];i,j,m=[int(r[l])for l in ('选本归一偏移','对照归一偏移','连续字数')]
        if k in book:assert z[i:i+m]==book[k][j:j+m],(k,i,j,m)
        covered.setdefault(k,set()).update(range(i,i+m));mx[k]=max(m,mx.get(k,0))
    overlap={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-511.csv',K)}
    assert overlap=={k:(len(t),mx[k])for k,t in covered.items()}=={
        'R0007/0189':(45,30),'R0007/0190':(1246,321),'R0007/0191':(873,420),
        '2524':(84,30),'L2524/3091':(84,30),'W枯木再逢春':(84,30),
        K:(2553,2553),'L2791/3364':(2553,2553),'W'+NAME:(2553,2553)}
    if full:
        assert str(v)!='-'and proof('related',related(p))
        full_project(v,b);corpus(v,p,b)
    print('2791 35段2908字与单件核合。','209原件、七表与分集核合。'if str(v)!='-'else'','原库核合。'if wiki else'','北朝检索复验。'if north else'','项目3523件及509云端1660组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path);a.add_argument('stage',type=Path,nargs='?')
    a.add_argument('--all',action='store_true');a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north)
