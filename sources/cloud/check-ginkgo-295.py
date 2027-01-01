import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
K='S0095';CHILD='S0095-38';AUTHOR='量子玫瑰';PID=532621609
NAME='高山岭上空的“银杏叶”（回帖拟题）'
BASE='https://web.archive.org/web/20260119110356/https://lgqmonline.top/thread-20604-2-1.html'
LOCATION=BASE+'#pid532621609'
H=OLD='537c864663d5ca211c764b5dbcaeea500c388fe35eb3fff36571382441e1e145'
M='b1158ac4006c3a2736d6c02fa28dc73ff38d8aab4de9a9be604363849675986e'
PAGE='1c41a63d33a0307d30fcfc2962da32f6907565ff8be025c992a5c0620703ec4c'
NODE='8f135e7a79e632589373926513dc44c4bd75c797c81a69c178e8e9d73a98599a'
# 保留原节点的属性顺序，供字节级复验。
STYLE={'line-height':'30px','text-indent':'2em','text-align':'left'}
OPEN='<p style="'+';'.join(key+':'+value for key,value in STYLE.items())+'">'
def extract(raw):
    assert sha(raw)==NODE
    s=raw.decode()
    assert s.count('<p ')==8 and s.endswith('<br/>')
    a=re.findall(re.escape(OPEN)+r'([^<>]*)</p>',s)
    assert list(map(len,a))==[27,80,85,132,37,92,48,146]
    b=('\n\n'.join(a)+'\n').encode()
    assert sha(b)==H
    return b
def rebuild(private):
    d=private if(private/'532621609.html').is_file()else private/'cloud/295'/CHILD
    return [extract((d/'532621609.html').read_bytes())]
def directory(pieces):
    b,=pieces
    yield [CHILD,1,NAME,1,15,count(b),sha(b),LOCATION]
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
PUBLIC='S0095-01 S0071 F24 2863 2851 S0474 2595 S0426 S0067 2183 2702 2352 2483 2707 2600 2857 2789-02 2709 2711'.split()
PRIVATE=dict(zip('2047 2290 2708 2071 2301 2524 2692 2710 2791 S0114-10 S0214-13'.split(),'027 048 048 093 096 098 100 102 209 217 221'.split()))
def refs(s,p,v):
    c=p/'sources/cloud';cat={r['编号']:r for r in read(c/'catalog.csv')}
    for k in PUBLIC+(list(PRIVATE)if v else[]):
        path=(v/f'cloud/{PRIVATE[k]}/{k}/02 整理正文.txt')if k in PRIVATE else(c/'text'/k/'manuscript.txt')
        b=path.read_bytes();r=cat[k]
        assert sha(b)==r['存本SHA256']
        y=norm(b.decode('utf-8-sig'));a,j,m=longest(s,y)
        yield [CHILD,k,r['作品'],r['署名'],sha(b),len(y),a,j,m,sha(s[a:a+m].encode())]
def node(b):
    parts=b.decode().strip().split('\n\n')
    assert len(parts)==8
    raw=(''.join(OPEN+t+'</p>'for t in parts)+'<br/>').encode()
    assert extract(raw)==b
    return raw
def lines(b):
    t=['引出高空中的银杏叶','机组报告在高山岭目击飞行器','浙江号要求确认','机组目视复核','舰上再问','后座提出未显示的缘由','前座确认资料回传','疑问解开，舰方向机组下达继续监视的指令']
    for j,(r,raw,tag) in enumerate(zip(b.splitlines(keepends=True)[::2],re.findall(b'<p .*?</p>',node(b)),t,strict=True),1):
        yield [CHILD,PID,1141,j,2*j-1,count(r),sha(raw),sha(r),tag,LOCATION]
def links(c,b):
    ref={int(r['发文号']):r for r in read(c/'bird-212.csv')if r['编号']==K}
    assert PID not in ref
    for pid,pg,idx,k in [(532621292,1,29,'第8章'),(532621607,2,7,'作者答读者，仅存原帖节点'),(PID,2,8,'另署独立回帖，原题缺，整理拟题'),(532621686,2,9,'第9章'),(532622106,2,15,'第10章')]:
        if pid==PID:
            yield [CHILD,AUTHOR,pid,pg,idx,k,sha(node(b)),PAGE,LOCATION]
        else:
            r=ref[pid]
            assert [r['页号'],r['页内序'],r['范围']]==[str(pg),str(idx),k]
            if pg==2:assert r['网页SHA256']==PAGE
            yield [K,'玎某人',pid,pg,idx,k,r['节点SHA256'],r['网页SHA256'],r['来源']]
def pagecheck(pages,b):
    raw=(pages/'S0095-page2.tmp').read_bytes()
    first=(pages/'S0095.tmp').read_bytes()
    assert sha(raw)==PAGE and sha(first)=='83f8343b43f16b663f0960ba5151895685659bcee1d12f10910276de4ca4bcf8'
    x=['']+raw.decode().splitlines()
    assert AUTHOR in x[1083]and 'space-uid-1813.html'in x[1083]
    assert '发表于 2025-5-30 03:45:56'in x[1133] and 'authorposton532621609'in x[1133]
    assert 'id="postmessage_532621609"'in x[1140]and node(b)==x[1141].encode()
    assert x[1142:1145]==['<br/>','<br/>','</td></tr></table>']
    assert '三体-海人；h754321；舒凝-荷莉卡；量子玫瑰。'in x[1157]
    expr=rb'id="postmessage_([0-9]+)"'
    a=re.findall(expr,first);z=re.findall(expr,raw)
    assert len(a)==len(z)==30 and len(set(a+z))==60
    assert a[28]==b'532621292'and z[6:9]==[b'532621607',b'532621609',b'532621686']
    for name in ['银杏叶','浙江号','六代机']:
        assert (first+raw).count(name.encode())==b.count(name.encode())
    names=re.findall(r'<div class="authi"><a [^>]+class="xw1">([^<>]*)</a>',(first+raw).decode())
    assert len(names)==60 and names.count(AUTHOR)==1
ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,pages=None,raw=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    ls=read(ROOT/'ginkgo-lines-295.csv','2b31dcd069926314881a8f00c952313ba3970faf7af01072a67bae71658911a5')
    comp=read(ROOT/'ginkgo-project-295.csv','3fec6fcd30169466972da207f1af5f7c1fdbc9b064c64636be3d05a9a7007c15')
    src=read(ROOT/'ginkgo-source-295.csv','81aa743acb0133807e2a19f428ed6946da812481f5bc1d70fc62b3c09ddb8781')
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert all(production[k]['已生成音频']=='是'for k in ['F24','2863','2789-02'])
    assert production[K]['可开始制作']=='否' and one(c/'catalog.csv',K)['分类']=='D'
    assert one(c/'catalog.csv','S0095-01')['署名']=='玎某人'
    assert one(c/'editions-212.csv',K)['整理SHA256']==one(c/'catalog.csv','S0095-01')['存本SHA256']
    parent=(c/'text/S0095-01/manuscript.txt').read_text().splitlines()
    assert '没有动力的滑翔机'in parent[53]
    assert '高山岭一跃'in parent[48]and '牵引绳'in parent[92]
    assert all(w not in ''.join(parent)for w in ['银杏叶','浙江号','六代机'])
    old,=[x for x in select(c/'receipts-212.csv',K)if x['页号']=='2']
    assert old['主题号']=='20604'and old['页号']=='2'
    assert old['回执SHA256']=='017b62faad4247b9cf4d0f84c6fba08ac0c3c71d259394db1c349266ef2e5513'
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-295.csv')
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
    assert len(list(dest.glob('*.txt')))==1 and(dest/'001.txt').read_bytes()==b
    assert sha(b)==H and count(b)==647 and len(b.splitlines())==15
    same(directory([b]),chapter_rows);same(lines(b),ls);same(links(c,b),src)
    s=norm(b.decode());assert len(s)==556 and sha(s.encode())==M
    x=['']+b.decode().splitlines()
    for i,w in [(1,'银杏叶'),(3,'高山岭'),(3,'有动力'),(5,'盘旋确认'),(7,'目视确认'),(13,'查收'),(15,'已经解析')]:
        assert w in x[i]
    assert len(set(x[1::2]))==8 and not any(x[2::2])
    assert not re.search('[□*�]|[Xx×]{2,}|待续|未完|唱|歌',b.decode())
    for row in x:
        for a,z in ('“”','（）','()','‘’','《》'):assert row.count(a)==row.count(z)
    if str(v)=='-':v=None
    same(refs(s,p,v),comp if v else comp[:len(PUBLIC)])
    if pages:
        pagecheck(pages,b)
        assert sha((pages/'S0095-page2.json').read_bytes())==old['回执SHA256']
    if v or raw:assert rebuild(raw or v)==[b]
    if v:
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            data=(rec/name).read_text().casefold()
            assert not any(w in data for w in '量子玫瑰 三体-海人 h754321 舒凝-荷莉卡 银杏叶 浙江号 六代机 532621609'.split()),name
        if all_files:
            hits,stats=project(b,v)
            assert not hits
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    print('S0095-38 647字，8段，固定发文532621609。','私存节点'if v or raw else'公开选本','两页60帖'if pages else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库占位 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--pages',type=Path);args.add_argument('--raw',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.pages,a.raw)
