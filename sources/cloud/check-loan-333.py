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
K='2233';CHILD='2233-06';AUTHOR='真红骑士';BOOK='南明黄昏·南京故宫后廷、长刀之夜'
BASE='a4d806979750bc2de9976ebb8a30f7f2a51d25e517c73af4337bf290fcf72deb'
MOTHER='dae9fd76af565ffff58908b3f89dda93db733ac0bddd8ecdaa5a389166e083d9'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
from urllib.parse import quote
LINK='https://github.com/lzjluzijie/lgqm/blob/'+REV+'/data/wikitext/'+quote('南明黄昏.txt')
SRC=LINK+'#L498-L562'
def url(i):return LINK+['#L498-L512','#L514-L562'][i-1]
def northurl(a,z):return f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/522458.md#L{a}-L{z}'
def old(v):
    p=v/'cloud/023/2233/附录'
    fs=[(p/f'{i:03}.txt').read_bytes()for i in [3,4]]
    assert sha(b'\n'.join(fs))==BASE
    return fs
def edition(orig):
    a,b=orig
    assert b.decode().count('‘善后大借款‘')==1
    return [a,b'\n'+b.decode().replace('‘善后大借款‘','‘善后大借款’').encode()]
def restore(ed):
    a,b=ed
    assert b.startswith(b'\n')and b.decode().count('‘善后大借款’')==1
    return [a,b[1:].decode().replace('‘善后大借款’','‘善后大借款‘').encode()]
def directory(ed):
    for j,b in enumerate(ed):
        yield [CHILD,j+1,['南京故宫后廷','长刀之夜'][j],[1,16][j],[15,61][j],count(b),sha(b),url(j+1)]
H='76b6e7fd674b7551e4febc2bd6946ad882cd6d7f66ef30d7ed5b8ea616067f7b'
POSTS=[(121,5069106,1586,1592,1612,'南京故宫后廷，末附先借款后长刀之夜的次序及更新说明'),(123,5070388,1626,1636,1638,'作者回应借款用意，非正文'),(128,5071890,1684,1692,1710,'续曹公公问答，末附询问'),(138,5075209,1820,1826,1838,'深河与夜捕，末附更新解释'),(142,5078595,1876,1886,1898,'借款宣布、释放、士子笔记及小注'),(190,5329968,2550,2558,2558,'另题后预告秋赋案，母作未完')]
REFS='S0409 2894 2626 2413 2275 S0833 S0876 2229 2390 2390-01 2757 S0092-01'.split()
PRIV={'2233':'023','2563':'092','2656':'036','2062':'047','2538':'085','2629':'087'}
def link(a,z):return LINK+f'#L{a}-L{z}'
def refs(b,c,v):
    cat={r['编号']:r for r in read(c/'catalog.csv')};s=norm(b.decode())
    for k in REFS+(list(PRIV)if v else[]):
        if k in REFS:f=c/'text'/k/'manuscript.txt'
        else:f=v/'cloud'/PRIV[k]/k/'02 整理正文.txt'
        z=f.read_bytes();r=cat[k]
        assert sha(z)==r['存本SHA256'],k
        y=norm(z.decode('utf-8-sig'));i,j,m=longest(s,y)
        yield [CHILD,k,r['作品'],r['署名'],sha(z),len(y),i,j,m,sha(s[i:i+m].encode())]
def pack(edition,c):
    ann={int(r['顺序']):r for r in read(c/'annex-023.csv')if r['编号']==K}
    raw=restore(edition)
    for j in [3,4,9,10]:
        r=ann[j];idx=j-3;z=edition[idx]if idx<2 else None
        if z:assert r['SHA256']==sha(raw[idx])and r['来源']==url(idx+1)
        yield [K,j,CHILD if z else '',r['分件名'],r['非空白字符'],r['SHA256'],sha(z)if z else'',[1,16][idx]if z else'',[15,61][idx]if z else'',['第一题原件','第二题前置换行，末笔记校单引方向'][idx]if z else'原说明另存，不入正文',r['来源']]
def cross():
    for j in range(1,62,2):
        if j==17:yield j,514,463,0,0
        else:
            if j<=15:i,a,p=j+497,j+1591,5069106
            elif j<=35:i,a,p=j+497,j+1673,5071890
            elif j<=47:i,a,p=j+499,j+1789,5075209
            else:i,a,p=j+501,j+1837,5078595
            yield j,i,i-51,a,p
def lines(edition):
    b=b''.join(edition);z=b'\n'.join(restore(edition));old=z.splitlines(keepends=True);new=b.splitlines(keepends=True)
    notes={1:'第一题，原楼题头',3:'安顿于南京故宫',5:'以死、几乎原字保留',7:'的的保留',9:'原作白银XXX万两，实数未知',11:'不能不能照原字',13:'密约消息传出',15:'郭逸发问，下一题续答',17:'第二题名取自旧页，北朝另见1610行作者预告',19:'承前问答',29:'提议见林深河',35:'原省略号，原楼随后询问另列',37:'叙述深河及许可职掌',39:'夜捕',47:'原省略号，更新说明另列',49:'的的照旧',55:'宣布借款及处置结果',59:'士子笔记转述借银千万，第29位校后单引，不据此改第9行',61:'保留笔记附注及原字居信'}
    for j,i,y,a,pid in cross():
        u,v=old[j-1],new[j-1]
        assert (u!=v)==(j==59)
        yield [CHILD,j,1 if j<=15 else 2,i,y,pid or '',a or '',count(v),sha(u),sha(v),notes.get(j,''),link(i,i),northurl(a,a)if a else northurl(1610,1610)]
def pagecheck(o,edition):
    z=subprocess.check_output(['git','-C',o,'show',REV+':data/wikitext/南明黄昏.txt'])
    assert sha(z)=='b2a98a1321a697848d20f139c3025baf35bf97e4a63e7266995182b445c167bf'
    l=['']+z.decode().splitlines()
    assert AUTHOR in l[7]and '522458'in l[9]and '南京故宫后廷'in l[498]and l[514]=='===长刀之夜==='
    a=[l[i].replace('[[' ,'').replace(']]','').strip('=').strip("'")for i in range(498,563,2)if i not in (534,548)]
    assert ('\n\n'.join(a)+'\n').encode()==b'\n'.join(restore(edition))
def threadcheck(t,editions):
    n=['']+subprocess.check_output(['git','-C',t,'show',NR+':content/beichao/522458.md']).decode().splitlines()
    a=[i for i,v in enumerate(n)if ' 于 'in v and '发表了：'in v]
    assert len(a)==219 and '先是善后大借款'in n[1610]and '长刀之夜'in n[1610] and '秋赋案'in n[2558]
    for no,pid,by,start,end,note in POSTS:assert a[no-1]==by and n[by].startswith(AUTHOR+' 于 ')
    z=['']+b'\n'.join(restore(editions)).decode().splitlines()
    for j,i,y,h,pid in cross():
        if h:assert n[h].strip()==z[j]
    return n,a
def postdata(thread,n,a):
    import gzip
    with gzip.open(thread)as fd:
        g=next(z for y in fd if b'522458'in y for z in [json.loads(y)]if str(z['tid'])=='522458')
    items=g['posts'];assert len(items)==len(a)and all(p['post_time']in n[i]for p,i in zip(items,a))
    for no,pid,by,start,end,note in POSTS:
        r=items[no-1];assert r['uid']==g['author']==4454 and r['pid']==pid
        h=re.sub(r'(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',r['content'])
        x=[y.strip()for y in html.unescape(re.sub(r'<[^>]*>','',h)).splitlines()if y.strip()]
        assert x==[n[i].strip()for i in range(start,end+1,2)]
        yield [CHILD,522458,no,pid,AUTHOR,r['post_time'],by,start,end,sha(r['content'].encode()),note,northurl(by,end)]
def verify(v,p,o=None,d=None,all_files=False,north=None,thread=None):
    if not __debug__:raise SystemExit('请启用断言')
    if str(v)=='-':v=None
    if str(o)=='-':o=None
    if str(d)=='-':d=None
    if not v and all_files:raise ValueError('全库模式需私存库')
    if thread and not north:raise ValueError('原楼校验需提供北朝快照')
    c=p/'sources/cloud'
    def grab(n,fp):return read(ROOT/f'loan-{n}-333.csv',fp)
    rec=grab('lines','5610b3309df274a9e16481aec49bd43dbb10f91ae5505e24ae556f0637b482b3')
    parts=grab('parts','03797f813c1ce0749bf072be7c4d00f6a491dad1aee93448288d4b178d77ee3f')
    posts=grab('posts','9fb98c5191dbe69275750494c303f9a7fd69f01707751143134c1cf3baed6b4c')
    comp=grab('project','45912e5d006aa34368c044804e63bfcba3ad596614464c4b47197b6d7e5be933')
    def subset(f,k=CHILD):return [r for r in read(f)if r['编号']==k]
    def one(f,k=CHILD):
        z,=subset(f,k);return z
    prod={z['编号']:z for z in read(p/'production/list.csv')}
    assert one(c/'catalog.csv',K)['存本SHA256']==MOTHER and prod[K]['版本指纹']==MOTHER[:12]
    assert all(prod[k]['已生成音频']=='是' for k in ('2413','2626','2390'))
    if d:
        dst=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
        table=read(d/'目录.csv');meta=[one(d/'来源与校记.csv')]
    else:
        root=c/'text'/CHILD;dst=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        table=subset(c/'chapters-333.csv');meta=[one(c/f)for f in ('ready.csv','catalog.csv')]
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==SRC
        assert prod[CHILD]['版本指纹']==H[:12]and prod[CHILD]['作品']==BOOK
    assert all(r['署名']==AUTHOR and r['作品']==BOOK and r['存本SHA256']==H and r['来源']==SRC for r in meta)
    assert sorted(z.name for z in dst.glob('*.txt'))==['001.txt','002.txt']
    ed=[f.read_bytes()for f in sorted(dst.glob('*.txt'))]
    orig=restore(ed)
    assert b==b''.join(ed)and sha(b)==H and count(b)==2086 and sha(b'\n'.join(orig))==BASE and edition(orig)==ed
    same(list(directory(ed)),table);same(list(pack(ed,c)),parts);same(list(lines(ed)),rec)
    t=b.decode();s=norm(t);x=['']+t.splitlines()
    assert len(s)==1883 and len(x)==62 and len(rec)==31 and len(x[1::2])==31
    assert x[1]=='南京故宫后廷'and not x[16]and x[17]=='长刀之夜'
    assert '白银XXX万两'in x[9]and t.count('X')==3 and x[59][28]=='’'
    assert t.count('“')==t.count('”')==13 and t.count('‘')==t.count('’')==1
    assert all(z.count(a)==z.count(e)for z in x for a,e in ('“”','‘’','（）','《》'))
    assert not re.search('[□*�]|[x×]{2,}|唱|歌|待续|未完|见图',t)
    same(list(refs(b,c,v)),comp if v else comp[:len(REFS)])
    assert len(comp)==18 and max(int(r['最长连续同文'])for r in comp)==10
    if o:pagecheck(o,ed)
    if north:
        n,a=threadcheck(north,ed)
        y=['']+subprocess.check_output(['git','-C',north,'show',NR+':content/beichao/5448.md']).decode().splitlines()
        assert y[5678].startswith(AUTHOR+' 于 2014-1-16 15:31:10') and norm(y[5680]+y[5682])==norm(x[59]+x[61])
        if thread:
            import gzip
            same(list(postdata(thread,n,a)),posts)
            with gzip.open(thread)as fd:
                g=next(z for u in fd if b'5448'in u for z in [json.loads(u)]if str(z['tid'])=='5448')
            r=g['posts'][494]
            assert r['pid']==5078611 and r['uid']==4454 and r['post_time'] in y[5678]
            assert sha(r['content'].encode())=='b88c6ff08654af54e62d06523f2665036e51748bd56e0cc466f46d06f28424cf'
            assert norm(re.sub('<[^>]*>','',html.unescape(r['content'])))==norm(x[59]+x[61])
    if v:
        assert old(v)==orig
        lib=v/'library/临高启明同人底稿总集'
        r,=[r for r in read(lib/'底稿索引.csv')if r['卷号']==K]
        z=(lib/r['文件']).read_bytes()
        assert sha(z)==r['SHA256']=='2a7b49361ccb89923d342291fac5bd064140a1ee8f09a7540c9f76f009cf0505'
        y=['']+z.decode().splitlines()
        assert ('\n\n'.join(y[i]for i in range(447,512,2)if i not in [483,497])+'\n').encode()==b'\n'.join(orig)
        for j,i in [(9,483),(10,497)]:
            assert y[i]==(v/f'cloud/023/2233/附录/{j:03}.txt').read_text().strip()
        for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            r=norm((v/'records/audio'/f).read_text())
            assert not any(norm(y) in r for y in ('南明黄昏','善后大借款','明澳南京密约','南京故宫后廷','南京故宫后庭','长刀之夜','真红骑士')),f
        if all_files:
            hits,stats=project(b,v,CHILD)
            assert [(q[1],q[4:9])for q in hits]==[('2233',[0,13022,1178,1,33])]
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    print(CHILD,'2086字两件，023两附录及31行指纹通过。',len(comp)if v else len(REFS),'组核合','旧页核合'if o else'','北朝核合'if north else'','发文号核合'if thread else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(description='私库 补遗库 [原库 [暂存分书目录]]，纯公库用 - .')
    for n in ['private','public']:a.add_argument(n,type=Path)
    for n in ['original','stage']:a.add_argument(n,nargs='?',type=Path)
    for n in ['north','thread']:a.add_argument('--'+n,type=Path)
    a.add_argument('--all',action='store_true')
    q=a.parse_args()
    verify(q.private,q.public,q.original,q.stage,q.all,q.north,q.thread)
