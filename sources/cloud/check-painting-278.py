import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
from urllib.parse import quote
K='2530';CHILD='2530-02';AUTHOR='酒道醇颐'
NAME='欧洲同人·李华梅的爱情'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
FILE='data/wikitext/欧洲同人.txt'
HASH='e03507e3b129c741fe22061ca4bf3acd05c02af6d5e44aac6c467589cc8e7a85'
OLD='1772298e428011839b5f0877d9c09d5f531f5584e84ce3190e2aace231171c75'
H='03eba2e8bcaa26ca4db155b78bd12df20d04e2b3901d8b10519b3dda04a5cfaf'
M='aac6d0586af21b19ee01aba102820325cfb2f0137f2454a6a727221be7c04bce'
SNAP='c2358c77eb6f232d5a319641f55d65a509173629a942cce46909d69a7c8e7c12'
WIKI='04ca01f98555d3ed0856ceba83c34bad5502fe7ac026a83c3972d7cd9b33ecf6'
LOCATION='https://web.archive.org/web/20201020081552/https://lgqm.huijiwiki.com/wiki/'+quote('欧洲同人')
def url(a,b):return f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(FILE)}#L{a}-L{b}'
def unpack(b,fp):
    assert sha(b)==fp
    return [b'']+b.splitlines(keepends=True)
def rebuild(private):
    data=unpack((private/'cloud/195/2530/02 整理正文.txt').read_bytes(),HASH)
    b=b''.join(data[125:163]);assert sha(b)==H
    return [b]
def directory(pieces):
    b,=pieces
    yield [CHILD,1,'李华梅的爱情',1,38,count(b),sha(b),LOCATION]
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
PUB=['N0050','2060','2309','2397','2506','2553','N0028','S0003','S0822','S0901']
def refrow(s,k,title,feature,location,v):
    y=norm(v.decode('utf-8-sig'));a,b,m=longest(s,y)
    return [CHILD,k,title,feature,location,sha(v),len(y),a,b,m,sha(s[a:a+m].encode())]
def refs(s,p,v):
    c=p/'sources/cloud'
    cat={r['编号']:r for r in read(c/'catalog.csv')}
    for k in PUB:
        y=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(y)==cat[k]['存本SHA256']
        yield refrow(s,k,cat[k]['作品'],'团圆篇'if k=='N0050'else '同署'if k=='S0901'else '同人物',f'text/{k}/manuscript.txt',y)
    chapter='content/2002/0023.md'
    y=((p/chapter).read_text().split('\n# ',1)[1].split('\n\n',1)[1].strip()+'\n').encode()
    yield refrow(s,'2002','欧洲行纪','分P23 祁峰与李华梅线','../../'+chapter,y)
    if not v:return
    lib=v/'library/临高启明同人底稿总集'
    rows=read(lib/'底稿索引.csv')
    for key,j in [('1011','0007'),('2002','23')]:
        r,=[r for r in rows if r['卷号']==key and r['原序']==j and r['分类']=='正文']
        x=(lib/r['文件']).read_bytes()
        assert sha(x)==r['SHA256']
        vid,=[u for u in read(v/'records/audio/逐集视频.csv') if u['卷号']==key and u['分P']==str(int(j))]
        assert '李华梅'in vid['标题']
        if key=='2002':
            assert x==y
            record,=[q for q in read(v/'records/audio/底稿对照.csv') if q['卷号']==key and q['原序']==j and q['分类']=='正文']
            assert record['SHA256']==sha(x)
        else:yield refrow(s,key,r['作品'],'分P7 李华梅',r['来源'],x)
    alt=(v/'cloud/024/N0050/附录/001.txt').read_bytes()
    assert sha(alt)=='3677183f411c8fb760dd35e6d45c69131e12790133fb42d1d0a3ed964a02c426'
    yield refrow(s,'N0050',cat['N0050']['作品'],'悲剧篇','annex-024.csv',alt)
    z=(v/'cloud/216/S0157/02 整理正文.txt').read_bytes()
    assert sha(z)==cat['S0157']['存本SHA256']
    yield refrow(s,'S0157',cat['S0157']['作品'],'同人物','chapters-216.csv',z)
def rawwiki(o):
    return unpack(subprocess.check_output(['git','-C',o,'show',REV+':'+FILE]),WIKI)
NOTES={1:'另立加粗大字副题，承用原题',2:'安平战役后回临高，场景转合作社',10:'翟翟生辉，两版同字。无据不改',15:'李梅为合作社创办者，异于李华梅。段后原有空行',19:'李丝雅与杭州号改造款',22:'赴教堂，段后原有空行',23:'教堂内绘画',25:'祁峰视角。脚稞处，两版同字，不据语意改正文',30:'半响，保留原字',31:'开口求画',35:'祁峰答应作画',36:'李华梅答话',37:'省略号为原文单独一段，保留停顿',38:'补说画的内容，脸红作结'}
def lines(b,c,wl=None,sl=None):
    ll=unpack(b,H);assert len(ll)==39
    nodes={int(r['页行']):r['段落SHA256']for r in read(c/'nodes-195.csv')if r['编号']==K and 618<=int(r['页行'])<=657}
    assert len(nodes)==38
    for i,x in enumerate(ll[1:],1):
        k=617+i+(i>15)+(i>22)
        j=326+2*i+2*(i>15)+2*(i>22)
        a=x.decode().rstrip('\n')
        assert sha(a.encode())==nodes[k]
        if wl:
            y=wl[j].decode().strip()
            assert (y=="'''<big>"+a+"</big>'''"if i==1 else y==a)
        if sl:
            y=html.unescape(re.sub(r'<[^>]+>','',sl[k].decode())).strip()
            assert y==a
        yield [CHILD,i,i+124,i*2+249,k,j,count(x),sha(x),nodes[k],NOTES.get(i,''),url(j,j)]
ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,north=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    src=read(ROOT/'painting-lines-278.csv','0b756f5f70ecd900f1500ff6aecf24728369d1d6f2b6d7f93d44e480a85c98f4')
    comp=read(ROOT/'painting-project-278.csv','2c83b5b3e668661146d90faf3b8b1caeab22fe866528b8debdc8f08137d8d055')
    mother=select(c/'chapters-195.csv',K)[1]
    assert mother['SHA256']==H and mother['分件名']=='李华梅的爱情'
    wit=one(c/'witness-195.csv',K)
    assert wit['修订']=='12874' and wit['快照']==LOCATION and wit['旧稿SHA256']==OLD
    assert one(c/'editions-195.csv',K)['整理SHA256']==HASH
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert all(production[k]['已生成音频']=='是'for k in ['1011','2002','N0050'])
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-278.csv')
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
    assert (dest/'001.txt').read_bytes()==b and sha(b)==H and count(b)==1979
    same(directory([b]),chapter_rows)
    s=norm(b.decode());assert len(s)==1734 and sha(s.encode())==M
    ll=['']+b.decode().splitlines()
    assert len(ll)==39 and '李华梅的爱情'==ll[1] and '安平战役结束后'in ll[2] and '脖根'in ll[38]
    for i,w in [(10,'翟翟生辉'),(25,'脚稞'),(30,'半响'),(37,'……')]:assert w in ll[i]
    for x in ll:
        for a,z in ('“”','（）','()','‘’','《》'):assert x.count(a)==x.count(z)
    assert not re.search('[□*�]|[Xx×]{2,}|待续|未完|唱|歌',b.decode())
    if str(v)=='-':v=None
    if not o or str(o)=='-':o=None
    same(refs(s,p,v),comp if v else comp[:11])
    wl=rawwiki(o)if o else None
    sl=None
    if wl:
        assert AUTHOR in wl[10].decode() and '未完结'in wl[27].decode()and b'4897291674'in wl[11]
        assert wl[324].decode().strip().endswith('，')and wl[409].strip()==b'</div>'
        assert all(not wl[i].strip() for i in (358,374))
    if north:
        sourcepath='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa:content/beichao/687942.md'
        raw=[b'']+subprocess.check_output(['git','-C',north,'show',sourcepath]).splitlines(keepends=True)
        assert '心慈手软谢列平'in raw[5186].decode()
        assert sha(b''.join(raw[5200:5219]))==comp[0]['对照SHA256']
        assert sha(b''.join(raw[5220:5235]))==comp[12]['对照SHA256']
    if v:
        base=v/'cloud/195/2530'
        assert rebuild(v)==[b] and (base/'分章/002.txt').read_bytes()==b
        old=unpack((base/'00 存本.txt').read_bytes(),OLD)
        assert b''.join(old[251::2])==b and b'*'in old[243]and old[249].decode().strip().endswith('，')
        hist=v/'library/临高启明同人底稿总集/历史底稿/25xx/2530 欧洲同人.txt'
        assert sha(hist.read_bytes())==OLD
        sl=[b'']*458+unpack((base/'对照/459-657.html').read_bytes(),SNAP)
        assert AUTHOR in sl[461].decode() and b'4897291674'in sl[465]and'未完结'in sl[466].decode()
        assert all(sl[i].strip()==b'</p><p><br/>'for i in (633,641))
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            raw=(rec/name).read_text()
            assert not any(w in raw for w in '李华梅的爱情 酒道醇颐 欧洲同人 4897291674'.split()),name
        if all_files:
            hits,stats=project(b,v)
            assert hits==[[CHILD,K,'1','欧洲同人',0,7994,1734,1,38,M,OLD]]
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    same(lines(b,c,wl,sl),src)
    print('2530-02 李华梅的爱情1979字，38行逐段同。','母档和快照'if v else'公开选本','旧页'if wl else'','北朝两结局'if north else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--north',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.north)
