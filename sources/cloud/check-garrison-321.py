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
K='S0092';CHILD='S0092-01';AUTHOR='波尔布特'
BOOK='江南剿髡奇闻录·武备废弛与奇葩的京营各部（前两节）'
BASE='https://lgqmonline.top/thread-21584-1-1.html#pid'
PID=[532640750,532640789,532640750,532640750]
def url(i):return BASE+str(PID[i-1])
ORIG=H='0f03a090de5f353c6aeb38e515e47c0fa69989c0ceea7fef063d008cc6a1ca7a'
NAMES=['第一节 武备废弛','第二节 奇葩的京营各部','前言和作者说明','第一节 武备废弛 · 注']
def sources(p):
    src=[r for r in read(p/'sources/continued-parts.csv')if r['编号']==K]
    assert len(src)==4
    for i,r in enumerate(src):
        assert r['署名']==AUTHOR and r['分件']==NAMES[i] and r['原帖位置']==url(i+1)
        assert r['发文号']==str(PID[i])and r['楼层']==('12'if i==1 else'1')
    return src
def archive(v):
    return v/'library/临高启明同人官坛续收'
def old(v,p):
    d=archive(v)/'分书/S0092 江南剿髡奇闻录'
    files=[f.read_bytes()for sub in ['分件','附录']for f in sorted((d/sub).glob('*.txt'))]
    for b,r in zip(files,sources(p),strict=True):
        assert sha(b)==r['整理后 SHA256']and count(b)==int(r['整理后非空白字符'])
    assert b'\n'.join(files[:2])==(d/'02 校读正文.txt').read_bytes() and sha(b'\n'.join(files[:2]))==ORIG
    return files
def edition(orig):
    return [orig[0],b'\n'+orig[1]]
def restore(pieces):
    assert pieces[1].startswith(b'\n')
    return [pieces[0],pieces[1][1:]]
def directory(pieces):
    for j,b in enumerate(pieces):
        yield [CHILD,j+1,NAMES[j],[1,100][j],[99,191][j],count(b),sha(b),url(j+1)]
REFS='2553 2832 S0264 S0588 2764 S0654 2158 2812 2531 2747 S0668 S0837 2757 2390 2390-01 S0049-39 S0012 S0010 2393 2926'.split()
PRIV={'S0049':'013','S0228':'043','S0858':'144','S0813':'051','2636':'087','S0733-01':'152','2846':'补收','S0653':'续收','S0013':'三辑','S0063':'续收','S0194':'续收'}
def refs(s,p,v):
    c=p/'sources/cloud';cat={r['编号']:r for r in read(c/'catalog.csv')}
    def row(num,name,author,b):
        y=norm(b.decode('utf-8-sig'));a,j,m=longest(s,y)
        return [CHILD,num,name,author,sha(b),len(y),a,j,m,sha(s[a:a+m].encode())]
    for num in REFS+(list(PRIV)if v else[]):
        if num in REFS:f=c/'text'/num/'manuscript.txt'
        elif PRIV[num].isdigit():f=v/'cloud'/PRIV[num]/num/'02 整理正文.txt'
        else:f,=(v/'library'/('临高启明同人官坛'+PRIV[num])/'分书').glob(num+' */02 校读正文.txt')
        b=f.read_bytes()
        assert sha(b)==cat[num]['存本SHA256'],num
        yield row(num,cat[num]['作品'],cat[num]['署名'],b)
    if v:
        lib=v/'library/临高启明同人底稿总集'
        for r in read(lib/'底稿索引.csv'):
            if r['卷号']!='2001'or r['分类']!='正文':continue
            b=(lib/r['文件']).read_bytes()
            assert sha(b)==r['SHA256']
            yield row('2001-'+r['原序'],'江南烽火·'+r['篇名'],r['作者'],b)
def postdata(p):
    items=['首节正文，含注一标记','第二节连读，保留末行省略号','首发、系列规划、背景来源及作者说明','注一释大司马，对应正文75行']
    for j,r in enumerate(sources(p)):
        yield [K,CHILD if j<2 else '',AUTHOR,r['分区'],r['顺序'],r['分件'],r['楼层'],PID[j],r['日期'],[1,101][j]if j<2 else'',[99,191][j]if j<2 else'',r['整理后非空白字符'],r['整理后 SHA256'],items[j],r['原帖位置']]
def lines(parts):
    remarks={1:'第一节原题',3:'叙事起点，崇祯十一年四月',17:'转入南京京营',41:'清点军额',47:'作者引史书，随叙事留读',65:'回府议兵',75:'注一见续收原注，释大司马',99:'众幕僚无策',101:'第二节原题，中间双空格照留',103:'承接上节，商议如何回复',119:'奏折的后世争议',127:'奏折送出，再整顿现有兵马',131:'检阅步兵',145:'检阅骑兵',157:'检阅水师',171:'神机营',187:'试放十炮八门炸裂，十靶无损',189:'张国维昏厥',191:'原有段末省略号，非系列完结标记'}
    for j,t in enumerate(parts):
        for i,u in enumerate(t.splitlines(keepends=True),1):
            if not count(u):continue
            m=[0,100][j]+i
            yield [CHILD,PID[j],j+1,i,m,count(u),sha(u),remarks.get(m,'转场'if u.decode().strip()=='……'else''),url(j+1)]
def logs(v):
    logs=[r for r in read(archive(v)/'逐件核验.csv')if r['编号']==K]
    assert len(logs)==4
    for r in logs:
        yield [K,r['分区'],r['楼层'],r['发文号'],r['分件 SHA-256'],r['帖子内容区 SHA-256'],r['原帖页面 SHA-256'],r['原楼图片标签数']]
def notice(p):
    x=[r for r in read(p/'sources/collection-11-parts.csv')if r['编号']=='S0417']
    assert len(x)==2
    for i,r in enumerate(x):
        assert r['署名']=='lin_elf'and r['发文号']==['532450616','532450632'][i]
        yield [r['编号'],r['分区'],r['署名'],r['楼层'],r['发文号'],r['非空白字符'],r['分件 SHA-256'],r['阅读地址'],['虚构院讯，叙事完整，涉及学生私密病情和性暗示，篇中年龄未明确，单列风险复核，暂不转公','另一则举例，非本篇后续'][i]]
def verify(v,p,o=None,d=None,all_files=False):
    if not __debug__:raise SystemExit('请启用断言')
    if str(v)=='-':v=None
    if str(d)=='-':d=None
    if not v and all_files:raise ValueError('全库需私库')
    c=p/'sources/cloud'
    def grab(n,fp):return read(ROOT/f'garrison-{n}-321.csv',fp)
    records=grab('lines','b846d89d07d67f699e7b65c3a789b9c147a2d394f45fac65cca9c86da5f2c6fb')
    chapters=grab('parts','4700c90c2f3db77a4fec6eb51bdd15d8b481582ab9e3a77872c5f87f2ffd2844')
    posts=grab('posts','381eda5574ae74843908d23a986b332f5b7502be079e2d0c12bcd40264478e6a')
    comp=grab('project','ba0eab12619fe1de3945b53e49363b2cf2f11f54bd8742311dd85fc0dfadbf6c')
    sep=grab('separate','9c7ba2d5bd1bf70994b9fa06c37e80a39d83095f8cfb18f5b94328069ad49745')
    def subset(f,k=CHILD):return [r for r in read(f)if r['编号']==k]
    def one(f,k=CHILD):
        z,=subset(f,k);return z
    prod={z['编号']:z for z in read(p/'production/list.csv')}
    for q in ['2001','1001','2014','2390','S0837','2764','S0654','2531']:
        assert prod[q]['已生成音频']in (('是','部分')if q=='2014'else('是',))
    assert one(c/'catalog.csv',K)['存本SHA256']==ORIG and prod[K]['版本指纹']==H[:12]
    same(list(postdata(p)),chapters);same(list(notice(p)),sep)
    assert len(set(r['原页SHA256']for r in posts))==1
    assert [r['分件SHA256']for r in posts]==[r['原件SHA256']for r in chapters]
    assert [r['原楼图片标签数']for r in posts]==['3','2','3','3']
    assert sep[0]['分件SHA256']==one(c/'catalog.csv','S0417')['存本SHA256']
    if d:
        dst=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
        table=read(d/'目录.csv');meta=[one(d/'来源与校记.csv')]
    else:
        root=c/'text'/CHILD;dst=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        table=subset(c/'chapters-321.csv');meta=[one(c/f)for f in ('ready.csv','catalog.csv')]
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==url(1)
        assert prod[CHILD]['版本指纹']==H[:12]and prod[CHILD]['作品']==BOOK
    assert all(r['署名']==AUTHOR and r['作品']==BOOK and r['存本SHA256']==H and r['来源']==url(1)for r in meta)
    assert sorted(z.name for z in dst.glob('*.txt'))==['001.txt','002.txt']
    pieces=[f.read_bytes()for f in sorted(dst.glob('*.txt'))]
    assert b==b''.join(pieces)and sha(b)==H and count(b)==6559
    same(list(directory(pieces)),table)
    prior=restore(pieces)
    assert b'\n'.join(prior)==b and edition(prior)==pieces
    assert [sha(t)for t in prior]==[r['原件SHA256']for r in chapters[:2]]
    same(list(lines(prior)),records)
    text=b.decode();x=['']+text.splitlines()
    assert len(x)==192 and len(records)==96 and x[1]==NAMES[0]and not x[100]and x[101]==NAMES[1].replace(' ','  ')
    assert [i for i,z in enumerate(x)if z=='……']==[15,125,143,155,169,191]
    assert len({z for z in x if z})==91 and text.count('“')==text.count('”')==32
    assert '大司马（注1）'in x[75] and '张国维'in x[17] and '这仗'in x[99]and '这仗'in x[103]
    assert '八门'in x[187]and '完好无损'in x[187]and '人事不知'in x[189]
    assert not re.search('[□*�]|[Xx×]{2,}|唱|歌|待续|未完|附图|上图|下图|见图',text)
    for z in x:
        for a,e in ('“”','（）','《》'):assert z.count(a)==z.count(e)
    s=norm(text);assert len(s)==5893
    same(list(refs(s,p,v)),comp if v else comp[:len(REFS)])
    assert len(comp)==50 and max(int(r['最长连续同文'])for r in comp)==10
    if v:
        fs=old(v,p);assert fs[:2]==prior
        same(list(logs(v)),posts)
        z=fs[2].decode().splitlines()
        assert len(z)==29 and '穿越科普馆'in z[2]and '江南烽火'in z[8]and '黑色幽默'in z[10] and '奴变'in z[12]
        assert len(fs[3].splitlines())==1 and '大司马'in fs[3].decode()
        co=subset(archive(v)/'分章与出处.csv',K)
        assert [(r['合订稿起行'],r['合订稿末行'])for r in co]==[('1','99'),('101','191')]
        oldrows=subset(v/'library/临高启明同人官坛十一辑/分件行号.csv','S0417')
        assert [r['分件 SHA-256']for r in oldrows]==[r['分件SHA256']for r in sep]
        rec=v/'records/audio'
        vids=read(rec/'逐集视频.csv')
        for k,n in [('2001',38),('1001',141),('2014',139)]:
            assert sum(r['卷号']==k for r in vids)==n
        for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            r=(rec/f).read_text()
            assert not any(y in r for y in '江南剿髡 江南剿髨 武备废弛 奇葩的京营各部 南京点兵 京营各部 532640750 532640789'.split()),f
        if all_files:
            hits,stats=project(b,v,CHILD)
            assert not hits and sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    print('S0092-01 6559字两件。匹配母稿及96行、附注和原题。',len(comp)if v else len(REFS),'组核合','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(description='私库 补遗库 [兼容位 [暂存分书目录]]，纯公库用 - .')
    for n in ['private','public']:a.add_argument(n,type=Path)
    for n in ['original','stage']:a.add_argument(n,nargs='?',type=Path)
    a.add_argument('--all',action='store_true')
    q=a.parse_args()
    verify(q.private,q.public,q.original,q.stage,q.all)
