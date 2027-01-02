"""491复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与488历史。--north 另核北朝库，--thread 复核其原始归档。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
import gzip,json
BASE='ec486f3fde344f223b1b1fb5d8274d9bb5a59fce'
K='2297-07';A='2297';NAME='大宋药监局始末·毕生事件与管理办法（北朝分支拟题）';AUTHOR='郑明姜'
H=F='e7a4bbcbd794dbd1cd567341b9ae29d79a44ca16409a2d73d85a7bfdc02b2ad2'
M='1cebfa4392ddec2ae4332f5809e7891ff1fd04b6bbe2caef053be83ff44b3f7e'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
BASEURL='https://github.com/lzjluzijie/beichao/blob/'+NR+'/content/beichao/784066.md'
SOURCE=BASEURL+'#L678-L1096'
RANGES=[(59,12881955,676,678,706,1,29),(79,12999835,916,918,936,31,49),(91,13036226,1054,1058,1096,51,89)]
THASH=['d954b6af01be809288eaf9a62bd3b325cb4ac168aa6ee6cdb64d443bdecdef9a','9d2dc6a07a45d37836a4f4ed2b8130c5c09bc504d55b73de0db930528bb93ee7','efb5d9552e90c9597f9a1d1b4c59702ed549106fce4692caad48c68ef00734e1']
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
    assert not same,same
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
    assert len(ref)==1643 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1646 and not hits,hits


def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'rules-{kind}-491.csv')]==[list(map(str,r))for r in lines]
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
TRIAL=[(5,13,'刚好不容易','好不容易','也可在刚字后稍顿。表示刚把前一人送走，正文不删'),
       (15,97,'一只验动物','一只实验动物','次行17及29行三次同称实验动物，疑脱实，据内证备校'),
       (31,79,'一口一口','一口一口吃','承饭要、接事情要一件一件办。原句可短停，备校不补入正文'),
       (81,1,'每一分处方','每一份处方','量词，后接一式三联。仅作同音备校')]
def wikirow(i):
    return next(a+i-x for _,_,_,a,_,x,y in RANGES if x<=i<=y)
def posts(c,b):
    ll=['']+b.decode().splitlines()
    orig=select(c/'annex-037.csv',A)
    assert len(orig)==10
    for no,(n,p,j,a,z,x,y)in enumerate(RANGES):
        r=orig[no+7];u='\n'.join(ll[x:y+1])+'\n'
        assert str(no+8)==r['顺序'] and sha(u)==r['SHA256']
        url=BASEURL+f'#L{a}-L{z}'
        assert r['来源']==url and str(length(u.encode()))==r['非空白字符']
        yield [K,no+1,no+7,no+8,n,p,j,a,z,x-int(no>0),y,len(ll[x:y+1:2]),r['非空白字符'],sha(u),sha(('\n'if no else '')+u),THASH[no],url]
def receipts(v):
    folder=v/'records/audio'
    names=('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json')
    keys=[K,AUTHOR,'大宋药监局','管理办法','冷泉港','784066','时袅仁','执业医师','处方管理']+[str(r[1])for r in RANGES]
    for name in names:
        data=(folder/name).read_bytes()
        s=data.decode('utf-8-sig')
        assert not [q for q in keys if q in s]
        matches=[key for r in read(folder/name)for key,t in r.items() if A in t]if name.endswith('.csv')else[]
        assert sorted(matches)==sorted({'八部制作清单.csv':['朗读正文SHA256'],'逐集视频.csv':['SHA256','CID','秒数','SHA256']}.get(name,[]))
        assert s.count('毕生')=={'逐集视频.csv':6,'底稿对照.csv':4}.get(name,0)
        yield [name,sha(data),0,s.count('毕生'),len(matches),'、'.join(matches)or'无']
def episodes(v,b):
    store=v/'library/临高启明同人底稿总集'
    idx=read(store/'底稿索引.csv')
    videos=read(v/'records/audio/逐集视频.csv')
    assert len(videos)==2358
    assert sum(r['卷号']=='1008'for r in videos)==93
    assert sum(r['卷号']=='1008'and bool(r['文件'])for r in idx)==97
    assert [i for i,r in enumerate(idx,2)if '毕生'in r['篇名']]==[292,307,314,424]
    for pos,k,num in [(292,'1006',2),(314,'1006',2),(307,'1006',17),(345,'1008',11),(424,'1008',90),(425,'1008',91)]:
        row=idx[pos-2];assert row['卷号']==k
        data=(store/row['文件']).read_bytes()
        m,=[r for r in videos if r['卷号']==k and int(r['分P'])==num]
        assert sha(data)==row['SHA256'] and row['篇名'][-3:]==m['标题'][-3:]
        yield [K,k,pos,row['原序'],row['篇名'],num,m['BV'],m['CID'],sha(data),*longest(norm(b.decode()),norm(data.decode()))]
def branch(v,b):
    d=v/'cloud/037'/A
    book=(d/'02 整理正文.txt').read_bytes();assert sha(book)==M
    old=norm(book.decode());new=norm(b.decode())
    lib=v/'library/临高启明同人底稿总集'
    clip=(lib/read(lib/'底稿索引.csv')[343]['文件']).read_bytes()
    m=norm(clip.decode())
    assert longest(old,m)==(351,496,175)
    for q,no in enumerate(range(2,11),1):
        data=(d/f'附录/{no:03}.txt').read_bytes()
        y=norm(data.decode())
        yield [K,q,no,sha(data),len(y),*longest(y,old),*longest(y,new),*longest(y,m)]
def threadcheck(th,b):
    data=next(json.loads(x)for x in gzip.open(th)if b'784066'in x and json.loads(x)['tid']==784066)
    assert data['title']=='【同人】大宋药监局始末-19-03-03更新-91楼'
    pp=data['posts'];assert len(pp)==99 and pp[98]['pid']==13037135
    assert [i for i,p in enumerate(pp,1)if i>=59 and p['uid']==data['author']]==[59,61,64,68,74,79,82,84,89,90,91,94,97,99]
    parts=[]
    for h,(n,pid,*_)in zip(THASH,RANGES):
        r=pp[n-1];s=r['content']
        assert r['uid']==data['author']and pid==r['pid']and sha(s)==h
        assert not re.search('<img|<blockquote',s,re.I)
        s=re.sub(r'(?is)<i class="pstatus".*?</i>','',s)
        parts.extend(t.strip()for t in html.unescape(re.sub('<[^>]*>','',s)).splitlines()if t.strip())
    assert ('\n\n'.join(parts)+'\n').encode()==b
def verify(v,p,stage=None,full=False,north=None,thread=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';chapters=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';chapters=select(c/'chapters-491.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['可开始制作']=='是'and H.startswith(now['版本指纹'])and len(now['版本指纹'])>=12
    assert H==sha(b)and length(b)==4958
    for r in data:
        assert r['编号']==K and r['作品']==NAME and r['署名']==AUTHOR and r['存本SHA256']==H
        assert r['来源']==SOURCE and r.get('分类','A')=='A'
    assert chapters==select(ROOT/'chapters-491.csv',K)and len(chapters)==3
    assert proof('posts',posts(c,b))and proof('trial',trial(b))
    pp=list(posts(c,b));parts=[]
    for i,r in enumerate(chapters):
        x=pp[i];y=(folder/f'{i+1:03}.txt').read_bytes()
        assert [r[k]for k in ['顺序','起行','止行','非空白字符','SHA256','来源']]==list(map(str,[i+1,x[9],x[10],x[12],x[14],x[16]]))
        assert sha(y)==x[14]and length(y)==int(x[12])and y.endswith(b'\n')
        assert y==b''.join(b.splitlines(True)[x[9]-1:x[10]]) and x[9]==(1 if not i else pp[i-1][10]+1)
        assert ('第'+str(x[4])+'楼')in r['分件名']
        raw=y[1:]if i else y
        assert (not i or y.startswith(b'\n'))and sha(raw)==x[13]
        parts.append(raw)
    assert [sha(y) for y in parts]==[x[13]for x in pp]and b'\n'.join(parts)==b
    assert [x[11]for x in pp]==[15,10,20]
    ll=['']+b.decode().splitlines();z=norm(b.decode())
    assert len(z)==4448 and len(ll)==90 and not any(ll[2::2])
    assert not re.search('[*＊□■�]',b.decode())
    assert all(x.count('“')==x.count('”')and x.count('《')==x.count('》')for x in ll)
    assert b.decode().count('“')==29 and b.decode().count('《')==4
    assert '毕生'in ll[1]and ll[23]=='？？？！！！'and '规范制定出来'in ll[33]and '毕生事件'in ll[53]
    assert '执业中药师资格证'in ll[55]and '执业中医师资格证'in ll[57]
    assert '写完了'in ll[87]and '墨迹未干的管理办法'in ll[89]
    assert sum(ll[j].count('实验动物')for j in [17,29])==3
    ref=select(c/'editions-037.csv',A)[0]
    assert ref['整理SHA256']==M and ref['分件数']=='4'
    rr=select(ROOT/'editions-491.csv',K)[0]
    assert rr['整理SHA256']==H and rr['归一SHA256']==sha(z)
    assert longest(z,norm((c/'text/S0373/manuscript.txt').read_text()))[2]==7
    g=read(ROOT/'rules-branch-491.csv')
    assert len(g)==9 and [r['原件SHA256']for r in g]==[q['SHA256']for q in select(c/'annex-037.csv',A)[1:]]
    assert [int(r['与旧页最长连续'])for r in g]==[523,509,559,496,1028,124,6,8,6]
    assert g[0]['与1008第11集最长连续']=='175'
    hits=[(int(q['选本归一偏移']),int(q['对照归一偏移']),int(q['连续字数']))for q in read(ROOT/'rules-hits-491.csv')]
    assert len(hits)==8 and [m for _,_,m in hits if m>50]==[1152,759,2537]
    assert set().union(*(set(range(i,i+m))for i,j,m in hits))==set(range(4448))
    ov,=select(ROOT/'overlap-491.csv',K)
    assert [ov[x]for x in ('对照','归一命中并集','最长连续')]==['N784066','4448','2537']
    if thread:threadcheck(thread,b)
    if north:
        n=blob(north,NR,'content/beichao/784066.md')
        assert sha(n)=='2a85f68eecba77b6e7f0701e6a1a12f60df73eb727371c11dc326c937ae17f3f'
        y=norm(n.decode());lines=['']+n.decode().splitlines()
        for i,j,m in hits:assert z[i:i+m]==y[j:j+m]
        assert '91楼'in lines[4]and '不知何时能填平'in lines[16]and '看到哪写到哪'in lines[1050]
        assert '21:43 编辑'in lines[1056]and '药监局还没影'in lines[1138]and '改一改'in lines[1162]
        for r,(_,_,j,a,e,*_)in zip(parts,RANGES):
            assert lines[j].startswith(AUTHOR+' 于 ')
            assert ('\n'.join(x.strip()for x in lines[a:e+1])+'\n').encode()==r
            if str(v)!='-':assert (v/'cloud/037/2297/对照'/f'北朝784066-{j}.txt').read_text()=='\n'.join(lines[j:e+1])+'\n'
    if str(v)!='-':
        d=v/'cloud/037/2297'
        assert parts==[(d/f'附录/{j:03}.txt').read_bytes()for j in [8,9,10]]
        assert proof('receipts',receipts(v))and proof('episodes',episodes(v,b))and proof('branch',branch(v,b))
    if full:
        assert str(v)!='-'
        hist=list(csv.DictReader(io.StringIO(blob(p,BASE,'production/list.csv').decode('utf-8-sig'))))
        assert len(hist)==2219 and all(x['编号']!=K and not(len(x['版本指纹'])>=12 and H.startswith(x['版本指纹']))for x in hist)
        p0={r['编号']:r for r in hist}
        assert p0[A]['可开始制作']=='否'and p0['1008']['已生成音频']=='是'
        full_project(v,b);corpus(v,p,b)
    print(K,'三件45段4958字、原附件与旧页关系及四处可逆备校核合。','私存与七表核合。'if str(v)!='-'else'','北朝原页核合。'if north else'','原始发文核合。'if thread else'','总集3523件与488基线1646组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path);a.add_argument('stage',type=Path,nargs='?')
    a.add_argument('--all',action='store_true');a.add_argument('--north',type=Path);a.add_argument('--thread',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.north,arg.thread)
