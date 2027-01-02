import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
from urllib.parse import quote
K='2213';CHILD='2213-21';AUTHOR='adol'
NAME='初号班的社会实践课题·父与子的家书'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
FILE='data/wikitext/初号班的社会实践课题.txt'
PLAN=[(21,1999,2071,1549,1586,1909,1982,1867,1940),(22,2072,2147,1587,1625,1983,2058,1941,2016)]
HASH='21658eb69be7e4504a4b627e5efe81dfcc34dc25b6f1c3ac0e64ab2a999254c1'
OLD='5ca3b1f6823a2af6f0aef54827f34e96c79d53853ada703b40e904a5ef3ccb0a'
H='46d32378c89331310214710b9978c50bb2633707ddd1eba5d827b35498110f29'
SH=['3db1b3e6ba5110ac5930fd0824b9fdbcc316c3a73b8adbecf694f27b81710c8a','326862c374829854946cea272d397680a6a4c8ed4e024d20023414fcf3f1e36d']
SNAP='1cfab905e6150b8e9bdf013867c9f4aa1125f5a03dd10be82a1e1d3b252214bd'
def url(a,b):return f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(FILE)}#L{a}-L{b}'
def unpack(b,fp):
    assert sha(b)==fp
    return [b'']+b.splitlines(keepends=True)
def rebuild(private):
    data=unpack((private/'cloud/040/2213/02 整理正文.txt').read_bytes(),HASH)
    return [b''.join(data[x:y+1])for *_,x,y in PLAN]
def directory(pieces):
    start=1
    for j,(v,(_,a,b,*_))in enumerate(zip(pieces,PLAN,strict=True),1):
        end=start+len(v.splitlines())-1
        yield [CHILD,j,v.decode().splitlines()[0],start,end,count(v),sha(v),url(a,b)]
        start=end+1
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def write(p,data):
    with p.open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(data)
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
WIKI='74dcc4269fa93e578918476ff7f39f26dea5c4acb7d53007a6cb582b70dece94'
M='a73dfa6e3386e3ab450f9f9030f1606bf821037a07f48b1431194ebc447d04cc'
NORTH_REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
PUB={'2060':'同署《一天系列》已选五则','2497':'同署《机械式计算机的诞生》上下卷','2440':'《挣扎的一生》初号班生活两则'}
PRIV={'2212':('036','《初号班》，另署 bart / 举个栗子'),'S0865':('102','同署《百仞：天际线》，图组说明')}
EP={('1001','218'):'139',('2003','03'):'3，另见77同题回执',('2006','20'):'20',('2015','14'):'18'}
def refrow(s,k,idx,ep,title,v):
    y=norm(v.decode('utf-8-sig'));a,b,m=longest(s,y)
    return [CHILD,k,idx,ep,title,sha(v),len(y),a,b,m,sha(s[a:a+m].encode())]
def refs(s,v):
    for k,(tag,title)in PRIV.items():
        yield refrow(s,k,'','',title,(v/'cloud'/tag/k/'02 整理正文.txt').read_bytes())
    lib=v/'library/临高启明同人底稿总集';num=0
    for r in read(lib/'底稿索引.csv'):
        k,idx=r['卷号'],r['原序']
        if k!='2027'and(k,idx)not in EP:continue
        if k=='2015' and '家书'not in r['篇名']:continue
        if k=='2027':
            assert r['作者']=='adol'
            num+=1
        b=(lib/r['文件']).read_bytes();assert sha(b)==r['SHA256']
        yield refrow(s,k,idx,EP.get((k,idx),'全卷38P'),r['篇名'],b)
    assert num==38
def compact(x):return ''.join(x.split())
def rawwiki(o):
    return unpack(subprocess.check_output(['git','-C',o,'show',REV+':'+FILE]),WIKI)
def snapshot(q):
    raw=q.read_bytes()
    assert sha(raw)==SNAP
    return [b'']+raw.splitlines(keepends=True)
def sourcepart(j,v,wl=None,sl=None):
    i,a,b,c,d,x,y,f,g=PLAN[j]
    text=compact(v.decode())
    assert sha(v)==SH[j]
    if wl is not None:
        raw=b''.join(wl[a:b+1]);body=re.sub(r'^==\s*([^\n]+?)\s*==',r'\1',raw.decode())
        assert compact(body)==text
    if sl is not None:
        archive=b''.join(sl[c:d+1]);ht=html.unescape(re.sub(r'<[^>]+>','',archive.decode()))
        assert compact(ht)==text
    if wl is not None and sl is not None:
        return [CHILD,i,a,b,c,d,x,y,f,g,sha(raw),sha(archive),sha(text.encode()),sha(v),url(a,b)]
def letters(b):
    ll=[b'']+b.splitlines(keepends=True)
    for j,(a,z,dt)in enumerate([(3,31,'1637年10月24日'),(35,73,'1637年10月30日'),(77,95,'1637年11月15日'),(99,149,'1638年2月10日')],1):
        assert ll[a].decode().strip()=='一二三四'[j-1]+'则：'
        assert ll[z-2].decode().strip()=='“父字”'and ll[z].decode().strip()=='“'+dt+'”'
        assert ll[a+2].decode().startswith('“小敏，')
        v=b''.join(ll[a:z+1])
        yield [CHILD,j,21 if j<=2 else 22,a,z,a+1997,z+1997,dt,count(v),sha(v),url(a+1997,z+1997)]

ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,north=None,archive=None,canon=False):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    src=read(ROOT/'letters-sources-266.csv','5013e86495a7f6e7035cf0f3d7d61c8f531e91f2aeab59e27b61ccb922209167')
    dates=read(ROOT/'letters-dates-266.csv','7d3a20b2b34b71fd1adcb61d4028b8cd3c4789edfda8288b5e215f0461ecfa26')
    comparison=read(ROOT/'letters-project-266.csv','f0edf5031a654a4070fc72c997f073ee01d062770e4a887a0e78f72b973d0eb8')
    edition=one(c/'lookups-129.csv',K)
    assert edition['HTML散列']==SNAP and edition['修订号']=='21187' and edition['旧页散列']==WIKI
    production={r['编号']:r for r in read(p/'production/list.csv')}
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-266.csv')
        for table in ['ready.csv','catalog.csv']:
            item=one(c/table)
            assert item['存本SHA256']==H and item['署名']==AUTHOR and item['分类']=='A'
            assert item['来源']==url(1999,2147)
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==url(1999,2147)
        assert production[CHILD]['版本指纹']==H[:12]
    else:
        root=Path(d);dest=root/'分章';b=(root/'02 整理正文.txt').read_bytes()
        chapter_rows=read(root/'目录.csv')
        item=one(root/'来源与校记.csv')
        assert item['存本SHA256']==H and item['来源']==url(1999,2147)
    pieces=[(dest/f'{i:03}.txt').read_bytes()for i in (1,2)]
    assert len(list(dest.glob('*.txt')))==2
    assert b''.join(pieces)==b and sha(b)==H and count(b)==7805
    assert list(map(sha,pieces))==SH
    same(directory(pieces),chapter_rows);same(letters(b),dates)
    s=norm(b.decode());lines=['']+b.decode().splitlines()
    assert len(s)==6810 and len(lines)==151 and sha(s.encode())==M
    assert [i for i,q in enumerate(lines)if q=='---']==[33,97]
    assert [i for i,q in enumerate(lines)if q=='……']==[125,133]
    assert not re.search(r'xx|[X]{2,}|[＊*□�]',b.decode())
    for line in lines:
        for lr in ['“”','‘’','（）','()','《》','「」','【】']:
            balance=0
            for ch in line:
                balance+=(ch==lr[0])-(ch==lr[1])
                assert balance>=0
            assert balance==0
    mother=select(c/'chapters-040.csv',K)
    assert len(mother)==59 and [z['SHA256']for z in mother[20:22]]==SH
    assert mother[22]['分件名'].endswith('春节的安排')
    assert len(select(c/'annex-040.csv',K))==14
    assert all(k in production for k in ('S0110','S0374','S0529','S0580','2027','1001','2003','2006','2015',K))
    assert '38P'in production['2027']['制作范围']and production['2027']['已生成音频']=='是'
    same([refrow(s,k,'','',title,original040(c,k,(c/'text'/k/'manuscript.txt').read_bytes()))for k,title in PUB.items()],comparison[:3])
    assert max(int(x['最长连续同文'])for x in comparison)==10
    if str(v)!='-':
        assert rebuild(v)==pieces
        for fp in ['016/2213/02 整理正文.txt','040/2213/对照/原存稿016.txt']:
            old=unpack((v/'cloud'/fp).read_bytes(),HASH)
            assert b''.join(old[1867:2017])==b
        data=unpack((v/'library/临高启明同人底稿总集/历史底稿/22xx/2213 初号班的社会实践课题.txt').read_bytes(),OLD)
        for piece,(i,a,z,_,_,x,y,_,_)in zip(pieces,PLAN,strict=True):
            assert b''.join(data[x:y+1])==piece==(v/'cloud/040/2213/分章'/f'{i:03}.txt').read_bytes()
        same(refs(s,v),comparison[3:])
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            raw=(rec/name).read_text()
            assert not any(w in raw for w in '父与子的家书 初号班的社会实践课题 卓小敏 李崇问'.split()),name
        vids=read(rec/'逐集视频.csv')
        for key,phrase in [(('1001','139'),'adol的政治幻想'),(('2003','3'),'元宵家书'),(('2003','77'),'元宵家书'),(('2006','20'),'北方家书'),(('2015','18'),'王通家书')]:
            assert any((r['卷号'],r['分P'])==key and phrase in r['标题']for r in vids)
        if all_files:
            hits,stats=project(b,v)
            assert hits==[[CHILD,K,'1','初号班的社会实践课题',0,75702,6810,1,149,M,OLD]]
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    wl=rawwiki(o)if o and str(o)!='-'else None
    sl=snapshot(archive)if archive else None
    for j,(piece,row)in enumerate(zip(pieces,src,strict=True)):
        result=sourcepart(j,piece,wl,sl)
        if result:same([result],[row])
        assert sha(piece)==row['选本分章SHA256']and sha(compact(piece.decode()).encode())==row['去格式非空白SHA256']
    if wl:
        assert 'adol' in wl[13].decode()and b'tid=1698' in wl[14]
        assert '未完结'in wl[25].decode()and'已转正'in wl[27].decode()
        assert '公事和私事'in wl[1923].decode()and'春节的安排'in wl[2148].decode()
    if canon:
        if not o or str(o)=='-':raise ValueError('--canon 需要原书库')
        def loadbook(name):
            path='d0792c9149e555cbb346868e5d5db5d8b63b2bad:content/0101/'+name+'.md'
            return subprocess.check_output(['git','-C',o,'show',path]).decode().splitlines()
        assert 'title: 第七卷「大陆」佛山实习卷'in loadbook('_index')
        for chapter,title,i,j,num,a,z in [('0034','家书',9,1127,1617,3,31),('0035','家书续',3355,0,2725,77,131),('0036','春节安排',6080,0,730,135,149)]:
            raw=loadbook(chapter);assert 'title: '+title in raw
            y=norm(''.join(raw[raw.index('---',1)+1:]))
            segment=norm(''.join(lines[a:z+1]))
            assert len(segment)==num+(8 if chapter=='0034'else 0)
            assert s[i:i+num]==y[j:j+num]==segment[:num]
        print('佛山实习卷 34–36 三段归一5072字，原稿照收。')
    if north:
        n=['']+subprocess.check_output(['git','-C',north,'show',NORTH_REV+':content/beichao/788606.md']).decode().splitlines()
        assert '柳暗花明'in n[5594]and '未完待续'in n[5682]
        assert not any('父与子的家书'in z or '1638年2月10日'in z for z in n)
    print('2213-21 两节四信7805字，分章逐件一致。', '母档'if str(v)!='-'else'公开选本','原库'if wl else'','快照'if sl else'','北朝止点'if north else'','总集3523件'if all_files else'')

def original040(c,k,b):
    if k!='2440':return b
    import runpy
    return runpy.run_path(str(c/'check-life-338.py'))['restore040'](b)

if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--north',type=Path);args.add_argument('--archive',type=Path)
    args.add_argument('--canon',action='store_true')
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.north,a.archive,a.canon)
