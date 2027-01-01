import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
K='S0678';CHILD='S0678-01';AUTHOR='ziming zhang'
NAME='南海剪影（一）'
LOCATION='https://web.archive.org/web/20190814004325/http://lgqm.huijiwiki.com:80/wiki/%E5%8D%97%E6%B5%B7%E5%89%AA%E5%BD%B1'
H=OLD='9a9f091c759a3e3d1f032db575751ef176c78509bc49321d81d48f642c5bb1b4'
M='ff6bf4d130a34f2ae10a4a3ec7d3aff666391a53892fb5d983e95fdde8fa57c4'
PAGE='ac94d5e8ef9a6754b01f01afedfbc1a7d12c0dca502598d0ddb1198a07fd0695'
DUMP='a466b15f59d678a842e2e13b925194bdb975a1c636420cf54bae43fa8e06c7d6'
URL='https://zhuanlan.zhihu.com/p/29026585'
LINES=[457,458,*range(463,474)]
def rebuild(private):
    base=private/'cloud/148/S0678'
    source=(base/'原页.json').read_bytes()
    assert sha(source)==DUMP
    data=json.loads(source)
    assert data['原响应SHA256']==PAGE and data['旧页']==LOCATION and data['版本']=='16535'
    assert data['引用']==['https://web.archive.org/web/20190814004325/'+URL]
    assert all(s in data['页头']for s in ['南海剪影（1）','知乎：ziming zhang','未完结','2017-09-03'])
    a=data['节点'];assert list(map(int,a))==LINES
    assert [x[0]for x in a.values()]==['quote']*2+['p']*11
    b=''.join(a[str(i)][1]+'\n'for i in LINES).encode()
    assert sha(b)==H
    for name in ['00 存本.txt','02 整理正文.txt','分章/001.txt']:assert (base/name).read_bytes()==b
    return [b]
def directory(pieces):
    b,=pieces
    yield [CHILD,1,'南海剪影（一），含编者序与署名',1,13,count(b),sha(b),LOCATION]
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
PUBLIC='2577 S0674 2911 2741 2043 2036 2682 2737 2186 2262 2272 2641 2935 2912 S0828 S0861 S0862 S0900 S0906 S0910'.split()
PRIVATE={'S0768':'082','2424':'048','N0079':'049','2778':'097','2089':'105'}
AUDIO=[('1001','98','112','7f1f4ff560a048253fa8092fb6322d1f74a62de75b84bd830c39ebe25c69bbb7'),('2006','41','41','28648d69ac004d1b664531ce0fe0bdab3e25dcd9828baca8d3461ecf2cf4d9e5')]
def refs(s,p,v):
    c=p/'sources/cloud';cat={r['编号']:r for r in read(c/'catalog.csv')}
    def compare(k,name,author,b):
        y=norm(b.decode('utf-8-sig'));a,j,m=longest(s,y)
        return [CHILD,k,name,author,sha(b),len(y),a,j,m,sha(s[a:a+m].encode())]
    for k in PUBLIC:
        b=(c/'text'/k/'manuscript.txt').read_bytes();r=cat[k]
        assert sha(b)==r['存本SHA256']
        yield compare(k,r['作品'],r['署名'],b)
    if not v:return
    for k,d in PRIVATE.items():
        r=cat[k];b=(v/f'cloud/{d}/{k}/02 整理正文.txt').read_bytes()
        assert sha(b)==r['存本SHA256']
        yield compare(k,r['作品'],r['署名'],b)
    lib=v/'library/临高启明同人底稿总集'
    tab=read(lib/'底稿索引.csv')
    base=v/'records/audio'
    contents=read(base/'底稿对照.csv');videos=read(base/'逐集视频.csv')
    for k,n,f,fp in AUDIO:
        r,=[r for r in tab if r['卷号']==k and r['原序']==n and r['SHA256']==fp]
        rec,=[x for x in contents if x['卷号']==k and x['原序']==n]
        vid,=[x for x in videos if x['卷号']==k and x['分P']==f]
        assert rec['SHA256']==fp and '新生活'in rec['标题'] and '新生活'in vid['标题']
        b=(lib/r['文件']).read_bytes()
        assert sha(b)==fp
        yield compare(k,r['篇名'],r['作者'],b)
def lines(b):
    tags=['刊内编者序，说明按期约稿，一期一则','文内署名，保留在编者序后','广东集体农场与土地权属难题','惠州视察，进度滞后','县里解释原因','农相讲散步时的见闻','以狗叫辨田界','反问县里干部','在场干部表态','《临高日报》载提前建成及后续影响','叙述者私下追问','农相答话','叙述者回顾教诲，回扣狗叫']
    for j,(i,line,n) in enumerate(zip(LINES,b.splitlines(keepends=True),tags,strict=True),1):
        yield [CHILD,K,j,i,'quote'if j<3 else'p',count(line),sha(line),n,LOCATION]
def pagecheck(wiki,b):
    raw=wiki.read_bytes();assert sha(raw)==PAGE
    z=['']+raw.decode().splitlines()
    assert AUTHOR in z[440]and URL in z[444] and '南海剪影（1）'in z[444]and '未完结'in z[445]
    assert all('2017-09-03'in z[i]for i in [446,447])
    def extract(s):return html.unescape(re.sub('<[^>]+>','',s)).strip()
    assert [i for i in range(452,479)if extract(z[i])]==LINES
    assert b==''.join(extract(z[i])+'\n'for i in LINES).encode()
ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,pages=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    ls=read(ROOT/'scenes-lines-292.csv','da47953af95cdb2e3984998884b427bad70d7179fbd2c933be0a7496369b51c3')
    comp=read(ROOT/'scenes-project-292.csv','2f7a9a6c4af81d31275e678ed733f3657e4c1996fc73c1bba2c54e48289dea93')
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert all(production[k]['已生成音频']=='是'for k in '1001 2006 2186 2262 2682 2737 2912'.split())
    assert production[K]['可开始制作']=='否'and one(c/'catalog.csv',K)['分类']=='D'
    mother=one(c/'chapters-148.csv',K)
    assert mother['SHA256']==H and mother['来源']==LOCATION
    e=one(c/'editions-148.csv',K)
    assert e['基线SHA256']==e['整理SHA256']==H and e['归一SHA256']==M
    w=one(c/'witness-148.csv',K);pos=one(c/'positions-148.csv',K)
    assert w['原发号']=='29026585'and w['修订']=='16535'and w['快照']==LOCATION
    assert w['响应SHA256']==PAGE and w['归档SHA256']==DUMP
    assert pos['SHA256']==H and list(map(int,pos['旧页行'].split(',')))==LINES
    legacy=one(c/'directory-135.csv',K)
    source,=[r for r in read(c/'wiki-rights-148.csv')if r['对应稿']==K]
    assert source['页面标注原帖']==URL and source['页内署名']==AUTHOR
    assert source['旧目录序号']==legacy['目录序号']=='952'
    assert source['页面状态']==legacy['目录状态']=='未完结'
    assert source['官坛待核']==legacy['原线索']=='https://lgqmonline.top/thread-957-1-1.html'
    assert source['目录署名']==legacy['目录署名']==AUTHOR.replace(' ','')
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-292.csv')
        for table in ['ready.csv','catalog.csv']:
            item=one(c/table)
            assert item['存本SHA256']==H and item['署名']==AUTHOR and item['分类']=='A'
            assert item['来源']==LOCATION
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==LOCATION
        assert production[CHILD]['版本指纹']==H[:12]
    else:
        root=Path(d);dest=root/'分章';b=(root/'02 整理正文.txt').read_bytes()
        chapter_rows=read(root/'目录.csv')
        item=one(root/'来源与校记.csv')
        assert item['存本SHA256']==H and item['来源']==LOCATION
    assert len(list(dest.glob('*.txt')))==1 and(dest/'001.txt').read_bytes()==b
    assert sha(b)==H and count(b)==659 and len(b.splitlines())==13
    same(directory([b]),chapter_rows);same(lines(b),ls)
    s=norm(b.decode());assert len(s)==578 and sha(s.encode())==M
    x=['']+b.decode().splitlines()
    for i,w in [(1,'每周刊登一则短文'),(2,'作者：李筌'),(4,'进度严重滞后'),(7,'狗'),(10,'提前建设完成'),(11,'听到狗叫'),(13,'农相的教诲')]:
        assert w in x[i]
    assert not re.search('[□*�]|[Xx×]{2,}|待续|未完|唱|歌',b.decode())
    for row in x:
        for a,z in ('“”','（）','()','‘’','《》'):assert row.count(a)==row.count(z)
    if str(v)=='-':v=None
    same(refs(s,p,v),comp if v else comp[:len(PUBLIC)])
    if pages:pagecheck(pages/'idx952.tmp'if pages.is_dir()else pages,b)
    if v:
        assert rebuild(v)==[b]
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            raw=(rec/name).read_text().casefold()
            assert not any(w in raw for w in '南海剪影 ziming bonex 李筌 29026585 集体农场 吴南海 惠州 田界'.split()),name
        if all_files:
            hits,stats=project(b,v)
            assert not hits
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    print('S0678-01 南海剪影（一），659字，13行。','已从节点还原'if v else'公开选本','灰机原页'if pages else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库占位 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--pages',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.pages)
