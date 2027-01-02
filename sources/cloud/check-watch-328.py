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
K='S0098';CHILD='S0098-D';AUTHOR='邓子睿';BOOK='澳宋故事会·鬼哨'
PID=532631324;SRC='https://lgqmonline.top/thread-21205-1-1.html#pid532631324'
BASE='6822d6c0c542d538fb5c291471c6df8324886721f84a41b5279628ee4a86177c'
OLD='077a6306c7f48bb9ecefe80981040534b299e1b8dd1d8a98e16b20301b11e7c1'
MOTHER='c8be6394fcd9119af0796423e7de5f9068951c30fa58f597c48b5a94a11434ae'
ED=[(3,35,'"','“','老兵第二句起引'),(3,51,'"','”','老兵第二句收引'),(5,1,'王阿富','王啊贵','接枪人，同班三号岗，第7至85行25处同名，编辑推校'),(5,19,'"','“','接枪者答话起引'),(5,37,'"','”','接枪者答话收引'),(15,66,'"','“','俗语起引'),(15,70,'"','”','俗语收引'),(29,18,'赵小狗','赵狗蛋','接班者，27及31行同一问答，编辑推校'),(65,55,'','。','句末补句号，67行另段')]
def adjust(b,back=False):
    t=b.decode().splitlines(keepends=True)
    for n,i,src,tgt,_ in ED:
        if back:src,tgt=tgt,src
        x=t[n-1];j=i-1
        assert x[j:j+len(src)]==src and (src or x[j:]=='\n')
        t[n-1]=x[:j]+tgt+x[j+len(src):]
    return ''.join(t).encode()
def gather(v):
    d=v/'library/临高启明同人官坛九辑'
    path=d/'分书/S0098 澳宋故事会';q=v/'cloud/040/S0098'
    z=(path/'分件/002 鬼哨.txt').read_bytes()
    assert sha(z)==BASE
    b=(path/'02 校读正文.txt').read_bytes()
    assert b==(q/'00 存本.txt').read_bytes()and sha(b)==OLD
    assert b''.join(b.splitlines(keepends=True)[62:151])==z
    return z
def directory(b):
    return [[CHILD,1,'鬼哨',1,89,count(b),sha(b),SRC]]
H='309b715b74c0d0a495198addd1da5e5a91fc7804eee19f7cd68859f060d2bf83'
REFS='S0002-460 S0002-461 S0002-462 S0002-463 S0011 S0040 S0061 S0062 S0064 S0071 S0072 S0074 S0080 S0081 S0082 S0087 S0098 S0098-A S0098-B S0098-C S0126 S0143'.split()
PRIV={'S0002':'三辑','S0079':'038','S0032':'038','S0154':'十四辑','S0020':'十四辑','S0068':'十三辑'}
DONE='S0002-460 S0002-461 S0002-462 S0002-463 S0061 S0080 S0098-A S0098-B'.split()
def refs(b,c,v):
    cat={r['编号']:r for r in read(c/'catalog.csv')};s=norm(b.decode());src=norm(adjust(b,True).decode())
    for k in REFS+(list(PRIV)if v else[]):
        if k in REFS:f=c/'text'/k/'manuscript.txt'
        elif PRIV[k].isdigit():f=v/'cloud'/PRIV[k]/k/'02 整理正文.txt'
        else:f,=(v/'library'/('临高启明同人官坛'+PRIV[k])/'分书').glob(k+' */02*.txt')
        z=f.read_bytes();r=cat[k]
        assert AUTHOR in r['署名']and sha(z)==r['存本SHA256'],k
        y=norm(z.decode('utf-8-sig'));i,j,m=longest(s,y);m0=longest(src,y)[2]
        yield [CHILD,k,r['作品'],r['署名'],sha(z),len(y),i,j,m,sha(s[i:i+m].encode()),m0,'已见项目成品'if k in DONE else'选本或存稿对照']
def changes(orig,b):
    for n,i,src,tgt,why in ED:
        yield [CHILD,PID,n+62,n,i,src,tgt,why,sha(orig.splitlines(keepends=True)[n-1]),sha(b.splitlines(keepends=True)[n-1]),SRC]
def lines(orig,b):
    notes={1:'东莞黄江哨所',3:'李贵全递枪，原称接哨照存',5:'应答并接枪，见第7至19行',7:'西面三号岗，王啊贵',9:'零点至两点班',11:'仍抱南洋式步枪',15:'握紧步枪，保留粤语词',17:'回想李贵全的话',19:'回应原先不信的态度',27:'赵狗蛋来交班',29:'交接后询问，见27及31行',31:'赵狗蛋回答并接枪',35:'第一次锁门',43:'事后闲谈',45:'李贵全说旧事，粤语繁体保留',47:'再站三号岗，两点至四点',51:'第二种异响',57:'刘麻子接哨',65:'第二次锁门，补句号',67:'原独段',79:'次日求证',83:'文员答话，粤语照原字',87:'回扣李贵全的旧事',89:'末行反问收束'}
    for i,(x,y)in enumerate(zip(orig.splitlines(keepends=True),b.splitlines(keepends=True),strict=True),1):
        if not count(x):continue
        assert (x!=y)==(i in {3,5,15,29,65})
        yield [CHILD,PID,i+2,i+62,i,count(x),count(y),sha(x),sha(y),notes.get(i,''),SRC]
def posts(p):
    data=[r for r in read(p/'sources/collection-9-parts.csv')if r['编号']==K]
    for pid,memo in [(532631272,'首楼说明短篇体例及论坛二创'),(532631280,'原1，已在母选，石牌营房'),(PID,'原2，黄江哨所，单列本号'),(532631386,'原3，已在母选，台湾逸事'),(532644542,'原16，阳台山夜哨另作S0087')]:
        r,=[r for r in data if r['发文号']==str(pid)and r['分区']==('附录'if pid==532631272 else'正文')]
        assert r['署名']==AUTHOR
        yield [K,r['分区'],r['顺序'],r['分件名'],r['署名'],r['楼层'],pid,r['日期'],r['非空白字符'],r['分件 SHA-256'],memo,r['阅读地址']]
def verify(v,p,d=None,all_files=False):
    if not __debug__:raise SystemExit('请启用断言')
    if str(v)=='-':v=None
    if str(d)=='-':d=None
    if not v and all_files:raise ValueError('全库需私存库')
    c=p/'sources/cloud'
    def grab(n,fp):return read(ROOT/f'watch-{n}-328.csv',fp)
    rec=grab('lines','ac8fc56ddb0ca422bce61e48e4762ab5f057183f20dc2f660978376a16a6d4b9')
    changeset=grab('changes','2c14f1145a58f593735502a83554479cd7820fa20a1b8efbcc48174bc171c978')
    notes=grab('posts','a69b3701d765e4b9a4358f70b1fb1e59b9e37548f33dace7561f716567673ef2')
    comp=grab('project','14c0f0733ca7ea70e99beeabe7e6b5c38cbb7d8e135a916848c40b8503e908e9')
    def subset(f,k=CHILD):return [r for r in read(f)if r['编号']==k]
    def one(f,k=CHILD):
        z,=subset(f,k);return z
    prod={z['编号']:z for z in read(p/'production/list.csv')}
    for q in DONE:assert prod[q]['已生成音频']=='是'and '1/1'in prod[q]['制作范围']
    assert one(c/'catalog.csv',K)['存本SHA256']==MOTHER and prod[K]['版本指纹']==MOTHER[:12]
    m=(c/'text'/K/'manuscript.txt').read_bytes()
    assert sha(m)==MOTHER
    chosen=subset(c/'chapters-040.csv',K)
    assert len(chosen)==12 and not any('鬼哨'in r['分件名']or str(PID)in r['来源']for r in chosen)
    history=[r for r in read(c/'selection-040.csv')if r['原号']==K]
    assert len(history)==16 and [int(r['原序'])for r in history if r['选本起行']]==[1,3,4,6,*range(8,16)]
    r=history[1]
    assert r['固定发文号']==str(PID)and r['原起行']=='63'and r['原止行']=='151' and r['原分件SHA256']==BASE and r['归类'].startswith('B')
    same(list(posts(p)),notes)
    assert notes[2]['原件SHA256']==BASE and notes[2]['来源']==SRC
    r,=[z for z in subset(p/'sources/collection-9-contents.csv',K)if z['发文号']==str(PID)]
    assert '3–91'in r['说明'] and r['分件名']=='鬼哨'and r['原帖']==SRC
    if d:
        dst=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
        table=read(d/'目录.csv');meta=[one(d/'来源与校记.csv')]
    else:
        root=c/'text'/CHILD;dst=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        table=subset(c/'chapters-328.csv');meta=[one(c/f)for f in ('ready.csv','catalog.csv')]
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==SRC
        assert prod[CHILD]['版本指纹']==H[:12]and prod[CHILD]['作品']==BOOK
    assert all(r['署名']==AUTHOR and r['作品']==BOOK and r['存本SHA256']==H and r['来源']==SRC for r in meta)
    assert sorted(z.name for z in dst.glob('*.txt'))==['001.txt']and b==(dst/'001.txt').read_bytes()
    assert sha(b)==H and count(b)==3409
    same(directory(b),table)
    orig=adjust(b,True)
    assert sha(orig)==BASE and adjust(orig)==b and count(orig)==3408
    same(list(changes(orig,b)),changeset);same(list(lines(orig,b)),rec)
    t=b.decode();s=norm(t);x=['']+orig.decode().splitlines()
    assert len(s)==len(norm(orig.decode()))==2987 and len(x)==90 and len(rec)==45 and len(changeset)==9
    assert x[3].find('李贵全')>=0 and '递过来'in x[3] and x[5].startswith('王阿富接过枪')
    assert '王啊贵'in x[7]and '0点到2点'in x[9] and '步枪'in x[11]and '李贵全'in x[17]and '李贵全'in x[19]
    assert [z.count('赵狗蛋') for z in x[27:32:2]]==[1,0,1]and '赵小狗'in x[29]
    assert '2点到4点'in x[47]and '刘麻子'in x[57]and x[89].endswith('？')
    assert orig.decode().count('王啊贵')==25 and t.count('王啊贵')==26 and t.count('赵狗蛋')==3
    assert all(y not in t for y in ['王阿富','赵小狗','"'])
    assert len(set(i for i in t.splitlines()if i))==45 and t.count('“')==t.count('”')==24
    assert all(z.count(a)==z.count(e)for z in t.splitlines()for a,e in ('“”','‘’','（）','《》'))
    assert not re.search('[□*�]|[Xx×]{2,}|唱|歌|待续|未完',t)
    same(list(refs(b,c,v)),comp if v else comp[:len(REFS)])
    assert len(comp)==28 and max(int(r['最长连续同文'])for r in comp)==13
    if v:
        assert orig==gather(v)
        lib=v/'library/临高启明同人官坛九辑'
        rows=subset(lib/'分件行号.csv',K)
        r,=[u for u in rows if u['发文号或章节号']==str(PID)]
        assert r['分件 SHA-256']==BASE and r['提取底本 SHA-256']=='84a55aef96f5cb9813cbaa9ae70590bb92a6a3258acff4b6594ddb3eb6dc7ea7'
        assert r['连续稿起行']=='63'and r['连续稿末行']=='151'and r['来源页图片标签数']=='0'
        a=(lib/'分书/S0098 澳宋故事会/附录/001 作者说明.txt').read_bytes()
        assert a==(v/'cloud/040/S0098/附录/001.txt').read_bytes()and sha(a)==notes[0]['原件SHA256']
        assert '二创'in a.decode()and '小故事'in a.decode()
        for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            r=(v/'records/audio'/f).read_text()
            assert not any(y in r for y in ('鬼哨','黄江哨所','王阿富','王啊贵','532631324')),f
        if all_files:
            hits,stats=project(b,v,CHILD)
            assert not hits and sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    print(CHILD,'一件3408→3409字，9处可逆校订，45行核合',len(comp)if v else len(REFS),'组对照','九辑与040原件'if v else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(description='私存库 补遗库 [兼容位 [暂存分书目录]]，纯公库用 - .')
    for n in ['private','public']:a.add_argument(n,type=Path)
    for n in ['original','stage']:a.add_argument(n,nargs='?',type=Path)
    a.add_argument('--all',action='store_true')
    q=a.parse_args()
    verify(q.private,q.public,q.stage,q.all)
