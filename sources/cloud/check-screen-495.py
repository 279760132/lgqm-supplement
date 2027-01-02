"""495复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与492历史。--north 另核北朝库，--thread 复核其原始归档。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
import gzip,json
BASE='07fb022e7fbab768fb4eaa81d7ff94eac994cdf9'
A='S0777';K='S0777-01';NAME='临高启明（电视剧版）·第一至三集';AUTHOR='ian_958 / 小小脱线君'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
OR='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
H='bacf915852e0597029f20d154406ed5e738ce5d11fc0110105fef5a5865c7f63'
F='396fe95f17681bb92e0086bd1fa5e3e8dd49c93abf24244f7e701651b355e82f'
NURL='https://github.com/lzjluzijie/beichao/blob/'+NR+'/content/beichao/737303.md'
NOS=[3,4,5,6,*range(46,55),65,66,67,68,70,*range(72,79),*range(92,104),109,110,*range(125,135),138,140,141,142,*range(144,149)]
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
    assert [(q[0],q[1],q[3],q[5])for q in same]==[('1006','01',917,17),('1006','0001',917,17),('2875','1',917,17)],same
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
    assert len(ref)==1646 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1649 and sorted(hits)==sorted([('S0515',917,162,17),('S0726',917,170208,17),(A,0,0,32369),('2875',917,2475,17),('S0515-01',917,162,17)]),hits


def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'screen-{kind}-495.csv')]==[list(map(str,r))for r in lines]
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
def clean(s):
    return html.unescape(re.sub(r"<[^>]*>|''+|^=+|=+$",'',s.strip())).strip()
def lines(w):
    return [(j,clean(y))for j,y in enumerate(w)if 38<=j<2596 and clean(y)]
def splitbook(b):
    x=['']+b.decode().splitlines()
    ss=[]
    for i,y in enumerate(x):
        m=re.match(r'^([1-3])-(\d+)',y)
        if m:ss.append((i,int(m[1]),int(m[2])))
    assert len(ss)==126
    assert [[k for _,e,k in ss if e==j]for j in (1,2,3)]==[list(range(1,41)),[*range(1,33),*range(32,41)],list(range(1,46))]
    return x,ss
def archive(path):
    return next(json.loads(ll)for ll in gzip.open(path)if b'737303'in ll and json.loads(ll)['tid']==737303)
def clean_html(s):
    h=re.sub(r'(?is)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',s)
    return [u.strip()for u in html.unescape(re.sub('<[^>]*>','',h)).splitlines()if u.strip()]
def trace(b,w,n,g):
    x,ss=splitbook(b)
    if w:
        ww=lines(w)
        assert [v for j,v in ww]==x[1::2]
    if n:
        pa=[i for i,y in enumerate(n)if y.endswith(' 发表了：')]
        assert len(pa)==717
    if g:
        assert len(g['posts'])==717
        for a,z in [(32,46),(68,69),(139,140)]:
            u,v=[clean_html(g['posts'][q-1]['content'])for q in [a,z]]
            assert u==v[:len(u)]
    postrows=[];details=[];scans=[]
    for no in sorted([*NOS,32,69,139]):
        e=1 if no<=6 else 2 if no<=54 else 3
        if n:
            h=pa[no-1];assert n[h].startswith('ian_958 于 ')
            md=[(j,n[j])for j in range(h+2,pa[no]-2)if n[j].strip()and '本帖最后由'not in n[j]]
        if g:
            p=g['posts'][no-1];assert p['uid']==g['author']
            ys=clean_html(p['content'])
            if n:
                assert [norm(s)for s in ys]==[norm(t)for _,t in md],no
                note={32:'预发，完整重发见46楼',69:'与68楼完全同文',139:'短版，140楼后增三段'}.get(no,'本集发文')
                postrows.append([K,e,no,p['pid'],h,md[0][0],md[-1][0],len(ys),sha(p['content']),note,NURL+f'#L{h}-L{md[-1][0]}'])
        else:
            ys=[s for _,s in md]
        if no not in NOS:continue
        for j,l in enumerate(ys):
            m=re.match(r'^(?:1-)?([0-9]{1,2})(?:\D|$)',l)
            if m:scans.append((e,int(m[1]),no,p['pid']if g else None,j,ys,md if n else None))
    assert len(scans)==126
    for i,(a,e,k)in enumerate(ss):
        ee,kk,no,pid,j,ys,md=scans[i]
        assert e==ee and k==kk
        z=ss[i+1][0]-2 if i+1<len(ss)and ss[i+1][1]==e else [0,839,1775,2539][e]
        zz=scans[i+1][4]if i+1<len(scans)and scans[i+1][2]==no else len(ys)-int(no in [6,54,148])
        u=norm(''.join(x[a:z+1]));v=norm((''if e==1 else str(e))+''.join(ys[j:zz]))
        extra='钱水廷嘴角稍微抽动了一下'if (e,k)==(2,20)else''
        assert v==u+extra,(e,k)
        if g and w and n:
            note='北朝末多一动作，分版保留'if extra else '同号异场，均保留'if(e,k)==(2,32)else '同帖仅保留一份'if(e,k)==(3,4)else '采用长版'if(e,k)==(3,38)else '第二集开头用重发长本'if(e,k)==(2,1)else '归一同文'
            details.append([K,i+1,f'{e}-{k}',a,z,ww[a//2][0],ww[z//2][0],pid,md[j][0],md[zz-1][0],len(u),len(v),sha(u),sha(v),note])
    return postrows,details
def receipts(v):
    folder=v/'records/audio'
    keys=[A,'小小脱线君','ian_958','电视剧版','改编剧本','电视剧本','5551323725','737303','李丝雅']
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        y=data.decode('utf-8-sig')
        assert not [s for s in keys if s in y]
        yield [name,sha(data),0,y.count('消失的老毕')]
def verify(v,p,stage=None,full=False,north=None,thread=None,wiki=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        f=stage/'分章';ann=(stage/'附录/001.txt').read_bytes()
        chapters=read(stage/'目录.csv');ax=read(stage/'附录目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        f=parent/'chapters';ann=(parent/'annex/001.txt').read_bytes()
        chapters=select(c/'chapters-495.csv',K);ax=select(c/'annex-495.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['可开始制作']=='是'and H.startswith(now['版本指纹'])and len(now['版本指纹'])>=12
    assert sha(b)==H and length(b)==36969 and sha(ann)==F and length(ann)==249
    assert all(r['作品']==NAME and r['署名']==AUTHOR and r['存本SHA256']==H and r['分类']=='A'for r in data)
    assert chapters==select(ROOT/'chapters-495.csv',K)and ax==select(ROOT/'annex-495.csv',K)
    assert chapters==[dict(r,编号=K)for r in select(c/'chapters-020.csv',A)[:3]]
    assert ax==[dict(r,编号=K)for r in select(c/'annex-020.csv',A)]
    x,ss=splitbook(b);z=norm(b.decode())
    assert len(z)==32369 and len(x)==2543 and not any(x[2::2])
    assert all(len(q)>0 for q in x[1::2])and not re.search('[*＊□■�]',b.decode())
    assert all(q.count('“')==q.count('”')for q in x)
    pieces=[]
    for i,(r,h,e)in enumerate(zip(chapters,[1,843,1779],[842,1778,2542]),1):
        y=(f/f'{i:03}.txt').read_bytes()
        assert y==b''.join(b.splitlines(True)[h-1:e]) and y.endswith(b'\n\n')
        assert [int(r[t])for t in ['起行','止行','非空白字符']]==[h,e,length(y)] and sha(y)==r['SHA256']
        assert x[h]==r['分件名']and x[e-1]=='（'+x[h]+'完）'
        pieces.append(y)
    assert b''.join(pieces)==b
    assert x[1541]=='2-32 木屋 夜内'and x[1569]=='2-32 郭逸办公室 日内'and '营救行动落下了帷幕'in x[2461]
    assert z[917:934]=='我发现了一个通向明朝的虫洞千真万确'and z[917:934]in norm(x[59])
    for key,digest in [('posts','42d454b9617f61272bafd42891f1811a3ab6d486ead1d7b6fd4ebb461572ce17'),('hits','cba8effaa0bf5227d0b0dd59a941bd5dd7854d5ae39ff48d2ab2ae12aea60a5b'),('receipts','8f622661f7ef4b86fcfc61b1e0b3ba43dccd8b3a21097e5fa57c6b2ff4426ecb'),('scenes','da8d70ea28ff4b18b3083984d223a308783b5b1bd131acd8517c6dd7d6ef0823')]:
        assert sha((ROOT/f'screen-{key}-495.csv').read_bytes())==digest
    rows=select(ROOT/'screen-scenes-495.csv',K);assert len(rows)==126
    for j,(row,(i,e,k))in enumerate(zip(rows,ss)):
        stop=ss[j+1][0]-2 if j+1<len(ss) and ss[j+1][1]==e else [0,839,1775,2539][e]
        assert row['原场次']==f'{e}-{k}' and row['选本起行']==str(i)and row['选本止行']==str(stop)
        u=norm(''.join(x[i:stop+1]))
        assert row['选本归一SHA256']==sha(u)
        assert row['北朝按场次归一SHA256']==sha(u+('钱水廷嘴角稍微抽动了一下'if (e,k)==(2,20)else''))
    w=n=g=None;books={};records=select(ROOT/'witnesses-495.csv',K)
    if str(v)!='-':
        d=v/'cloud/020'/A
        w=['']+(d/'对照/原页1.txt').read_text().splitlines()
        assert b==b''.join((d/'02 整理正文.txt').read_bytes().splitlines(True)[:2542])
        assert all(y==(d/f'分章/{i:03}.txt').read_bytes()for i,y in enumerate(pieces,1))
        assert ann==(d/'附录/001.txt').read_bytes() and proof('receipts',receipts(v))
        rec,=[r for r in read(v/'records/audio/逐集视频.csv')if r['卷号']=='1006'and r['分P']=='1']
        assert rec['CID']=='43686430709'and rec['BV']=='BV11Bsr6REX4' and '消失的老毕'in rec['标题']
        store=v/'library/临高启明同人底稿总集'
        idx=read(store/'底稿索引.csv')
        for i in (291,313,3450):
            r=idx[i-2];books['L'+r['卷号']+'/'+str(i)]=norm((store/r['文件']).read_text(encoding='utf-8-sig'))
    if wiki:
        raw=blob(wiki,WR,'data/wikitext/临高启明（电视剧版）.txt')
        ww=['']+raw.decode().splitlines()
        if w:assert w[:2596]==ww[:2596]
        w=ww
    if w:
        assert [q for j,q in lines(w)]==x[1::2]and w[36]+'\n'==ann.decode()
        assert 'ian_958'in w[7]and '小小脱线君'in w[9]and '小小脱线君'in w[15]
        assert '5551323725'in w[10]and '1370-1-1'in w[16]and '737303'in w[8]
    if north:
        n=['']+blob(north,NR,'content/beichao/737303.md').decode().splitlines()
        assert n[1812]=='钱水廷嘴角稍微抽动了一下。'
        assert '注明来源和作者'in n[4530] and n[4518].startswith('ian_958 于')
        for i,(j,k)in enumerate([(28,882),(1346,2314),(2414,3778)],2):
            assert sha('\n'.join(n[j:k+1])+'\n')==records[i]['SHA256']
    if thread:
        g=archive(thread)
        assert g['posts'][194]['pid']==11321190 and 'pid=11321073' in g['posts'][194]['content']
    if n or g:
        pp,rr=trace(b,w,n,g)
        if n and g:assert proof('posts',pp)
        if n and g and w:assert proof('scenes',rr)
    coverage={};longs={}
    for q in read(ROOT/'screen-hits-495.csv'):
        i,j,m=map(int,[q['选本归一偏移'],q['对照归一偏移'],q['连续字数']]);k=q['对照']
        if k not in books and wiki and k.startswith('R'):
            books[k]=norm(blob(wiki,OR,'content/'+k[1:]+'.md').decode().split('---',2)[-1])
        if k not in books and wiki and k.startswith('W'):
            books[k]=norm(blob(wiki,WR,'data/wikitext/'+k[1:]+'.txt').decode())
        if k not in books and north and k.startswith('N'):
            books[k]=norm(blob(north,NR,'content/beichao/'+k[1:]+'.md').decode())
        if k in books:assert z[i:i+m]==books[k][j:j+m],(k,i,j,m)
        coverage.setdefault(k,set()).update(range(i,i+m));longs[k]=max(m,longs.get(k,0))
    overlap={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-495.csv',K)}
    assert overlap=={k:(len(t),longs[k])for k,t in coverage.items()}and len(overlap)==50
    assert overlap['N737303']==(32284,3493)and overlap[A]==(32369,32369)
    if full:
        assert str(v)!='-'
        hist=list(csv.DictReader(io.StringIO(blob(p,BASE,'production/list.csv').decode('utf-8-sig'))))
        assert len(hist)==2222 and all(r['编号']!=K for r in hist)
        full_project(v,b);corpus(v,p,b)
    print(K,'三集、126场、36969字及声明核合。','私档、七表核合。'if str(v)!='-'else'','北朝存页核合。'if n else'','发文号及原档核合。'if g else'','总集3523件及492基线1649组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path);a.add_argument('stage',type=Path,nargs='?')
    a.add_argument('--all',action='store_true');a.add_argument('--north',type=Path);a.add_argument('--thread',type=Path);a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.north,arg.thread,arg.wiki)
