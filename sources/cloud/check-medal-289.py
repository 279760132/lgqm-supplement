from pathlib import Path
import html,json,gzip,csv,hashlib,subprocess,re,unicodedata
K=CHILD='S0925';AUTHOR='Clock-Sonata';NAME='钱朵朵受勋（回帖拟题）'
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
NR='025dcda0345938ae3a217c6b9c89fb6e495568cdc3f68f7e633598b054c3a3f6'
ORIG='03dc5344fb181ed82cc8004eae9a63af6c21104fcd5deb4a35c4085f090eabba'
def url(t,a,b):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{t}.md#L{a}-L{b}'
LOCATION=url(598565,284,286)
def loadnorth(n,t=598565):
    raw=subprocess.check_output(['git','-C',n,'show',REV+f':content/beichao/{t}.md'])
    if t==598565:assert sha(raw)==NR
    return ['']+raw.decode().splitlines()
def from_html(b):
    assert sha(b)==ORIG
    h=b.decode();assert 'pid=7129581' in h and 'titter.gif'in h
    s=html.unescape(re.sub('<[^>]*>','',re.sub(r'(?si)<blockquote\b.*?</blockquote>','',h)))
    lines=[x.strip()for x in s.splitlines()if x.strip()]
    assert len(lines)==3
    return ('\n\n'.join(lines)+'\n').encode()
def edits(s):
    rows=[]
    for j,a,b in [(60,'“','‘'),(70,'”','’'),(96,'“','‘'),(101,'”','’')]:
        assert s[j-1]==a
        y=s[:j-1]+b+s[j:]
        rows.append([CHILD,7132587,286,3,j,a,b,'同一外层引文内的奖项名称改用单引号',sha(s.encode()),sha(y.encode()),LOCATION])
        s=y
    return s,rows
def split(raw):
    lines=raw.decode().splitlines()
    assert len(lines)==5 and not lines[1]and not lines[3]
    text,rows=edits(lines[4])
    return [(lines[2]+'\n\n'+text+'\n').encode()],(lines[0]+'\n').encode(),rows
def directory(pieces):
    b,=pieces
    yield [CHILD,1,NAME,1,3,count(b),sha(b),LOCATION]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def fields(rows):return [list(r.values())for r in rows]
def same(rows,reference):assert [list(map(str,z))for z in rows]==fields(reference)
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
def project(body,private):
    import collections,bisect
    lib=private/'library/临高启明同人底稿总集'
    archive=read(lib/'底稿索引.csv')
    s=norm(body.decode());bounds=[];total=0
    for u in body.decode().splitlines():
        total+=len(norm(u));bounds.append(total)
    assert total==len(s)
    hits={s[i:i+8]for i in range(len(s)-7)}
    stats=collections.defaultdict(lambda:[0,0,0,0])
    result=[]
    for r in archive:
        k=r['卷号'];stats[k][0]+=1
        if not r['文件']:continue
        b=(lib/r['文件']).read_bytes()
        assert sha(b)==r['SHA256']
        stats[k][1]+=1
        y=norm(b.decode('utf-8-sig'))
        if not any(y[i:i+8]in hits for i in range(0,len(y)-7,8)):continue
        a,z,m=longest(s,y)
        if m<15:continue
        result.append([CHILD,k,r['原序'],r['篇名'],a,z,m,bisect.bisect_right(bounds,a)+1,bisect.bisect_right(bounds,a+m-1)+1,sha(s[a:a+m].encode()),sha(b)])
        stats[k][2]+=1;stats[k][3]=max(stats[k][3],m)
    return result,stats
H='578f57be3e815774041ba2eb4a0b3fc2de5fde176998fe65cdaf4f86a58d63d1'
OLD='69cfafb782b524621204ff3fb19dc0316823b26b43a69e3aaa781fe7066307fd'
ANN='ef39d4f1dd5f2c08b4171d8e1c4cffe72edaddcd88f67c65d36471a59bb7821b'
M='3a472f0a8633d32c5541189b25fb1cb95341c0de40c5878cf62968ae7e7af274'
AUDIO='623d38a348b2220b26bafbbd49f6336257a323f8ebdc2bdb97e735ae90475000'
PUBLIC='2060 2079 2090 2205 2213-21 2323 2335 2387 2440 2579 2610 2918 2924 N0004-55 N0013 S0175 S0175-01 S0254 S0289-01 S0605 S0670 S0779 S0783 2249'.split()
def refs(s,p,v):
    c=p/'sources/cloud';cat={r['编号']:r for r in read(c/'catalog.csv')}
    def compare(k,name,author,b):
        y=norm(b.decode('utf-8-sig'));a,j,m=longest(s,y)
        return [K,k,name,author,sha(b),len(y),a,j,m,sha(s[a:a+m].encode())]
    for k in PUBLIC:
        b=(c/'text'/k/'manuscript.txt').read_bytes();r=cat[k]
        assert sha(b)==r['存本SHA256']and any(x in b.decode()for x in ['钱朵朵','授勋'])
        yield compare(k,r['作品'],r['署名'],comparison_version(c,k,b))
    if not v:return
    k='2171';r=cat[k];b=(v/'cloud/177/2171/02 整理正文.txt').read_bytes()
    yield compare(k,r['作品'],r['署名'],b)
    lib=v/'library/临高启明同人底稿总集'
    r,=[r for r in read(lib/'底稿索引.csv') if r['卷号']=='2003'and r['原序']=='65'and r['SHA256']==AUDIO]
    source=(lib/r['文件']).read_bytes()
    assert sha(source)==AUDIO
    yield compare('2003',r['篇名'],r['作者'],source)
POSTS=[
(598565,7128948,150,154,'授勋提议'),
(598565,7128990,172,182,'奖章名称及类别建议'),
(598565,7129135,200,208,'佩戴位置'),
(598607,7129277,46,56,'另帖提议，同PID再现于434–444'),
(598565,7129887,240,248,'对南宫浩的前次应答'),
(598565,7132587,272,286,'原发文，取284与286，282另存'),
(598565,7133228,348,356,'答选曲建议'),
(598565,7134784,376,388,'讨论乐队设定'),
(598565,7135532,408,418,'接续乐团话题'),
(599447,7152288,94,104,'另帖授勋构想，非续写')]
def byposts(north,meta):
    ns={t:loadnorth(north,t)for t in set(r[0] for r in POSTS)}
    for t,p,a,b,note in POSTS:
        n=ns[t]
        assert n[a].startswith(AUTHOR+' 于 ')
        if t==598607:assert n[46:57]==n[434:445]
        yield [K,t,p,AUTHOR,n[a].split(' 于 ')[1].split(' 发表')[0],a,b,note,meta[p],sha(('\n'.join(n[a:b+1])+'\n').encode()),url(t,a,b)]
def postscheck(path,meta):
    ids={t for t,*_ in POSTS};pidset={p for _,p,*_ in POSTS}
    seen=set();uids=set()
    with gzip.open(path,'rb')as f:
        for line in f:
            if not any(str(t).encode()in line for t in ids):continue
            w=json.loads(line)
            if int(w['tid'])not in ids:continue
            for r in w['posts']:
                pid=int(r['pid'])
                if pid in pidset:
                    assert sha(r['content'].encode())==meta[pid]
                    uids.add(r['uid']);seen.add((int(w['tid']),pid))
    assert seen=={(t,p)for t,p,*_ in POSTS}and len(uids)==1
def rebuild(v):
    d=v if (v/'00 存本.txt').exists()else v/'cloud/289/S0925'
    x=from_html((d/'7132587.html').read_bytes())
    assert x==(d/'00 存本.txt').read_bytes() and sha(x)==OLD
    pieces,ann,rs=split(x)
    assert sha(ann)==ANN and ann==(d/'附录/001.txt').read_bytes()
    same([[K,1,'篇前答南宫浩',count(ann),ANN,url(598565,282,282)]],read(d/'附录目录.csv'))
    return pieces
ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,north=None,raw=None,threads=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    ed=read(ROOT/'medal-edits-289.csv','3799df2bed5365912e3a71bd2ec391634314814bcf9d07dc7420679a4a922c6b')
    posts=read(ROOT/'medal-posts-289.csv','18fdfc25e3df3b0b5c5072177fa109439282aa7caad84b037d32f318af659496')
    comp=read(ROOT/'medal-project-289.csv','b37ec46ed94a4fa5fd12680527b7f794b0b683c8e847664dd96c5c2353504002')
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert production['2003']['已生成音频']=='是'
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-289.csv')
        for table in ['ready.csv','catalog.csv']:
            item=one(c/table)
            assert item['存本SHA256']==H and item['署名']==AUTHOR and item['分类']=='A'
            assert item['来源']==LOCATION
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==LOCATION
        assert production[CHILD]['版本指纹']==H[:12]
        assert one(c/'annex-289.csv')['SHA256']==ANN
        e=one(c/'editions-289.csv')
        assert e['基线SHA256']==OLD and e['整理SHA256']==H
    else:
        root=Path(d);dest=root/'分章';b=(root/'02 整理正文.txt').read_bytes()
        chapter_rows=read(root/'目录.csv')
        item=one(root/'来源与校记.csv')
        assert item['存本SHA256']==H and item['来源']==LOCATION
    assert len(list(dest.glob('*.txt')))==1
    assert (dest/'001.txt').read_bytes()==b and sha(b)==H and count(b)==312
    same(directory([b]),chapter_rows)
    s=norm(b.decode());assert len(s)==284 and sha(s.encode())==M
    txt=b.decode();first,blank,last=txt.splitlines()
    assert first.startswith('“')and not blank and last.endswith('”')and '马千嘱'in last
    for a,z in ('“”','（）','()','‘’','《》'):assert txt.count(a)==txt.count(z)
    assert not re.search('[□*�]|[Xx×]{2,}|待续|未完|唱|歌',txt)
    old=list(last)
    for r in reversed(ed):
        j=int(r['列'])-1
        assert old[j]==r['新符']
        old[j]=r['旧符']
    before=''.join(old)
    edited,rs=edits(before);assert edited==last
    same(rs,ed)
    story=(first+'\n\n'+before+'\n').encode()
    assert sha(story)=='8ca950b81cd12a8a2579e5ba0914950109d1ebaeeea7637ce98a5fadc92f7238'
    meta={int(r['发文PID']):r['发文内容HTML_SHA256']for r in posts}
    assert meta[7132587]==ORIG
    if str(v)=='-':v=None
    same(refs(s,p,v),comp if v else comp[:len(PUBLIC)])
    if north:
        same(byposts(north,meta),posts)
        n=loadnorth(north)
        assert sha(('\n'.join(n[282:287])+'\n').encode())==OLD
        assert ('\n'.join(n[284:287])+'\n').encode()==story
        assert all('angel8th'in n[i]for i in [292,306])and AUTHOR in n[324]
        assert norm(n[328])==s[:38]
    if threads:postscheck(threads,meta)
    if v or raw:assert rebuild(raw or v)==[b]
    if v:
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            data=(rec/name).read_text()
            assert not any(w in data for w in 'Clock-Sonata 元老院二等荣誉勋章 反暴恐 授勋 受勋 7132587'.split()),name
        for file,key in [('逐集视频.csv','分P'),('底稿对照.csv','原序')]:
            r,=[row for row in read(rec/file)if row['卷号']=='2003'and row[key]=='65']
            assert '钱朵朵'in r['标题']
            if key=='原序':assert r['SHA256']==AUDIO
        if all_files:
            hits,stats=project(b,v)
            assert not hits
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    print('S0925 312字，1件，逐步逆校两对内引号通过。','私存原发'if v or raw else'公开选本','北朝10帖'if north else'','固定发文'if threads else'','总集3523件'if all_files else'')

def comparison_version(c,k,b):
    # 289 批的对照稿先于 316 与 338。逐行恢复当时的字节，再比原证据表。
    if k=='2079':
        lines=b.decode().splitlines(keepends=True)
        for row in read(c/'signs-316.csv'):
            if row['编号']!=k:continue
            i=int(row['选本行'])-1
            assert sha(lines[i].encode())==row['校后行SHA256']
            lines[i]=lines[i].replace(row['原发'],row['旧文'],1)
            assert sha(lines[i].encode())==row['校前行SHA256']
        return ''.join(lines).encode()
    if k!='2440':return b
    import runpy
    return runpy.run_path(str(c/'check-life-338.py'))['restore040'](b)

if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库占位 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--north',type=Path)
    args.add_argument('--raw',type=Path);args.add_argument('--threads',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.north,a.raw,a.threads)
