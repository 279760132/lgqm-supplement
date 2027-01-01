import csv,html,re,hashlib,json,gzip,unicodedata,subprocess
from pathlib import Path
K='S0740';CHILD='S0740-27';AUTHOR='晚到的约瑟';PID=12719468
NAME='神灯计划番外篇一·那年花开·谁的画像'
REPO='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
BASE=f'https://github.com/lzjluzijie/beichao/blob/{REPO}/content/beichao/767321.md'
LOCATION=BASE+'#L2726-L2728'
H='3b3009628e48a7296462db586cb958adb98a6ff64f41c1af58888f947622ae99'
M='062d0d65c5c99f05f2440de3a87dc37b194c97e01b08877f2c88367b496fa8ff'
OLD='eff626a4b44173351b020fe3ed7608fc35abc905d375287372821e9b9c2b5747'
RAW='33abf1c30053ddf3a57661e1d3361a9ffdf6cc38748c5414fae01d8b8dcf8ef8'
POST='e17c780da59a3a3292152e2aab4629f786032aa11eed92271156a12f6bd88342'
ANN='d3ee9289056b89aace176e52d227728a4b11244bd495cc3d22d0235330d9c5e3'
def compact(x):return ''.join(x.split())
def avail(raw,b,ann):
    assert sha(raw)==RAW and sha(ann)==ANN
    assert compact(raw.decode().removeprefix('**').replace('**','',1))==compact((b+ann).decode())
    assert '@lzy0702'in ann.decode()and 'grade2/galvano.html'in ann.decode()
def rebuild(private):
    d=private/'cloud/005'/K
    data=(d/'02 整理正文.txt').read_bytes()
    assert sha(data)==OLD
    s=(d/'分章/027.txt').read_bytes()
    assert s==b''.join(data.splitlines(keepends=True)[2486:2565])and sha(s)==H
    avail((d/'原段/027.md').read_bytes(),s,(d/'附录/027 原注及链接.txt').read_bytes())
    return [s]
def directory(pieces):
    b,=pieces
    yield [CHILD,1,'谁的画像',1,79,count(b),sha(b),LOCATION]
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
STAMP='2018-12-24 09:52:00'
ORIG='7ae6e8ff6de027bf9b2915798659e221a56519062784d8a443791d4a140f2f0e'
AUDIO='62fcdbf857298f919147ff441e2261cc94c3332e6e0b3f5ccc79e9ebe9fc9c4b'
URL='https://www.bb.ustc.edu.cn/jpkc/guojia/dxwlsy/kj/part2/grade2/galvano.html'
PUBLIC='S0740-11 S0359 S0737 2496 2034 2688 2716 S0152 S0225'.split()
PRIVATE={'S0601':'055','S0738':'079','S0739':'005','S0672':'005','S0838':'081','S0842':'083','S0748':'033'}
def refs(s,p,v):
    c=p/'sources/cloud';cat={r['编号']:r for r in read(c/'catalog.csv')}
    for k in PUBLIC+(list(PRIVATE)if v else[]):
        path=(v/f'cloud/{PRIVATE[k]}/{k}/02 整理正文.txt')if k in PRIVATE else(c/'text'/k/'manuscript.txt')
        b=path.read_bytes();r=cat[k]
        assert sha(b)==r['存本SHA256']
        y=norm(b.decode('utf-8-sig'));a,j,m=longest(s,y)
        yield [CHILD,k,r['作品'],r['署名'],sha(b),len(y),a,j,m,sha(s[a:a+m].encode())]
    if v:
        lib=v/'library/临高启明同人底稿总集'
        r,=[r for r in read(lib/'底稿索引.csv') if r['卷号']=='2018'and r['原序']=='6' and r['SHA256']==AUDIO]
        b=(lib/r['文件']).read_bytes()
        assert sha(b)==AUDIO and '画像'in r['篇名']
        y=norm(b.decode('utf-8-sig'));a,j,m=longest(s,y)
        yield [CHILD,'2018/6','青澳往事·'+r['篇名'],'姜淑影',sha(b),len(y),a,j,m,sha(s[a:a+m].encode())]
def lines(b):
    notes={1:'原题',3:'许芹探病',13:'画像引起交谈',23:'内外引号同形，保留',37:'某某照原文',47:'单位照原式',49:'精度上／上个台阶，原字保留',51:'驱动／动圈',55:'犹豫语气，保留原式',65:'同一人续说至67行',67:'量级核原发，读法见校记',77:'转回病房',79:'回扣画像，鸣谢及外链另存'}
    lo=1
    for j,t in enumerate(b.splitlines(keepends=True),1):
        if not count(t):continue
        hi=lo+count(t)-1
        yield [CHILD,PID,j,j+2486,2728,lo,hi,count(t),sha(t),notes.get(j,''),LOCATION]
        lo=hi+1
    assert lo==3581
def postrow():
    return [CHILD,AUTHOR,PID,STAMP,'767321',2726,2728,POST,RAW,K,27,2487,2565,ORIG,H,'027 原注及链接.txt',ANN,'热电偶测定方案鸣谢lzy0702，检流计实验参见原链',URL,LOCATION]
ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,north=None,threads=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    records=read(ROOT/'portrait-lines-300.csv','9d26129a5d146e0c1a6b4b32c712eb5b5ef4f18ad35cff6b1a1f54d9e4f9ba47')
    posts=read(ROOT/'portrait-post-300.csv','97ef1b3155f38d0e0822e5bf96b19f468212d0f6ae4322e2e67f6805f292d057')
    comp=read(ROOT/'portrait-project-300.csv','e50a033e9cab91b2e0a28a0fd99c00b1d3fb6a9cd2422cfed3238142d7099a8d')
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert production['2018']['已生成音频']=='是'
    same([postrow()],posts)
    led=select(c/'chapters-005.csv',K)
    assert len(led)==38 and [r['题目'] for r in led[25:28]]==['胡家窝棚','谁的画像','夜勤病栋']
    z=led[26]
    assert [z[x]for x in '章序 存本起行 存本止行 来源 原段SHA256 存本分件SHA256 SHA256'.split()]==['27','2487','2565',BASE+'#L2728',RAW,ORIG,H]
    assert any(r['章序']=='27'and r['存本行']=='2565'and '鸣谢'in r['依据']for r in select(c/'changes-005.csv',K))
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-300.csv')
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
    assert len(list(dest.glob('*.txt')))==1
    assert (dest/'001.txt').read_bytes()==b and sha(b)==H and count(b)==3580
    same(directory([b]),chapter_rows)
    s=norm(b.decode());assert len(s)==3175 and sha(s.encode())==M
    same(lines(b),records)
    assert len(records)==40 and len(comp)==17 and max(int(r['最长连续同文'])for r in comp)<=7
    assert comp[-1]['对照SHA256']==AUDIO and comp[-1]['最长连续同文']=='4'
    txt=b.decode();parts=['']+txt.splitlines()
    assert len(parts)==80 and parts[1]=='谁的画像'and '许芹'in parts[3]and '高举'in parts[79]
    for a,z in ('“”','（）','()','‘’','《》'):assert txt.count(a)==txt.count(z)
    assert not re.search('[□*�]|[Xx×]{2,}|待续|未完|唱|歌',txt)
    assert parts[65].startswith('“')and '”'not in parts[65]and parts[67].endswith('”')
    assert all(z in parts[67]for z in ['10-7~10-10A','10-3~10-6V'])
    if str(v)=='-':v=None
    same(refs(s,p,v),comp if v else comp[:len(PUBLIC)])
    if north:
        raw=subprocess.check_output(['git','-C',north,'show',REPO+':content/beichao/767321.md'])
        n=['']+raw.decode().splitlines()
        assert n[2726]==AUTHOR+' 于 '+STAMP+' 发表了：' and n[2724]==n[2730]=='---------'
        assert sha(n[2728].encode())==RAW and '胡家窝棚'in n[2404] and '夜勤病栋'in n[2740]
        stripped=compact(n[2728].removeprefix('**').replace('**','',1))
        for a in records:
            assert stripped[int(a['去格式起字'])-1:int(a['去格式止字'])]==compact(parts[int(a['选本行'])])
        assert sha((n[2728][n[2728].index('\\*本章'):].strip()+'\n').encode())==ANN
    if threads:
        assert north
        with gzip.open(threads,'rb')as f:
            doc=next(z for line in f if b'767321'in line and str((z:=json.loads(line))['tid'])=='767321')
        ps=dict(zip([i for i,y in enumerate(n)if '于 'in y and '发表了：'in y],doc['posts'],strict=True))
        rp=ps[2726];markup=rp['content']
        assert len(ps)==316 and rp['pid']==PID and rp['post_time']==STAMP and sha(markup.encode())==POST
        assert ps[2738]['pid']==12758944 and ps[2738]['uid']==rp['uid']!=ps[2732]['uid']
        assert not re.search(r'<(?:img|sup)\b|\[attach',markup,re.I)
        clean=compact(html.unescape(re.sub(r'<[^>]+>','',markup)))
        assert clean.startswith(compact(txt)+'*本章')and URL in markup
    if v:
        assert rebuild(v)==[b]
        orig=(v/'cloud/005'/K/'00 存本.txt').read_bytes().splitlines(keepends=True)
        assert sha(b''.join(orig[2486:2565]))==ORIG
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            data=(rec/name).read_text()
            assert not any(w in data for w in '神灯计划 那年花开 谁的画像 石出由 晚到的约瑟 许芹 热电偶 767321 12719468'.split()),name
        for file,key in [('逐集视频.csv','分P'),('底稿对照.csv','原序')]:
            r,=[row for row in read(rec/file)if row['卷号']=='2018'and row[key]=='6']
            assert '画像'in r['标题']
            if key=='原序':assert r['SHA256']==AUDIO
        if all_files:
            hits,stats=project(b,v)
            assert not hits
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    print('S0740-27 谁的画像 3580字，1件40行实文。','005原档及项目记录'if v else'公开选本','北朝原帖'if north else'','固定发文'if threads else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库占位 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--north',type=Path)
    args.add_argument('--threads',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.north,a.threads)
