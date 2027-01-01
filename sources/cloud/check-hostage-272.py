import csv,html,re,hashlib,json,unicodedata,subprocess,gzip
from pathlib import Path
from urllib.parse import quote
K='2124';CHILD='2124-01';AUTHOR='狄吉'
NAME='临高监狱改革计划·劳改营人质事件'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
FILE='data/wikitext/临高监狱改革计划.txt'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
NF='content/beichao/603593.md'
PLAN=[(1,53,206,505,582,21,174,1,154,7267031,10,14,14),(2,207,336,585,650,175,304,155,284,7269144,58,60,186),(3,337,410,653,690,305,378,285,358,7270479,266,268,340)]
HASH='7f5e8b55acd91b37b6a913a8a87c1ada1f26a30b5bf1add31585bc1ee68b735f'
OLD='e5a648754fa68a4efa1d6984f58b1bf2cc6dad55f2e3816bed42232453c458e3'
PRE='e3ef2a24ad1447847c90a431b5686bfbe4b8c84bcc314d9073189777d2633fb3'
H='a81c65795a8f01a21c0382745b5c2a0b3759991485d81a13439aed5946fa59e0'
M='bcbc9645ec963991792686b6e6b5399d7798ad55c3e37711e8d56f74248dbbfe'
SNAP='38f35a3c45627561cd1bf5f6398ce28df4e228d5c601e0bbbedb055b43384d95'
WIKI='9a180f8cfb0645b0222c39e3e7771dc8ca6009e936c58774b939778fe7109648'
SH=['9b940545cf17ae60bb0da2105b88e54735d8e07d158314c54af837453b86360b','ef796ffbbe99845c173d9e6cc81cdfd16c8cda448c3c484102e3c0cb65d8fed7','e8d73613b64f60babe96403cf13ccfc370ef8bf0b73578f6461518c62ac737f7']
def url(a,b):return f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(FILE)}#L{a}-L{b}'
def northlink(a,b):return f'https://github.com/lzjluzijie/beichao/blob/{NR}/{NF}#L{a}-L{b}'
def unpack(b,fp):
    assert sha(b)==fp
    return [b'']+b.splitlines(keepends=True)
def rebuild(private):
    data=unpack((private/'cloud/029/2124/02 整理正文.txt').read_bytes(),HASH)
    pieces=[b''.join(data[x:y+1])for _,a,b,c,d,o,p,x,y,*_ in PLAN]
    assert list(map(sha,pieces))==SH
    return pieces
def directory(pieces):
    for piece,(i,a,b,_,_,_,_,x,y,*_)in zip(pieces,PLAN,strict=True):
        yield [CHILD,i,piece.decode().splitlines()[0],x,y,count(piece),sha(piece),url(a,b)]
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
PUB={'S0809':'纪念符有地','S0898':'符有地劳改农场见闻','S0757':'首席记者丁丁探访劳改营','2430':'地狱谷战俘题','2887':'魏斯·兰度的临高之行'}
def refrow(s,k,title,v):
    y=norm(v.decode('utf-8-sig'));a,b,m=longest(s,y)
    return [CHILD,k,title,sha(v),len(y),a,b,m,sha(s[a:a+m].encode())]
def refs(s,c,v):
    for k,title in PUB.items():
        yield refrow(s,k,title,(c/'text'/k/'manuscript.txt').read_bytes())
    if v:yield refrow(s,'2256','后宋特别警察实录·广府人质事件',(v/'cloud/026/2256/02 整理正文.txt').read_bytes())
def compact(x):return ''.join(x.split())
def nofmt(x):return compact(html.unescape(re.sub(r'<[^>]+>','',x)))
def rawwiki(o):
    return unpack(subprocess.check_output(['git','-C',o,'show',REV+':'+FILE]),WIKI)
def northdata(north):
    b=subprocess.check_output(['git','-C',north,'show',NR+':'+NF])
    return [b'']+b.splitlines(keepends=True)
def threads(path):
    with gzip.open(path,'rb')as fh:
        for line in fh:
            if b'603593'in line:
                doc=json.loads(line)
                if str(doc['tid'])=='603593':return {int(r['pid']):r for r in doc['posts']}
    raise ValueError('缺北朝603593')
def undoque(piece,i):
    if i==1:
        ll=piece.splitlines(keepends=True);z=ll[80].decode();assert z[22]=='”'
        ll[80]=(z[:22]+z[23:]).encode()
        return b''.join(ll)
    return piece
def northflat(t):
    return re.sub('[×*]{2,}','',compact(t.replace(chr(92),'')))
def sourcepart(piece,plan,wl=None,sl=None,nl=None,posts=None,old=None):
    i,a,b,c,d,l,m,x,y,pid,h,e,g=plan
    orig=undoque(piece,i);goal=compact(orig.decode());flat=northflat(goal)
    if old is not None:assert b''.join(old[l:m+1])==orig
    if wl:
        q=b''.join(wl[a:b+1]);assert nofmt(q.decode().replace('===',''))==goal
    if sl:
        snap=b''.join(sl[c:d+1]);assert nofmt(snap.decode())==goal
    if nl:
        nb=b''.join(nl[h:g+1]);assert nl[h].decode().startswith('狄吉 于 ')
        text=b''.join(nl[e:g+1]).decode().replace('**','')
        if i==2:
            assert '更正如下'in nl[256].decode()
            assert nl[258].decode().strip()[1:]==piece.decode().splitlines()[10]
            assert nl[260].decode().strip()==piece.decode().splitlines()[12]
            text=text.replace(nl[70].decode(),nl[258].decode()[1:]+nl[260].decode())
        assert northflat(text)==flat
    if posts:
        r=posts[pid];raw=r['content'].encode()
        text=northflat(nofmt(raw.decode()))
        if i==2:
            assert nl
            assert compact(nl[70].decode()) in text
            assert compact(nl[258].decode()+nl[260].decode())in nofmt(posts[7270352]['content'])
            text=text.replace(compact(nl[70].decode()),compact(nl[258].decode()[1:]+nl[260].decode()))
        if i==1:assert text.endswith(flat)
        else:assert text==flat
    if wl and sl and nl and posts:
        return [CHILD,i,x,y,l,m,a,b,c,d,pid,r['post_time'],h,g,sha(orig),sha(piece),sha(q),sha(snap),sha(nb),sha(raw),url(a,b),northlink(h,g)]
NOTES={39:'换场至南宝劳教营',81:'沿用029，插叙前补右引号',133:'原叠排的的，定语助词读一次',139:'符有土，符有地的堂弟',153:'仅末尾待续不读，前文保留',165:'依7270352更正第一段',167:'依7270352更正第二段',175:'换场至地洞',191:'换场回独孤求婚',265:'原叠排在在，处所介词读一次。符有土写法见139',271:'苻有土，与符有土同音，原字保留',273:'苻有土，原字保留',277:'苻有土，原字保留',283:'原待续不读',287:'叶孟言，原字保留',299:'原叠排领导领导，应急领导小组中的领导读一次',301:'叶孟言，原字保留',305:'换场回劳改营',343:'换场至审讯',351:'叶梦言，与叶孟言同音，原字保留',353:'原文明确人质危机已结束，尚需善后',355:'事件名称和当晚舆论',357:'原待续半角左、全角右，连载标记不读'}
def notes(b):
    lines=[b'']+b.splitlines(keepends=True)
    for i,text in NOTES.items():
        j=1 if i<=154 else 2 if i<=284 else 3
        a=i-PLAN[j-1][7]+1
        yield [CHILD,i,j,a,i+20,i+52,sha(lines[i]),text,url(i+52,i+52)]
ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,north=None,archive=None,raw_path=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    src=read(ROOT/'hostage-sources-272.csv','cf281862f082f13c5e6300c851dbd3747c959a04a3e4aae73439e9680801bb25')
    marks=read(ROOT/'hostage-notes-272.csv','0fc4373ae4a6d05a23ebc912296f5d28d0bbd7b8d55429e6efc65b9a6310b0c1')
    comp=read(ROOT/'hostage-project-272.csv','7cae29baa02c19ef56bb5b8812d6722316e99c309d50d0bc232d60ca027d8403')
    edition=one(c/'lookups-129.csv',K)
    assert edition['HTML散列']==SNAP and edition['修订号']=='5571' and edition['旧页散列']==WIKI
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert all(production[k]['已生成音频']=='是'for k in ['S0809','S0757','2430'])
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-272.csv')
        for table in ['ready.csv','catalog.csv']:
            item=one(c/table)
            assert item['存本SHA256']==H and item['署名']==AUTHOR and item['分类']=='A'
            assert item['来源']==url(53,410)
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==url(53,410)
        assert production[CHILD]['版本指纹']==H[:12]
    else:
        root=Path(d);dest=root/'分章';b=(root/'02 整理正文.txt').read_bytes()
        chapter_rows=read(root/'目录.csv')
        item=one(root/'来源与校记.csv')
        assert item['存本SHA256']==H and item['来源']==url(53,410)
    pieces=[(dest/f'{i:03}.txt').read_bytes()for i in (1,2,3)]
    assert len(list(dest.glob('*.txt')))==3
    assert b''.join(pieces)==b and sha(b)==H and count(b)==12527 and list(map(sha,pieces))==SH
    same(directory(pieces),chapter_rows)
    same(notes(b),marks)
    s=norm(b.decode());assert len(s)==11013 and sha(s.encode())==M
    lines=['']+b.decode().splitlines()
    assert len(lines)==359 and lines[353].startswith('人质危机虽然结束') and '劳改营人质事件'in lines[355]
    assert [i for i,u in enumerate(lines) if re.fullmatch('×+',u)]==[39,175,191,305,343]
    assert lines[153].endswith('（待续）') and lines[283]=='（待续）' and lines[357]=='(待续）'
    for row in lines:
        x=row.replace('(待续）','（待续）')
        for a,z in ('“”','（）','()','‘’','《》'):assert x.count(a)==x.count(z)
    for i,w in [(133,'的的'),(265,'在在'),(299,'领导领导')]:assert w in lines[i]
    has_v=str(v)!='-'
    same(refs(s,c,v if has_v else None),comp if has_v else comp[:len(PUB)])
    old=None
    if has_v:
        base=v/'cloud/029/2124'
        assert rebuild(v)==pieces==[(base/'分章'/f'{i:03}.txt').read_bytes()for i in (1,2,3)]
        old=unpack((base/'00 存本.txt').read_bytes(),OLD)
        assert sha((v/'library/临高启明同人底稿总集/历史底稿/21xx/2124 临高监狱改革计划.txt').read_bytes())==OLD
        prev=(base/'对照/上次选篇.txt').read_bytes()
        assert sha(prev)==PRE and undoque(pieces[0],1)+pieces[1]+pieces[2]==prev+'\n(待续）\n\n'.encode()
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            raw=(rec/name).read_text()
            assert not any(w in raw for w in '劳改营人质事件 独孤求婚 狄吉 临高监狱改革 监狱改革 符有地 单道谦 603593 3917989921'.split()),name
        if all_files:
            hits,stats=project(b,v)
            assert hits==[[CHILD,K,'1','临高监狱改革计划',0,68,11013,1,357,M,OLD]]
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    wl=rawwiki(o)if o and str(o)!='-'else None
    sl=unpack(archive.read_bytes(),SNAP)if archive else None
    nl=northdata(north)if north else None
    posts=threads(raw_path)if raw_path else None
    if posts:
        assert nl and len({posts[k]['uid']for k in [7267031,7269144,7270352,7270479]})==1
        assert sha(posts[7270352]['content'].encode())=='baac45cd8f3acaf19da8fdb4ac78ec9b294771cd1097d416404d68303fef629a'
    if wl:
        assert AUTHOR in wl[8].decode() and b'603593' in wl[14] and b'3917989921'in wl[18]
        assert '未完结'in wl[23].decode()and'4、狱政改革计划'in wl[411].decode()
    if nl:
        assert '狄吉 于'in nl[254].decode() and '第一节'in nl[256].decode()
        img=subprocess.check_output(['git','-C',north,'show',NR+':img/225948s6zf9all676ycpn2.jpg'])
        assert sha(img)=='69236e6dda0831beeefb21c5bf8f4932a930c4dfe73dd23300bbca12bc5dedb7'
    for piece,plan,row in zip(pieces,PLAN,src,strict=True):
        result=sourcepart(piece,plan,wl,sl,nl,posts,old)
        if result:same([result],[row])
        assert sha(piece)==row['选本分章SHA256'] and sha(undoque(piece,plan[0]))==row['历史范围SHA256']
    print('2124-01 三节12527字，正文、目录、23处校记与分章一致。','母档'if has_v else'公开选本','原库'if wl else'','快照'if sl else'','北朝'if nl else'','原帖字段'if posts else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--north',type=Path);args.add_argument('--archive',type=Path)
    args.add_argument('--threads',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.north,a.archive,a.threads)
