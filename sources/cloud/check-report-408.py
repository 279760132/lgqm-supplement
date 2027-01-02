"""公库根执行 python3 sources/cloud/check-report-408.py 私库或- . [分选暂存目录] [--all] [--wiki 原书库]"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='208e6338e1ffed3a496cf0833dcb440dcddcd322'
K='S0829';CHILD='S0829-02';AUTHOR='ws001'
NAME='兵部呈为汉家天子使题何如宾自澄迈出围事本'
H='2fb97b0b8d0d4c586b0016fa00723cc285fa9c84ad59b55666e09f8c2dc034c6'
M='060b507ff91778fae03a7993c49fa2423bb1518e4ef65d83ac1fcd23dd369b31'
O='06c93f370943bfcf3fc01a16efb7015f494202b370428b476e2ad89ff49bec70'
W='5b1cc9e0b9e6cff7443273f31c71b11454f639dcc0aaf06ec3f11ff94c1f2e15'
PAGE='43f69e6d4fbddb5e8dd302c5fca84215c30f692fb072f38404303d152e26acf7'
KEYS=['ws001','何如宾自澄迈出围','兵部呈为汉家天子使','我兵出奇用计','兵科抄出救火营中军','457516','澄迈出围','兵部呈文','兵部呈为']
ROOT=Path(__file__).resolve().parent
POINTS=[
(353,640,1,0,'旧卷外题，只入目录，不与内题迭读'),
(356,643,3,0,'另署ws001，文中汉家天子使为拟署，不倒置'),
(359,647,0,0,'改写引语，旧附录未收入，原页另存'),
(365,653,5,1,'原奏本内题，保留书名号'),
(367,654,7,3,'具文日期完整，区别于出围及到琼两处日数空位'),
(371,656,9,5,'兵部呈抄与拟署，保留中军后的原空格'),
(373,657,11,7,'出围、追逐、抵琼、余部失散。第3至4、80至81列原为双问号，不填日期'),
(375,658,13,9,'转至请旨，缘系云云照录，结束语齐全')]
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def select(p,k):
    return [r for r in read(p) if r['编号']==k]

def length(b):
    return len(''.join(b.decode().split()))

def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not any(t in data.decode('utf-8-sig')for t in KEYS)
        yield [name,sha(data),0]

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())

def full_project(v,b):
    root=v/'library/临高启明同人底稿总集'
    rows=read(root/'底稿索引.csv')
    t=norm(b.decode())
    # 15字内必有一段按原库8字步长对齐的完整8字，命中后再查连续15字。
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    counts={}
    for r in rows:
        if not r['文件']:continue
        raw=(root/r['文件']).read_bytes()
        assert sha(raw)==r['SHA256']
        y=norm(raw.decode('utf-8-sig'))
        k=r['卷号']
        counts[k]=counts.get(k,0)+1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            assert not any(y[i:i+15]in long for i in range(len(y)-14)),(k,r['原序'])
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

def target(c):
    x,=[r for r in select(c/'annex-074.csv',K)if r['顺序']=='2']
    assert x['SHA256']==O and x['非空白字符']=='323'
    return x['来源'].split('#')[0]

def proof(kind,rows):
    return [list(r.values())for r in read(ROOT/f'report-{kind}-408.csv')]==[list(map(str,r))for r in rows]

def lines(v,p,b,wiki=None):
    from lxml import html as parser
    root=v/'cloud/074'/K
    frag=(root/'对照/另署兵部呈及题注.txt').read_bytes()
    a=(root/'附录/002.txt').read_bytes()
    cover=(v/'cloud/187/对照/灰机8465.html').read_bytes()
    assert (sha(frag),sha(a),sha(cover))==(W,O,PAGE)
    assert a.splitlines(True)[4:]==b.splitlines(True)
    assert (root/'02 整理正文.txt').read_bytes()==(p/'sources/cloud/text'/K/'manuscript.txt').read_bytes()
    url=target(p/'sources/cloud')
    if wiki:
        file=unquote(urlsplit(url).path).split('/blob/')[1]
        ref,where=file.split('/',1)
        assert re.fullmatch('[0-9a-f]{40}',ref)
        z=subprocess.check_output(['git','-C',wiki,'show',ref+':'+where]).decode().splitlines()
        assert ('\n'.join(z[352:383])+'\n').encode()==frag
        assert '汉家天子使'in z[15]and 'thread/457516'in z[16]and '完结'in z[26]
    old={n:t for n,t in enumerate(frag.decode().splitlines(),353)}
    page=parser.fromstring(cover.decode())
    parsed={e.sourceline+437:e.text_content().strip()for e in page.xpath('.//p|.//h2|.//center')if e.sourceline+437>=640 and norm(e.text_content())}
    assert list(parsed)==[x[1]for x in POINTS]
    for i,j,a1,b1,note in POINTS:
        t=re.sub('<[^>]+>','',old[i]).strip('=').replace(chr(39)*3,'').strip()
        assert t==parsed[j]
        if a1:assert t==a.decode().splitlines()[a1-1]
        if b1:assert t==b.decode().splitlines()[b1-1]
        yield [CHILD,i,j,a1 or '',b1 or '',sha(old[i]),sha(t),note,url+f'#L{i}']

def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for key in [K,'2434','2162','S0827','N0004-13']:
        r,=select(c/'text/index.csv',key)
        q=c/'text'/key
        data=(q/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [CHILD,key,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
        if key=='2434':
            y=(q/'chapters/004.txt').read_bytes()
            yield [CHILD,'2434第4件','上皇帝陛下琼州髦事折','yanhansong002',sha(y),*longest(s,norm(y.decode()))]
    if not v:return
    rows=[r for r in read(v/'records/audio/逐集视频.csv')if '何如宾'in r['标题']]
    assert len(rows)==4
    path=v/'library/临高启明同人底稿总集'
    parts=[r for r in read(path/'底稿索引.csv')if r['卷号']=='1010'and '何如宾'in r['篇名']]
    assert len(parts)==4
    for j,(item,r)in enumerate(zip(rows,parts),216):
        assert item['标题']==f"P{j}-第{j}章 "+r['篇名'] and int(item['分P'])==j-200
        assert int(r['原序'])==j and item['卷号']=='1010' and item['BV']=='BV13GyfzLEgP'
        data=(path/r['文件']).read_bytes()
        assert sha(data)==r['SHA256']
        yield [CHILD,'1010第'+str(j)+'章',r['篇名'],r['作者'],sha(data),*longest(s,norm(data.decode()))]

def corpus(v,p,b):
    import runpy
    c=p/'sources/cloud'
    lib=runpy.run_path(str(c/'check-corpus-389.py'))
    def table(name):
        buf=subprocess.check_output(['git','-C',p,'show',BASE+':sources/cloud/'+name+'.csv'])
        return list(csv.DictReader(io.StringIO(buf.decode('utf-8-sig'))))
    ref=[(r['编号'],r['存本SHA256'])for r in table('catalog')if r['存本SHA256']]
    chapters=[r for r in table('chapters')if r['编号']=='S0631']
    assert len(ref)==1610 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            assert not any(y[i:i+15]in big for i in range(len(y)-14)),key
    assert n==1613

def verify(v,p,stage=None,full=False,wiki=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    src=target(c);dest=src+'#L365-L375'
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';row,=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',CHILD);assert len(data)==1
    else:
        parent=c/'text'/CHILD
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';row,=select(c/'chapters-408.csv',CHILD)
        data=select(c/'catalog.csv',CHILD)+select(c/'ready.csv',CHILD);assert len(data)==2
        now,=select(p/'production/list.csv',CHILD)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',CHILD)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-408.csv',CHILD)
        assert x['整理SHA256']==H and x['归一SHA256']==sha(norm(b.decode()))
    assert [r.name for r in folder.glob('*.txt')]==['001.txt']
    assert (folder/'001.txt').read_bytes()==b and sha(b)==H and len(b)==895
    s=b.decode();ls=s.splitlines();z=norm(s)
    assert length(b)==295 and len(z)==253 and sha(z)=='b1b719033a185864b497cffc1b504efe17d577b6608f71f3e05faa3e9da919b3'
    assert len(ls)==9 and len(set(ls[::2]))==5 and not any(ls[1::2]) and b.endswith(b'\n')
    assert ls[0]=='《'+NAME+'》'and ls[2]=='崇祯三年七月初五日' and ls[8].endswith('谨题请旨。')
    assert s.count('？')==4 and [x.start()+1 for x in re.finditer('？？日',ls[6])]==[3,80]
    assert '中军 御马监'in ls[4]and not re.search('[＊*□�]|未完|待续|引唱|图片',s)
    assert list(row.values())==[CHILD,'1',NAME,'1','9','295',H,dest]
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha((c/'text'/K/'manuscript.txt').read_bytes())==M
    w,=[r for r in select(c/'witnesses-074.csv',K)if r['版本']=='另署兵部呈及题注']
    assert w['SHA256']==W and w['来源']==src+'#L353-L383'
    q,=[r for r in select(c/'pair-187.csv',K)if r['部分']=='附录'and r['顺序']=='2']
    assert q['现存分件SHA256']==O and q['修订']=='8465'
    x,=[r for r in read(c/'pair-sources-187.csv') if r['修订']=='8465']
    assert x['片段SHA256']==PAGE and x['原帖']=='http://lkong.cn/thread/457516'
    for label,h in (('lines','8606592039b6c24ad74955eec35dbcdb7487f07e74fc7859e88ce09ad9ad4298'),
                    ('compare','b60c9a255101406aa52d2e7b122e9e9bd89c4f5d297b7a5f3b7d1873c4ff3829'),
                    ('receipts','ce4b4040f1067d6741721ac16a11cb1fa276aa4aa4a6383364bc47bbc9936165')):
        assert sha((ROOT/f'report-{label}-408.csv').read_bytes())==h
    pair=read(ROOT/'report-compare-408.csv')
    assert len(pair)==10 and max(int(q['最长连续字数'])for q in pair)==5
    assert [list(q.values())for q in pair[:6]]==[list(map(str,r))for r in compare(p,None,b)]
    loc=read(ROOT/'report-lines-408.csv')
    assert len(loc)==8 and all(sha(ls[int(r['选本行'])-1])==r['去排版行SHA256']for r in loc if r['选本行'])
    if wiki:
        path=unquote(urlsplit(src).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert re.fullmatch('[0-9a-f]{40}',ref)
        source=norm(subprocess.check_output(['git','-C',wiki,'show',ref+':'+file]).decode())
        span=set()
        for i,j,n in [(0,2930,20),(0,3053,20),(29,3100,224)]:
            assert z[i:i+n]==source[j:j+n];span.update(range(i,i+n))
        assert len(span)==244
    if str(v)!='-':
        assert proof('lines',lines(v,p,b,wiki))
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=subprocess.check_output(['git','-C',p,'show',BASE+':production/list.csv'])
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert CHILD not in records and len(records)==2186
        one=records[K]
        assert one['已生成音频']=='是' and one['制作范围']=='音频 1/1 集' and one['版本指纹']==M[:12]
        assert '旧34至207'in one['底稿范围'] and 'ws001异稿另附'in one['底稿依据']
        assert not any(H.startswith(r['版本指纹'])for r in records.values() if len(r['版本指纹'])>=12)
        full_project(v,b);corpus(v,p,b)
    print(CHILD,'295字，单件，日期两处占位照录。','原件和灰机同核。'if str(v)!='-'else'公开校验。','历史总集3523件、1613组比对通过。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true');a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
