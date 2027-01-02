import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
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
def project(body,private,CHILD):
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
K='2637';CHILD='2637-02';BOOK='白厅里的澳宋女人·英格兰篇·在海上';AUTHOR='气持样'
H='c94c6897cbfe70e2a13bd82d5a199d19723439e51cd162cf483fa1a9f8118eff'
MOTHER='805c0b464755bfa10b07a651ddccea04979c791700b9b2b40535df559046857e'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NAME=['英格兰篇·在海上','英格兰篇·在海上2']
from urllib.parse import quote
LINK='https://github.com/lzjluzijie/lgqm/blob/'+REV+'/data/wikitext/'+quote('白厅里的澳宋女人.txt')
SRC=LINK+'#L696-L972'
def url(i):return LINK+['#L696-L789','#L790-L972'][i-1]
def edition(parts):return [parts[0],b'\n'+parts[1]]
def old(v,p):
    path=v/'cloud/033'/K/'附录'
    fs=[(path/f'{i:03}.txt').read_bytes()for i in (1,2)]
    assert sha(b'\n'.join(fs))==H
    return fs
def directory(pieces):
    for j,b in enumerate(pieces):
        yield [CHILD,j+1,NAME[j],[1,94][j],[93,277][j],count(b),sha(b),url(j+1)]
REFS='2637 2210 2585 2180 2764 S0451 S0933 2032 2530-02'.split()
PRIV={'2817':'048','2899':'054','2607':'065','2808':'095','2561':'100','S0936':'310'}
def refs(s,c,v):
    cat={r['编号']:r for r in read(c/'catalog.csv')}
    def row(k,name,author,b):
        y=norm(b.decode('utf-8-sig'));a,j,m=longest(s,y)
        return [CHILD,k,name,author,sha(b),len(y),a,j,m,sha(s[a:a+m].encode())]
    for k in REFS+(list(PRIV)if v else[]):
        path=c/'text'/k/'manuscript.txt'if k in REFS else v/'cloud'/PRIV[k]/k/'02 整理正文.txt'
        b=path.read_bytes();assert sha(b)==cat[k]['存本SHA256']
        if k in PRIV or k in (K,'2210'):assert AUTHOR in cat[k]['署名']
        yield row(k,cat[k]['作品'],cat[k]['署名'],b)
    if v:
        lib=v/'library/临高启明同人底稿总集'
        for r in read(lib/'底稿索引.csv'):
            if r['卷号']not in(K,'2845'):continue
            b=(lib/r['文件']).read_bytes()
            assert sha(b)==r['SHA256']
            yield row('旧'+r['卷号'],r['篇名'],r['作者'],b)
def links(c,ed):
    ann=[r for r in read(c/'annex-033.csv')if r['编号']==K]
    for j,(z,cur)in enumerate(zip(ann,ed,strict=True)):
        assert z['来源']==url(j+1) and z['分件名'].endswith(NAME[j])
        assert sha(cur[j:])==z['SHA256'] and count(cur)==int(z['非空白字符'])
        yield [K,CHILD,AUTHOR,j+1,NAME[j],[696,790][j],[788,972][j],[685,779][j],[777,961][j],[1,94][j],[93,277][j],count(cur),z['SHA256'],sha(cur),url(j+1)]
def lines(b):
    note={696:'保留英格兰篇总题',698:'第一题',700:'以海葬开篇',708:'徐元恩在场',710:'神父指责',722:'回叙一周前科亭发病',744:'提出诊治请求',788:'米勒接受请求',790:'第二题',792:'次日接前题',880:'收下项链',886:'原省略号',912:'托付',918:'科亭病故，围攻发生',928:'原六点',940:'米勒出示文件',950:'船长制止私刑，伦敦尚未抵达',954:'人群散去',966:'四人商议避免再惹事',970:'保留省略号末半角点',972:'回到开篇海葬，以誓词收束。与旧2845第123行同43归一字'}
    for j,x in enumerate(b.splitlines(keepends=True),1):
        if not count(x):continue
        i=j+695
        yield [CHILD,i,j+684,j,1 if j<94 else 2,j if j<94 else j-93,count(x),sha(x),note.get(i,''),LINK+f'#L{i}']
def base_check(o,b):
    z=subprocess.check_output(['git','-C',o,'show',REV+':data/wikitext/白厅里的澳宋女人.txt'])
    assert sha(z)=='bc09e0c49a751a4c04e0361d05b739b7113401e5863fe1c8895c6774e6827cef'
    l=['']+z.decode().splitlines()
    assert AUTHOR in l[7] and AUTHOR in l[10]and '4327849956'in l[11]and '4467732761'in l[12]and '白厅里的澳洲女人'in l[12]
    assert '未完结'in l[27] and '科庭商团'in l[39]and '科亭'in l[694]
    assert l[696]=='==英格兰篇=='and l[698]=='==='+NAME[0]+'==='and l[790]=='==='+NAME[1]+'==='
    assert all(not v or v.startswith(('{{','[['))for v in l[973:])
    plain=''.join((l[i].strip('=')if i in [696,698,790]else l[i])+'\n'for i in range(696,973))
    assert plain.encode()==b
def verify(v,p,o=None,d=None,all_files=False):
    if not __debug__:raise SystemExit('请启用断言')
    if str(v)=='-':v=None
    if str(o)=='-':o=None
    if str(d)=='-':d=None
    if not v and all_files:raise ValueError('全库模式需私存库')
    c=p/'sources/cloud'
    def grab(n,fp):return read(ROOT/f'ship-{n}-325.csv',fp)
    rec=grab('lines','8b9c9d3b16def676c568735f5ac75009a790de4d3977e1410be8ecaaf36bcf8c')
    parts=grab('parts','bfd2d16a45d577275d1246915ed8829ab94e9b026cadbe47eaeb190475bf2a40')
    cmp=grab('project','09e8eb5965f01e0307146d8015b5d9d5b65da71f316c0757ffbd704e826e1440')
    def subset(f,k=CHILD):return [r for r in read(f)if r['编号']==k]
    def one(f,k=CHILD):
        z,=subset(f,k);return z
    prod={z['编号']:z for z in read(p/'production/list.csv')}
    assert one(c/'catalog.csv',K)['存本SHA256']==MOTHER and prod[K]['版本指纹']==MOTHER[:12]
    m=(c/'text'/K/'manuscript.txt').read_bytes()
    assert sha(m)==MOTHER and len(norm(m.decode()))==28026
    assert '白厅里的澳洲女人'in one(c/'project-033.csv',K)['项目分集查词']
    assert len(subset(c/'chapters-033.csv',K))==13
    if d:
        dst=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
        table=read(d/'目录.csv');meta=[one(d/'来源与校记.csv')]
    else:
        root=c/'text'/CHILD;dst=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        table=subset(c/'chapters-325.csv');meta=[one(c/f)for f in ('ready.csv','catalog.csv')]
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==SRC
        assert prod[CHILD]['版本指纹']==H[:12]and prod[CHILD]['作品']==BOOK
    assert all(r['署名']==AUTHOR and r['作品']==BOOK and r['存本SHA256']==H and r['来源']==SRC for r in meta)
    assert sorted(z.name for z in dst.glob('*.txt'))==['001.txt','002.txt']
    pieces=[f.read_bytes()for f in sorted(dst.glob('*.txt'))]
    assert b==b''.join(pieces)and sha(b)==H and count(b)==8558
    assert pieces[1].startswith(b'\n') and len(pieces[0].splitlines())==93
    same(list(directory(pieces)),table);same(list(links(c,pieces)),parts);same(list(lines(b)),rec)
    t=b.decode();s=norm(t);x=['']+t.splitlines()
    assert len(s)==7629 and len(x)==278 and len(rec)==139 and len({u for u in x if u})==139
    assert x[1]=='英格兰篇'and x[3]==NAME[0] and not x[94] and x[95]==NAME[1]
    assert '一周前'in x[27]and '人群都散开'in x[259]and '希波克拉底誓言'in x[277]
    assert '科庭'not in t and '科亭'in t and t.count('“')==t.count('”')==115
    assert all(z.count(a)==z.count(e)for z in x for a,e in ('“”','‘’','（）','《》'))
    assert not re.search('[□*�]|[Xx×]{2,}|唱|歌|待续|未完|见图',t)
    same(list(refs(s,c,v)),cmp if v else cmp[:len(REFS)])
    assert len(cmp)==17 and max(int(r['最长连续同文'])for r in cmp[:15])==9
    if o:base_check(o,b)
    if v:
        assert edition(old(v,p))==pieces
        lib=v/'library/临高启明同人底稿总集'
        archive={r['卷号']:r for r in read(lib/'底稿索引.csv')if r['卷号'] in [K,'2845']}
        a=(lib/archive[K]['文件']).read_bytes()
        assert b==b''.join(a.splitlines(keepends=True)[684:]) and norm(a.decode())==norm(m.decode())+s
        y=(lib/archive['2845']['文件']).read_text().splitlines()
        assert s[-43:]in norm(y[122])
        for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            r=norm((v/'records/audio'/f).read_text())
            assert not any(norm(y) in r for y in ('白厅里的澳宋女人','白厅里的澳洲女人','Lady Ao’Song','英格兰篇','科亭商团','科庭商团','气持样','徐元恩','4467732761','4327849956','在海上')),f
        if all_files:
            hits,stats=project(b,v,CHILD)
            assert [(q[1],q[4:9])for q in hits]==[('2637',[0,28026,7629,1,277]),('2845',[7586,4428,43,277,277])]
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    print(CHILD,'8558字两件，033两附录及139行指纹通过。',len(cmp)if v else len(REFS),'组核合','原页核合'if o else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(description='私库 补遗库 [原库 [暂存分书目录]]，纯公库用 - .')
    for n in ['private','public']:a.add_argument(n,type=Path)
    for n in ['original','stage']:a.add_argument(n,nargs='?',type=Path)
    a.add_argument('--all',action='store_true')
    q=a.parse_args()
    verify(q.private,q.public,q.original,q.stage,q.all)
