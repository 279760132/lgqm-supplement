"""479复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与476历史。--wiki 另核本地原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='759722f910c1526e676c515f711286f480a4716b'
K='2345';AUTHOR='高级西点';NAME='崇祯喋血复仇记'
H=F='ede1cbb27deb348ba3dacbf807b80fd0ff1fb08f9029d27892980a605dccd249'
W='030f65b704832660b509fc2e785ae14979d088eaf83ad825e2571c0a93ce3f5f'
WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
KEYS=[NAME,AUTHOR,'4808934890','喋血','复仇记','山东挺进队']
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
    assert same==[(K,'1',F,0,0,1777)],same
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
    assert n==1640 and hits==[(K,0,0,1777)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        rows=read(folder/name)if name.endswith('.csv')else[]
        matches=[(key,r)for r in rows for key,t in r.items() if K in str(t)]
        nearby=[(r['卷号'],r.get('原序')or r.get('分P'))for r in rows if re.search('崇祯|屺姆',r.get('标题',''))]
        if name=='逐集视频.csv':
            assert sorted((k,r['卷号'],r['分P'])for k,r in matches)==[('CID','1008','56'),('SHA256','1001','79'),('SHA256','1008','9'),('SHA256','1010','81')]
            note='三处摘要及1008第56分P的CID偶含编号'
        elif name=='底稿对照.csv':
            assert sorted((k,r['卷号'],r['原序'])for k,r in matches)==[('SHA256','1023','旧版'),('SHA256','2004','76')]
            note='1023旧版、2004原序76仅摘要含编号'
        elif name=='八部制作清单.csv':
            assert len(matches)==28 and all(k=='作者' and r['卷号']=='2515'and r[k]=='duyiqun12345' for k,r in matches)
            note='2515的28条作者栏末尾四位与本号相同'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='题名、作者、贴吧号与本篇特征词未见'
        assert nearby==([('1024','1'),('2003','39')]if name in ['逐集视频.csv','底稿对照.csv']else[])
        yield [name,sha(data),0,len(matches),len(nearby),note]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def compare(p,b):
    c=p/'sources/cloud'
    for key in ['2863','2408','2520','2802','2803','2091','2872','2064','2346','N0027','2300']:
        r,=select(c/'catalog.csv',key)
        data=(c/'text'/key/'manuscript.txt').read_bytes()
        assert sha(data)==r['存本SHA256']
        yield [K,key,r['作品'],r['署名'],sha(data),*longest(norm(b.decode()),norm(data.decode()))]
def episodes(v,p,b):
    store=v/'library/临高启明同人底稿总集'
    rows=read(store/'底稿索引.csv')
    source=read(v/'records/audio/底稿对照.csv');videos=read(v/'records/audio/逐集视频.csv')
    for i,key,num in [(1037,'1024','1'),(1279,'2003','39')]:
        item=rows[i-2];assert (item['卷号'],item['原序'])==(key,num)
        text=(store/item['文件']).read_bytes()
        r,=[x for x in source if x['卷号']==key and x['原序']==num]
        m,=[x for x in videos if x['卷号']==key and x['分P']==num]
        assert item['篇名']==r['标题']and r['标题']in m['标题']and sha(text)==item['SHA256']
        t=text
        if key=='2003':
            t=b''.join((p/'content/2003/0039.md').read_bytes().splitlines(keepends=True)[13:])
            z=text.decode()
            assert z[2147:2149]=='\n\n'and (z[:2148]+z[2149:]).encode()==t
        assert sha(t)==r['SHA256']
        yield [K,key,i,num,item['篇名'],item['作者'],m['BV'],m['CID'],sha(text),sha(t),*longest(norm(b.decode()),norm(t.decode()))]
def target(c):
    return select(c/'chapters-048.csv',K)[0]['来源']
def positions(c,b):
    url=target(c).split('#')[0]
    marks=['登州附近屺姆岛的冬夜，交代元老院与驻军','崇祯出现，守方惊醒','交战至双方进入营寨','战斗结束，清点后崇祯记下总结并合本']
    for n,(t,mark)in enumerate(zip(b.decode().splitlines()[::2],marks,strict=True)):
        i=1+2*n;j=i+34
        yield [K,i,j,len(''.join(t.split())),sha(t),t.count('“'),t.count('髠'),mark,url+f'#L{j}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'island-{kind}-479.csv')]==[list(map(str,r))for r in lines]
def cases(b):
    lines=b.decode().splitlines()
    for line,word,note in [(1,'飞跃','句意为越过上空，可按同音理解为飞越，存原字'),
                           (1,'特别挺进队','交代属元老院、派至山东，结尾以地域称呼'),
                           (7,'山东挺进队','与开头驻军照应，保留简称'),
                           (0,'突进','突进、突击两种表述并存，均通顺，依原字'),
                           (0,'突击','保留与突进不同的用字'),
                           (0,'打字机','装备语境，三处同指，不释改'),
                           (0,'髠','原版异体，按髡读，不替换字形')]:
        for i,t in enumerate(lines,1):
            if line and i!=line:continue
            loc=[str(m.start()+1)for m in re.finditer(word,t)]
            if loc:yield [K,i,i+34,word,'、'.join(loc),len(loc),note,sha(t)]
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
        folder=parent/'chapters';chapters=select(c/'chapters-479.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-479.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha(b)==H and length(b)==1940 and len(b)==5645 and b.endswith(b'\n')
    assert chapters==select(c/'chapters-048.csv',K)==select(ROOT/'chapters-479.csv',K)
    assert list(chapters[0].values())==[K,'1',NAME+'（现存段）','1','7','1940',H,dest]
    assert [f.name for f in folder.glob('*.txt')]==['001.txt'] and (folder/'001.txt').read_bytes()==b
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert len(z)==1777 and sha(z)=='480974d83335dc7c67d7e09990667aae310b37be0332f4773126f3ecf6322116'
    assert [len(t)for t in l[1:]]==[304,0,648,0,499,0,489]
    assert len(set(l[1::2]))==4 and s.count('“')==s.count('”')==1 and s.count('髠')==19
    assert not re.search('[＊*□�]|待续|引唱|图片|未完|第.章',s)
    for i,t in [(1,'冬夜'),(1,'屺姆岛'),(1,'元老院'),(3,'崇祯'),(5,'寨墙'),(7,'此战历时两个小时'),(7,'战斗完成总结，合上了笔记本。')]:assert t in l[i]
    mark='| 完结情况    = 未完结\n'
    refs=select(ROOT/'witnesses-479.csv',K)
    assert [r['SHA256']for r in refs]==[H,W,H,sha(mark)]
    assert refs[-2:]==select(c/'witnesses-048.csv',K)
    assert dest.endswith('#L35-L41') and unquote(urlsplit(dest).path).endswith(WR+'/data/wikitext/'+NAME+'.txt')
    for label,h in [('compare', '392821df687479bb356b2974770f9675f98ff334ecd73293c9ececd10c17cf43'), ('episodes', '7bf44cdde46ff4c6cb9f90d584314185252133b44f53d84ec0712f43e9630275'), ('hits', '74b72d52b3dea79409d2fd78b1f057640aa6ecbf22ae627fa76cbcb183f484bd'), ('lines', '5c78f182c67dde24605ebafa7a40e734ed2d237eb29075d37498f91b41caa12e'), ('readings', 'd3c6f3a86ba9aa02d2d2aab693812e24363866d6da1843916f9939d0279a22be'), ('receipts', '4f376214b931860c669f25c8eda0b62e1a65f269588b7b455fd9afa1b7e44dc6')]:
        assert sha((ROOT/f'island-{label}-479.csv').read_bytes())==h,label
    assert proof('lines',positions(c,b)) and proof('readings',cases(b)) and proof('compare',compare(p,b))
    assert (c/'text/2863/manuscript.txt').read_text().strip().endswith('大明朱姓皇族彻底灭亡。')
    u=b''.join((p/'content/2003/0039.md').read_bytes().splitlines(keepends=True)[13:])
    assert sha(u)=='6f92d19771b01bf598a7654093f9a1bd293e80dcd53a4bcda305cf3dea6c2b83'
    assert longest(z,norm(u.decode()))[-1]==3
    hits=read(ROOT/'island-hits-479.csv')
    books={K:z,'L2345/2905':z}
    if wiki:
        raw=blob(wiki,WR,'data/wikitext/'+NAME+'.txt')
        assert sha(raw)==W and length(raw)==2298
        w=['']+raw.decode().splitlines()
        assert w[10].endswith(AUTHOR)and '4808934890 铜人：'+NAME in w[11]
        assert w[19].endswith('2016-10-05') and w[20].endswith('2016-10-05')
        assert w[22].endswith('屺姆岛') and w[26]+'\n'==mark and w[28].endswith('待转正')
        assert w[35:42]==l[1:] and [t for t in w[42:]if t.strip()]==['</div>','</div>','[[分类:同人作品]]']
        books['W'+NAME]=norm(raw.decode())
    overlap={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-479.csv',K)}
    assert overlap=={k:(1777,1777)for k in [K,'L2345/2905','W'+NAME]}
    assert {r['对照']for r in hits}==set(overlap)and len(hits)==3
    for r in hits:
        k=r['对照'];i,j,n=[int(r[x])for x in ('选本归一偏移','对照归一偏移','连续字数')]
        assert i==0 and n==1777
        if k in books:assert z==books[k][j:j+n],(k,i,j,n)
    if str(v)!='-':
        d=v/'cloud/048'/K
        assert all((d/t).read_bytes()==b for t in ['00 存本.txt','02 整理正文.txt','分章/001.txt','对照/旧页正文.txt'])
        assert (d/'对照/未完标记.txt').read_bytes()==mark.encode() and read(d/'目录.csv')==chapters
        item=(v/'cloud/135/directory.tmp').read_text().splitlines()[8869:8879]
        assert sha('\n'.join(item)+'\n')=='17baa0ba91f0fd4ce511c8a418f2db7641333f6f38b106502a9bc0513632f671'
        assert [re.sub('<[^>]+>','',t).strip()for t in item]==['656',NAME,AUTHOR,'突袭、髠匪','屺姆岛','2016-10-05','2016-10-05','未完结','待转正','1.9']
        pool=v/'library';root=pool/'临高启明同人底稿总集'
        orig,=(root/'历史底稿/23xx').glob('2345 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2345 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==b for x in [orig,*col])
        idx=read(root/'底稿索引.csv');row=idx[2903]
        assert [row[t]for t in ('卷号','原序','作品','作者','SHA256')]==[K,'1',NAME,AUTHOR,H]
        assert sum(x['作者']==AUTHOR for x in idx)==21
        assert [r['卷号']for r in idx if re.search('喋血|复仇记|屺姆',r['篇名'])]==['1024',K]
        assert proof('receipts',project_receipts(v))and proof('episodes',episodes(v,p,b))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2213 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否'and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert all(records[x]['制作范围'].startswith('音频 1/1 集')for x in ['2863','2408','2520','2346','N0027'])
        assert records['2802']['已生成音频']=='待核'
        assert records['1024']['制作范围']=='归档版 10P' and records['2003']['制作范围']=='归档版 88P'
        full_project(v,b);corpus(v,p,b)
    print(K,'一件四段1940字，11部对照。','048、目录656、两个分P及项目七表核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','总集3523件及476基线1640组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
