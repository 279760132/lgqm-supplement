import csv,html,re,hashlib,json,unicodedata,subprocess,gzip
from pathlib import Path
from urllib.parse import quote
K='S0936';AUTHOR='气持样';BOOK='临高八景'
ROOT=Path(__file__).resolve().parent
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
B_REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
FILE='data/wikitext/临高八景.txt'
RAW='1c015428411b29d0299112df64fef891bb0143fe8b4d97ca37fc9b919749ce59'
DIR='08b5febc59c7850d09e8dabadba79aaa4d3e38e0b5727728230d7cf938e6cecf'
TOP='http://tieba.baidu.com/p/4478185863'
W='S0670';WH='e15e381182399662228f0602de3cf8d431f1142366fedfe8c49fffd876009dc1'
def url(a,z):return f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(FILE)}#L{a}-L{z}'
def northurl(a,z):return f'https://github.com/lzjluzijie/beichao/blob/{B_REV}/content/beichao/744847.md#L{a}-L{z}'
LOCATION=url(1,123)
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
RANGES=[(23,27),(28,36),(41,47),(51,53),(57,59),(63,67),(71,79),(83,91),(95,107)]
TITLES='临高八景（引言） 临高之角 神威将军 水晶龙宫 如梦幻境 玄铁长龙 云升神宫 圣船金霞 流光飞火—东门灯海'.split()
def rebuild(raw):
    assert sha(raw)==RAW
    l=['']+raw.decode().splitlines()
    assert l[1]=='{{同人作品版权声明}}'and l[4]==AUTHOR and TOP in l[10]and l[15]=='完结，待转正。'
    assert l[23]=="<big>'''临高八景'''</big>"and l[123]=='[[分类:同人作品]]'
    out=[];parts=[];n=1
    for j,(a,z)in enumerate(RANGES):
        title=TITLES[j];start=n
        rows=[]
        for i in range(a,z+1):
            v=l[i]
            if not v or v.startswith('<div'):continue
            if i==23:v=BOOK
            elif i==a:
                v=v.strip().strip('=').strip();assert v.endswith(title)
            assert not re.search('[<>□*�]|歌曲|唱',v)
            rows.append(v);n+=2
        body=(('\n'if j else'')+'\n\n'.join(rows)+'\n').encode()
        parts.append([K,j+1,title,start-int(j>0),n-2,count(body),sha(body),url(a,z)])
        out.append(body)
    return out,parts
def storefigs(k,b,ref,p,v):
    # 归一比较不改变原字
    s=norm(b.decode('utf-8-sig'))
    lib=v/'library/临高启明同人底稿总集'
    index=read(lib/'底稿索引.csv')
    for r in index:
        if r['卷号']not in ref:continue
        x=(lib/r['文件']).read_bytes();assert sha(x)==r['SHA256']
        y=norm(x.decode('utf-8-sig'))
        a,z,m=longest(s,y)
        yield [k,r['卷号'],r['原序'],r['作品'],r['作者'],r['SHA256'],a,z,m,sha(s[a:a+m].encode())]
REF='2210 2607 2637 2808 2817 2899 2308 2403 2814'.split()
H='94b776fae4812cab59b088dafece0fb90e7c59299d801de9e41e000d505f4299'
def git(o,rev,f):return subprocess.check_output(['git','-C',o,'show',rev+':'+f])
def linehash(l,a,z):return sha(('\n'.join(l[a:z+1])+'\n').encode())
def references(o):
    main=git(o,REV,FILE);assert sha(main)==RAW
    l=['']+main.decode().splitlines()
    for name,a,z,r,t,note in [
      ('东门市3D影像震撼发布',104,120,97,107,'旧页108指向贴吧发文87546491552。正文110至120仅末段第242列不同，八景作王，引文作极。'),
      ('学生狗看临高两个月，自己yy的大世界求大神轻喷',107,111,30,36,'去题签后归一相同。111行署气持祥。'),
      ('邪术同人急就章',4260,4268,43,47,'4260行称八景取自气持祥同人。第七景有部分同文。'),
      ('徐老五',451,451,53,59,'451行提及评比和合作社，另有电影院同文。'),
      ('捕鲸船上的日子',241,241,25,27,'仅作提及临高八景的旁证。')]:
        f='data/wikitext/'+name+'.txt';v=['']+git(o,REV,f).decode().splitlines()
        assert '临高八景'in ''.join(v[a:z+1])
        if a==104:
            assert v[108]==TOP+'?pid=87546491552&cid=0#87546491552'
            assert l[97:107]==v[110:120]
            assert [(i,x,y)for i,(x,y)in enumerate(zip(l[107],v[120],strict=True),1)if x!=y]==[(242,'王','极')]
        if a==107:assert '气持祥'in v[111]and norm(v[107]+v[109])==norm(BOOK+''.join(l[30:37]))
        if a==4260:assert '气持祥'in v[a]
        yield [K,name,a,z,linehash(v,a,z),r,t,linehash(l,r,t),note,f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(f)}#L{a}-L{z}']
def postrows(north,threads):
    n=['']+git(north,B_REV,'content/beichao/744847.md').decode().splitlines()
    with gzip.open(threads,'rb')as f:
        doc=next(z for line in f if b'744847'in line and str((z:=json.loads(line))['tid'])=='744847')
    posts=dict(zip([i for i,y in enumerate(n)if '于 'in y and '发表了：'in y],doc['posts'],strict=True))
    assert n[880]=='（完）'and [i for i in posts if i>=864 and posts[i]['uid']==posts[864]['uid']]==[864,904,916]
    for i,z,a,pid,note in [(864,880,866,11491157,'尾声至完字，对应S0670第491至505行。'),(904,912,912,11492389,'回答第884行读者关于身份的问题。'),(916,924,924,11492390,'回答第890行读者。尾声意见不代表已经执行处置。')]:
        x=posts[i]
        assert x['pid']==pid and n[i]=='bart 于 '+x['post_time']+' 发表了：'
        yield [W,1057,'bart',pid,x['post_time'],i,a,z,sha(x['content'].encode()),linehash(n,a,z),note,northurl(i,z)]
def rawparts(raw):
    l=['']+raw.decode().splitlines()
    _,parts=rebuild(raw)
    for row,(a,z) in zip(parts,RANGES,strict=True):
        yield row[:3]+[a,z,linehash(l,a,z)]+row[3:]
def verify(v,p,o=None,d=None,north=None,threads=None,all_files=False):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    if str(v)=='-':v=None
    if str(o)=='-':o=None
    if str(d)=='-':d=None
    def grab(n,fp):return read(ROOT/f'sight-{n}-310.csv',fp)
    parts=grab('parts','4fe52e79cb039590fceef708f0f8d1ed0f1fa4c477d288536b0c5839b3bdd5f3')
    comp=grab('project','6fa23236616b0996735be4e1186690d86f6a660fb84c906fcf6e2d815a1a641c')
    overlap=grab('overlap','6fdccda848b44074b13f98226f414b02525ce359120aa7eaaeb18fc122c98c17')
    src=grab('refs','ae71d677dda5f64570fad0c005ba3979edb30b3ce2c1f18281243ef4d6f4f785')
    wuz=grab('wuzhou','7452b42006c834fc65b01e54d684845589d94ca4b8c5a5e1f7e7c3f37349bfe4')
    def subset(f,k):return [r for r in read(f)if r['编号']==k]
    def one(f,k):
        x,=subset(f,k);return x
    prod={r['编号']:r for r in read(p/'production/list.csv')}
    assert prod['2814']['已生成音频']=='是' and prod[W]['版本指纹']==WH[:12]
    w=(c/'text'/W/'manuscript.txt').read_bytes()
    assert sha(w)==WH
    assert one(c/'catalog.csv',W)['存本SHA256']==WH
    last=subset(c/'chapters-025.csv',W)[-1]
    assert last['起行']=='491'and last['止行']=='505'and last['SHA256']==wuz[0]['实文SHA256含LF']
    assert sha(b''.join(w.splitlines(keepends=True)[490:]))==last['SHA256']
    assert [x['PID'] for x in wuz]==['11491157','11492389','11492390']
    if north or threads:
        assert north and threads
        same(postrows(north,threads),wuz)
    if d:
        selected=read(d/'目录.csv');meta=one(d/'来源与校记.csv',K)
    else:
        selected=subset(c/'chapters-310.csv',K);meta=one(c/'catalog.csv',K)
        assert prod[K]['可开始制作']=='否'and prod[K]['版本指纹']==H[:12]
        assert not subset(c/'ready.csv',K)
    assert meta['分类']=='G' and meta['署名']==AUTHOR and meta['存本SHA256']==H
    assert len(selected)==9 and sum(int(x['非空白字符'])for x in selected)==4454
    assert [[r[k]for k in selected[0]]for r in parts]==fields(selected)
    if o:
        same(references(o),src)
        raw=git(o,REV,FILE)
        same(rawparts(raw),parts)
        bodies,table=rebuild(raw)
        same(table,selected);assert sha(b''.join(bodies))==H
    if v:
        base=v/'cloud/025'/W
        assert (base/'02 整理正文.txt').read_bytes()==w
        old=(v/'library/临高启明同人底稿续校/核对/567组原存/S0670.txt').read_bytes()
        assert sha(old)=='29bf011f30577b8c4d781764d661cdcca39b5c9adee40251889ae38ddf522300'
        assert old.decode().replace('圌','')==w.decode()
        assert [i for i,s in enumerate(old.decode().splitlines(),1)if '圌'in s]==[71,79,83]
        t=(base/'对照/北朝744847-864.txt').read_bytes()
        assert sha(t)=='2a40b93be50aab39e29135eb2461d4172382e5678a24cc1b750644b7c6087477'
        assert t.decode().strip().splitlines()[-15:]==w.decode().splitlines()[490:]
        directory=(v/'cloud/135/directory.tmp').read_bytes()
        assert sha(directory)==DIR
        l=['']+directory.decode().splitlines()
        for begin,number,name,by,place,dt in [(3679,257,BOOK,AUTHOR,'临高','2016-04-17'),(14089,1057,'一个半大不小的元老的经历','Bart','梧州','2018-04-14')]:
            assert l[begin]==f'<td>{number}</td>' and name in l[begin+1]
            assert [l[begin+j]for j in (2,4,6,7)]==[f'<td>{x}</td>'for x in [by,place,dt,'完结']]
        dst=d or v/'cloud/310'/K
        raw=(dst/'原件/257.txt').read_bytes()
        same(rawparts(raw),parts)
        bodies,table=rebuild(raw);same(table,selected)
        files=sorted((dst/'分章').glob('*.txt'))
        assert bodies==[f.read_bytes()for f in files]
        b=b''.join(bodies)
        assert sha(b)==H and count(b)==4454 and len(norm(b.decode()))==4134
        assert (dst/'00 存本.txt').read_bytes()==b==(dst/'02 整理正文.txt').read_bytes()
        same(storefigs(K,b,REF,p,v),comp)
        for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            s=(v/'records/audio'/f).read_text()
            assert not any(y in s for y in [BOOK,'玄铁长龙','神威将军','4478185863','东门灯海'])
        if all_files:
            hits,stats=project(b,v,K);same(hits,overlap)
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库需私库')
    print('S0936 G 九件4454字，S0670六件末件与尾声吻合。','旧页'if o else'','私存件'if v else'','固定发文'if threads else'','总集3523'if all_files else'')
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(description='私库 补遗库 [原书库 [暂存分书目录]]，纯公库用 - .')
    for n in ['private','public']:a.add_argument(n,type=Path)
    for n in ['original','stage']:a.add_argument(n,nargs='?',type=Path)
    a.add_argument('--all',action='store_true');a.add_argument('--north',type=Path);a.add_argument('--threads',type=Path)
    q=a.parse_args()
    verify(q.private,q.public,q.original,q.stage,q.north,q.threads,q.all)
