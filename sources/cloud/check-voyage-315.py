import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
K='S0161';CHILD='S0161-01';AUTHOR='ngguls';BOOK='宋末航海遗事录、大宋嗣君改制诏（拟史双篇）'
BASE='https://lgqmonline.top/thread-20555-1-1.html#pid'
PID=[532618652,532618653,532618661,532618652,532618674,532618782,532624983]
def url(i):return BASE+str(PID[i-1])
ORIG='723309e6c617f79a7975919d6b5112ef90b83572e16bd031890b774abeab9822'
NAMES=['【宋末航海遗事录】','【大宋嗣君改制诏】','《南溟浮槎录·王叟航海志》','生成及修改说明','人物原型讨论','人物设想','补记']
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
def sources(p):
    src=[r for r in read(p/'sources/collection-13-parts.csv') if r['编号']==K]
    assert len(src)==7
    for j,r in enumerate(src):
        assert r['分件署名']==AUTHOR and r['分件名']==NAMES[j] and r['阅读地址']==url(j+1)
        assert r['发文号或旧稿定位']==str(PID[j])
    return src
def old(v,p):
    d=v/'library/临高启明同人官坛十三辑/分书/S0161 宋末航海遗事录等'
    files=[f.read_bytes() for sub in ['分件','附录']for f in sorted((d/sub).glob('*.txt'))]
    for b,r in zip(files,sources(p),strict=True):
        assert sha(b)==r['分件 SHA-256']and count(b)==int(r['非空白字符'])
    assert b'\n'.join(files[:3])==(d/'02 校读正文.txt').read_bytes()and sha(b'\n'.join(files[:3]))==ORIG
    assert 'deepseek'in files[3].decode().casefold()and '修饰改正'in files[3].decode()
    return files
def edition(old):
    a,b=old[:2];t=a.decode().splitlines(keepends=True)
    assert len(t)==17 and t[12].count('"')%2==1 and t[12][116:119]=='仲父"'
    assert '"亚父"'in t[12]and '"叔父"'in t[12]
    t[12]=t[12][:116]+'"'+t[12][116:]
    return [''.join(t).encode(),b'\n'+b]
def restore(pieces):
    a,b=pieces;t=a.decode().splitlines(keepends=True)
    assert t[12][116:120]=='"仲父"'and b.startswith(b'\n')
    t[12]=t[12][:116]+t[12][117:]
    return [''.join(t).encode(),b[1:]]
def directory(pieces):
    for j,b in enumerate(pieces):
        yield [CHILD,j+1,NAMES[j],[1,18][j],[17,41][j],count(b),sha(b),url(j+1)]
H='7e49cd94c498ef49f97b8ad0c6335f08055d4160200fe9702bedf7a97dd97648'
PRE='7562bcf3a313150a4363596ef1fb6259199e363e44ed8bfc290a5294eed78980'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
REFS='2910 2913 2920 2921 2578 2592 S0067 S0100 S0282 S0827 S0829 2662 S0038'.split()
def refs(k,s,p,v):
    c=p/'sources/cloud';cat={r['编号']:r for r in read(c/'catalog.csv')}
    def row(num,name,author,b):
        y=norm(b.decode('utf-8-sig'));a,j,m=longest(s,y)
        return [k,num,name,author,sha(b),len(y),a,j,m,sha(s[a:a+m].encode())]
    for num in REFS:
        b=(c/'text'/num/'manuscript.txt').read_bytes()
        assert sha(b)==cat[num]['存本SHA256']
        yield row(num,cat[num]['作品'],cat[num]['署名'],b)
    if v:
        lib=v/'library/临高启明同人底稿总集';rec=v/'records/audio'
        archive=read(lib/'底稿索引.csv')
        un=read(rec/'底稿对照.csv')
        for r in archive:
            if r['卷号']!='2014'or '澳洲考之'not in r['篇名']or r['分类']=='同文索引':continue
            b=(lib/r['文件']).read_bytes()
            assert sha(b)==r['SHA256']and any(q['SHA256']==sha(b)and q['卷号']=='2014'for q in un)
            if r['分类']=='正文':
                ep,=[q for q in read(rec/'逐集视频.csv')if q['卷号']=='2014'and q['分P']==r['原序']]
                assert r['篇名']in ep['标题']
            yield row('2014-'+(r['原序']or'备选'),r['篇名'],r['作者'],b)
def lines(edition,initial):
    comments={1:'史录原题，作者生成说明另存',3:'崖山后携幼主远航',13:'第117列补半角起引。同句三称谓并列，以亚父、叔父及仲父末引为据',15:'先碎椅，后颁诏，改姓设院',17:'史臣论收束',19:'第二篇原题，回叙同一改制',25:'继文嗣',37:'文日丙为文内署名，原字照存',39:'后接叙事，附记随读',41:'附记先颁诏后碎椅，保留两种叙次'}
    for j,(a,b)in enumerate(zip(initial,edition,strict=True)):
        for i,(x,y)in enumerate(zip(a.splitlines(keepends=True),b[j:].splitlines(keepends=True),strict=True),1):
            if not count(x):continue
            at=[0,18][j]+i
            assert (x!=y)==(at==13)
            yield [CHILD,PID[j],j+1,i,at,count(x),count(y),sha(x),sha(y),comments.get(at,''),url(j+1)]
def postdata(p):
    labels=['史录全文，史臣论收束','改制诏及附记，独立题署','王叟第一人称并叙，未选，含引唱','首篇DeepSeek生成后修订声明，保留','讨论原型','作者对人物的设想','引《髡事指录》支持文氏设定，非第三篇续文']
    for j,r in enumerate(sources(p)):
        yield [K,CHILD if j<2 else '',AUTHOR,r['分区'],r['顺序'],r['分件名'],r['楼层或旧稿行'],PID[j],r['日期'],[1,19,43][j]if j<3 else'',[17,41,159][j]if j<3 else'',r['非空白字符'],r['分件 SHA-256'],labels[j],r['阅读地址']]
def positions(f):
    # 日记仅核位置和旧行指纹，不拆录引唱文字
    ls=f[2].splitlines(keepends=True)
    assert len(ls)==117 and [j for j,b in enumerate(ls,1)if '唱'in b.decode()]==[15,109]
    for j in [15,109]:
        b=ls[j-1];a=b.decode()
        yield [K,3,PID[2],j,j+42,a.index('唱')+1,count(b),sha(b),'含引唱，原行仅存母稿，未录入选本',url(3)]
def compare2014(o):
    b=subprocess.check_output(['git','-C',o,'show',REV+':data/wikitext/髡事指录.txt'])
    ls=b.decode().splitlines()
    assert sha(('\n'.join(ls[126:129]).strip()+'\n').encode())=='69902fa670ac36e964a8795fef31c336576c3c7be082c56e30622d81c849ebcd'
def verify(v,p,o=None,d=None,all_files=False):
    if not __debug__:raise SystemExit('请勿使用 -O')
    if str(v)=='-':v=None
    if str(o)=='-':o=None
    if str(d)=='-':d=None
    if not v and all_files:raise ValueError('全库需私库')
    c=p/'sources/cloud'
    def grab(n,fp):return read(ROOT/f'voyage-{n}-315.csv',fp)
    records=grab('lines','fbe1b7d6ef7be407e3b773d29f1b76d5839fdef480f43a75b8bc422e762fe9ae')
    chapters=grab('parts','762500eb6efdd698a122222b62e0e52332a02570cd880a5a9f05b74d368fba3b')
    pos=grab('positions','4a687d6ce9ec03e47e9abad21b203a2494de6a195ececa090be9fba32ba95869')
    comp=grab('project','29bef28b4d5084abcdd741d5034f213676d2d54f3ca4eb6d74fd1345d92f1448')
    def subset(f,k=CHILD):return [r for r in read(f)if r['编号']==k]
    def one(f,k=CHILD):
        x,=subset(f,k);return x
    prod={r['编号']:r for r in read(p/'production/list.csv')}
    assert prod['2014']['已生成音频']in ('部分','是') and all(prod[q]['已生成音频']=='是'for q in ['2910','2920'])
    assert one(c/'catalog.csv',K)['存本SHA256']==ORIG
    same(postdata(p),chapters)
    if d:
        dst=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
        table=read(d/'目录.csv');meta=[one(d/'来源与校记.csv')]
    else:
        root=c/'text'/CHILD;dst=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        table=subset(c/'chapters-315.csv')
        meta=[one(c/f)for f in ('ready.csv','catalog.csv')]
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==url(1)
        assert prod[CHILD]['版本指纹']==H[:12]
    assert all(r['署名']==AUTHOR and r['作品']==BOOK and r['存本SHA256']==H and r['来源']==url(1) and 'deepseek'in r['复核说明'].casefold()for r in meta)
    pieces=[f.read_bytes()for f in sorted(dst.glob('*.txt'))]
    assert len(pieces)==2 and b==b''.join(pieces)and sha(b)==H and count(b)==1998
    same(directory(pieces),table)
    prior=restore(pieces)
    assert sha(b'\n'.join(prior))==PRE and edition(prior)==pieces
    assert [sha(t)for t in prior]==[r['原件SHA256']for r in chapters[:2]]
    same(lines(pieces,prior),records)
    text=b.decode();u=['']+text.splitlines()
    assert len(u)==42 and u[15].index('龙椅')<u[15].index('颁诏') and '史臣曰'in u[17]
    assert u[37].startswith('元老文日丙')and u[39]=='【附记】'and u[41].index('诏书既颁')<u[41].index('龙椅')
    assert len(set(x for x in u if x))==len(records)==21
    assert not re.search('[□*�]|[Xx×]{2,}|唱|歌|待续|未完',text)
    for a in u:
        assert a.count('"')%2==0
        for x,y in ('“”','【】','（）','《》'):assert a.count(x)==a.count(y)
    s=norm(text);assert len(s)==1642 and s==norm(b'\n'.join(prior).decode())
    same(refs(CHILD,s,p,v),comp if v else comp[:len(REFS)])
    assert len(comp)==16 and max(int(r['最长连续同文'])for r in comp)==4
    if o:compare2014(o)
    if v:
        fs=old(v,p);assert fs[:2]==prior
        same(positions(fs),pos)
        lib=v/'library/临高启明同人底稿总集'
        rows=subset(v/'library/临高启明同人官坛十三辑/分件行号.csv',K)
        assert len(rows)==7 and all(r['来源页图片标签数']=='0'for r in rows)
        assert [(r['连续稿起行'],r['连续稿末行'])for r in rows[:3]]==[('1','17'),('19','41'),('43','159')]
        z,=[r for r in read(lib/'底稿索引.csv') if r['卷号']=='2014' and r['篇名']=='澳洲考之二']
        assert longest(norm(fs[-1].decode()),norm((lib/z['文件']).read_text()))[2]==47
        rec=v/'records/audio'
        r,=[r for r in read(rec/'底稿对照.csv')if r['卷号']=='2014'and r['标题']=='澳洲考之一']
        assert r['SHA256']=='df34617c0992b0ca35a6cca3156cab81d9cd074e6b35d5a830f0ce85f5f7e5a4'
        for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            r=(rec/f).read_text()
            assert not any(k in r for k in '宋末航海遗事录 大宋嗣君改制诏 南溟浮槎录 王叟航海志 532618652 532618653 ngguls 文日丙'.split()),f
        if all_files:
            hits,stats=project(b,v,CHILD)
            assert not hits and sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    print('S0161-01 1998字，两件分读，校一引号，已核', '十三辑原档与项目记录'if v else'公开选本','旧卷2014'if o else'', '旧总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(description='私库 补遗库 [原书库 [暂存分书目录]]，纯公库用 - .')
    for n in ['private','public']:a.add_argument(n,type=Path)
    for n in ['original','stage']:a.add_argument(n,nargs='?',type=Path)
    a.add_argument('--all',action='store_true')
    q=a.parse_args()
    verify(q.private,q.public,q.original,q.stage,q.all)
