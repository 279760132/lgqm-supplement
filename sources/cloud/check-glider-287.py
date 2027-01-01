import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
K='S0095';CHILD='S0095-01';AUTHOR='玎某人'
NAME='井底之鸟·元老院航空的开端（滑翔机试飞）'
H='4f79694fa53541f1772f4c2bd13ba172420aa829f4e710f6b998cf6c674bd3bb'
OLD='2086b34deb004ec353a1517c85858333ff28bc69e08b83e61d23c31d57648ec2'
M='d2794291a23845866165b3621e2951491bde259a9ba0011c511f93c25ffc233b'
DATES=['20260710224606','20260119110356']
PIDS=['532619586','532619587','532619588','532619589','532619590','532620276','532620547','532621292','532621686','532622106']
HEADS=[1,15,22,27,31,35,40,49,85,94,98]
def url(page,pid):
    return f'https://web.archive.org/web/{DATES[page-1]}/https://lgqmonline.top/thread-20604-{page}-1.html#pid{pid}'
LOCATION=url(1,PIDS[0])
def unpack(b,fp):
    assert sha(b)==fp
    return [b'']+b.splitlines(keepends=True)
def rebuild(private):
    data=unpack((private/'cloud/212/S0095/02 整理正文.txt').read_bytes(),H)
    pieces=[b''.join(data[a:z])for a,z in zip(HEADS[:-1],HEADS[1:],strict=True)]
    assert sha(b''.join(pieces))==H
    return pieces
def directory(pieces):
    for i,b in enumerate(pieces,1):
        yield [CHILD,i,b.splitlines()[0].decode(),HEADS[i-1],HEADS[i]-1,count(b),sha(b),url(1 if i<9 else 2,PIDS[i-1])]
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
PUB=['F24','2863','2851','2685']
PRIV={'2420':'098','2590':'030','2749':'100','S0567':'021','S0839':'081'}
ET={
 'chapters':'d34275126e85005e68d7508f8b89f16b530252226152be137e89409fff3ae8bc',
 'bird':'baf83c5e0fdc95055d78fbbd646a45f81423d89f5d0a0181fbea0cc06ffc2226',
 'edits':'58ac3bc971636a2e337b765f124f1ef517db36e7a465c38ad06b27dad7de964d',
 'annex':'6f6e3085cb2943099c3cd8917b41e1629a38d36062395d608a4535ec1855ec07'}
def refs(s,p,v):
    c=p/'sources/cloud'
    cat={r['编号']:r for r in read(c/'catalog.csv')}
    for k in PUB+(list(PRIV) if v else []):
        raw=((c/'text'/k/'manuscript.txt') if k in PUB else v/'cloud'/PRIV[k]/k/'02 整理正文.txt').read_bytes()
        assert sha(raw)==cat[k]['存本SHA256']
        y=norm(raw.decode());a,j,n=longest(s,y)
        yield [CHILD,k,cat[k]['作品'],cat[k]['署名'],sha(raw),len(y),a,j,n,sha(s[a:a+n].encode())]
def tables(c):return {k:read(c/(k+'-212.csv'),fp)for k,fp in ET.items()}
def node_text(data):
    from lxml import html as lh
    x=lh.fromstring(data.decode())
    for z in x.iter():
        if z.tag in ['br','div','p']:z.tail='\n'+(z.tail or '')
    return [u.strip()for u in x.text_content().splitlines()if u.strip()]
def page_nodes(folder,orig):
    from lxml import html as lh
    loaded={}
    for page,name in [(1,'S0095.tmp'),(2,'S0095-page2.tmp')]:
        raw=(folder/name).read_bytes()
        q=lh.fromstring(raw.decode())
        pt=q.xpath('//title/text()')[0]
        assert ('元老院航空的开端'if page==1 else'元老院航空的艰难开端')in pt
        tags=q.xpath('//*[starts-with(@id,"postmessage_")]')
        assert len(tags)==30
        for i,x in enumerate(tags,1):
            p=x.get('id')[12:]
            d=x.xpath('ancestor::div[starts-with(@id,"post_")]')[-1]
            a=d.xpath('.//div[contains(@class,"authi")]/a[contains(@class,"xw1")]')
            if not a or a[0].text_content().strip()!=AUTHOR:continue
            assert 'space-uid-19503.html'in a[0].get('href')
            it=orig[p];assert int(it['页内序'])==i and it['网页SHA256']==sha(raw)
            assert it['来源']==url(page,p)
            for z in x.xpath('.//div[@class="quote"]'):z.drop_tree()
            for z in x.iter():z.attrib.clear()
            data=lh.tostring(x,encoding='utf-8',with_tail=False)
            assert sha(data)==it['节点SHA256']
            loaded[p]=data
    assert loaded.keys()==orig.keys()
    return loaded
def recheck(pieces,tab,v=None,pages=None):
    docs={r['发文号']:r for r in tab['bird']}
    assert len(docs)==23 and len(tab['edits'])==17 and len(tab['annex'])==11
    ann=tab['annex']
    raw={}
    nodes=page_nodes(pages,docs)if pages else {}
    if v:
        base=v/'cloud/212/S0095'
        for x in ann:assert sha((base/'附录'/f"{int(x['顺序']):03}.txt").read_bytes())==x['SHA256']
        for pid,r in docs.items():
            node=(base/'原帖'/(pid+'.html')).read_bytes()
            assert sha(node)==r['节点SHA256']
            if pid in nodes:assert nodes[pid]==node
            nodes[pid]=node
    if nodes:
        for pid,node in nodes.items():
            z=node_text(node)
            b=('\n'.join(z)+'\n').encode()
            assert sha(b)==docs[pid]['原段SHA256']
            raw[pid]=b
        assert sha(b''.join(raw.values()))==OLD
        if v:assert (base/'00 存本.txt').read_bytes()==b''.join(raw.values())
        assert '纯手打无AI'in raw['532619585'].decode()
        assert b'chatgpt'in raw['532635855'].lower()
        assert '总结篇'in raw['532624403'].decode() and '暂时停更'in raw['532624403'].decode()
        assert '多次试飞'in raw['532622107'].decode()
        assert '下次再更'in raw['532621687'].decode()
        assert sha(raw['532619585'])==ann[0]['SHA256']and sha(raw['532622107'])==ann[8]['SHA256']
        post=raw['532624403'].splitlines(keepends=True)
        assert sha(b''.join(post[:2]))==ann[9]['SHA256']and sha(b''.join(post[2:]))==ann[10]['SHA256']
    stamps={r['来源'].split('#pid')[1]:r['SHA256']for r in ann[1:8]}
    for row,pid,piece in zip(directory(pieces),PIDS,pieces,strict=True):
        it=docs[pid];num=row[1]
        assert it['正文SHA256']==row[6]==tab['chapters'][num-1]['SHA256']
        assert it['来源']==row[7] and it['范围']==f'第{num}章'
        assert list(map(str,row[1:]))==list(tab['chapters'][num-1].values())[1:]
        txt=piece.decode().splitlines();es=[r for r in tab['edits']if r['发文号']==pid]
        for e in reversed(es):
            i=int(e['章内行'])-1;j=int(e['列'])-1
            assert sha(txt[i].encode())==e['改后段SHA256'] and txt[i][j]==e['新符']
            txt[i]=txt[i][:j]+e['旧符']+txt[i][j+1:]
            assert sha(txt[i].encode())==e['改前段SHA256']
        original=('\n'.join(txt)+'\n').encode()
        if pid in raw:
            q=raw[pid]
            if pid in stamps:
                stamp,q=q.split(b'\n',1);assert sha(stamp+b'\n')==stamps[pid]
            assert q==original
        elif pid not in stamps:assert sha(original)==it['原段SHA256']
        yield [CHILD,num,row[2],row[3],row[4],row[5],it['页号'],it['页内序'],pid,it['节点SHA256'],it['原段SHA256'],sha(original),len(es),row[6],row[7]]
NOTES={2:'以八年，保留发帖用字',3:'仅述歌声，无引唱',10:'提出三个阶段，承接下三项',11:'第一阶段为可行性验证',14:'试制对象；沿用第212批两处校引',25:'对对郑家，读一个介词对',26:'人员到位',29:'段末无句号，换段停顿',34:'初飞计划',37:'测了测了，建议只读一次。原句语序不改，沿用口令闭引',38:'试飞成功',41:'拆多少拆多少属口语，原样保留',42:'X为检查名称，不是遮字',48:'的的，建议助词读一次',55:'很可能能成为，前后语法作用不同，保留',58:'飞前提醒，同一行三次强调',65:'开始起飞',66:'飞行中复述第58行，三次均保留',72:'触地停止',84:'试飞后感言',86:'承接山坡测试，转入牵引爬升',90:'原文单独引号行，叙述动作并非问句',91:'主翼翼尖，两个翼分别属不同词',93:'准备飞向临高，接下一章',95:'承上俯瞰临高',96:'像左压坡度，照原字，不以同音替换',97:'着陆、拆翼装车、庆祝野餐，收束试飞单元'}
def notes(b):
    lines=unpack(b,H)
    for i,t in NOTES.items():
        n=next(j for j in range(1,11)if HEADS[j]>i)
        yield [CHILD,i,n,i-HEADS[n-1]+1,PIDS[n-1],sha(lines[i]),t,url(1 if n<9 else 2,PIDS[n-1])]
ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,pages=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    src=read(ROOT/'glider-chapters-287.csv','4b9792730be07ffbdd4ddffe925e4b224b180c9a948d1ac248623caebb17e136')
    comp=read(ROOT/'glider-project-287.csv','2c7abd488420b9d14fe4d07f6fed5e0cc1c50d03128ea71ec3f4dead819b40cc')
    marks=read(ROOT/'glider-notes-287.csv','4decc0a5bf047b9cbb40fd810f4fd9d9c3d84f2161327a255f61dbb4d168ef61')
    tab=tables(c)
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert all(production[k]['已生成音频']=='是'for k in ['F24','2863'])
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-287.csv')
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
    assert len(list(dest.glob('*.txt')))==10
    pieces=[(dest/f'{j:03}.txt').read_bytes() for j in range(1,11)]
    assert b''.join(pieces)==b and sha(b)==H and count(b)==18027
    same(directory(pieces),chapter_rows)
    s=norm(b.decode());assert len(s)==16625 and sha(s.encode())==M
    ll=['']+b.decode().splitlines()
    assert len(ll)==98 and '一，临高一梦'==ll[1]and '十，奇迹'==ll[94]
    for i,w in [(10,'三个阶段'),(11,'可行性验证'),(37,'测了测了'),(38,'成功'),(42,'X光'),(72,'飞机停止'),(97,'着陆非常顺利'),(97,'庆祝野餐')]:assert w in ll[i]
    assert ll[58]==ll[66] and len(set(ll[1:]))==96
    assert norm(ll[58])==s[12973:12988]==s[13265:13280]
    for x in ll:
        for a,z in ('“”','（）','()','‘’','《》','[]'):assert x.count(a)==x.count(z)
    assert not re.search('[□*�]|[Xx×]{2,}|待续|未完|唱',b.decode())
    if str(v)=='-':v=None
    same(refs(s,p,v),comp if v else comp[:len(PUB)])
    same(notes(b),marks)
    same(recheck(pieces,tab,v,pages),src)
    if v:
        base=v/'cloud/212/S0095'
        assert rebuild(v)==pieces==[(base/'分章'/f'{j:03}.txt').read_bytes() for j in range(1,11)]
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            text=(rec/name).read_text().lower()
            assert not any(w.lower() in text for w in '玎某人 井底之鸟 元老院航空的艰难开端 元老院航空的开端 临高一梦 高山岭一跃 林森本 532619585 532621686 4f79694fa535'.split()),name
        if all_files:
            hits,stats=project(b,v)
            assert not hits
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    print('S0095-01 井底之鸟第一阶段，十章18027字，逐章与原17处校引相符。','23个原帖节点和11件另存材料'if v else'公库','两页署名'if pages else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库占位 [分书目录]]。纯公库用 - .，--pages 提供两页官坛存档。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--pages',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.pages)
