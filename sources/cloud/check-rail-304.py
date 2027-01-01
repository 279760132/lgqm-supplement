import csv,html,re,hashlib,json,unicodedata
from pathlib import Path
K='S0009';AUTHOR='宁芜NingWu';BOOK='临高铁路二三事'
ROOT=Path(__file__).resolve().parent
WORK='https://lgqmonline.top/plugin.php?id=novel:work&wid=37'
def url(i):return 'https://lgqmonline.top/plugin.php?id=novel:chapter&cid='+str(i+1217 if i!=27 else 1342)
ORIG='96b65792fe77d10a11fb2f86119e6b110122b476bb8539855acd9d846338b8f9'
SP='e011bd172932bb27b785adc8ee81c4e62a0d0dbea0d1d7e8c94892fccdf4fecc'
BOOKS={'S0009-05':('修路风波',5,10,189,375),'S0009-11':('通勤改善计划',11,13,377,465)}
BOUND=[189,207,241,271,295,329,377,417,445,467]
def real(i):return BOUND[i-5]
def title(k,i):return f'第{i}节：{BOOKS[k][0]}（{i-BOOKS[k][1]+1}）'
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
def prior(v):
    d=v/'library/临高启明同人官坛三辑/分书/S0009 临高铁路二三事'
    fs=sorted((d/'分件').glob('*.txt'));assert len(fs)==26
    parts=[b'']+[f.read_bytes()for f in fs]
    alltext=(d/'02 校读正文.txt').read_bytes()
    assert sha(alltext)==ORIG and alltext==b'\n'.join(parts[1:])and count(alltext)==61119
    assert parts[11].decode().startswith('工地的袭击问题解决了')and parts[14].decode().startswith('临高这边的通勤问题暂时告一段落了')
    return parts
def fix(k,i,b):
    first=BOOKS[k][1]
    assert b.endswith(b'\n')and not b.endswith(b'\n\n')and b.strip()==b[:-1]
    out=[];ed=[]
    for j,t in enumerate(b.decode().splitlines(keepends=True)):
        q=list(t);marks=[m.start()for m in re.finditer('[“”]',t)]
        assert len(marks)%2==0
        for a,x in enumerate(marks):
            ch='“”'[a%2]
            if q[x]!=ch:
                ed.append([k,i,real(i)+j,real(i)-real(first)+1+j,j+1,x+1,q[x],ch,'核同段引界，原序第'+str(a+1)+'个引号',url(i)])
                q[x]=ch
        out.append(''.join(q))
    return (b'\n'if i>first else b'')+''.join(out).encode(),ed
def restore(k,i,piece,ed):
    lead=int(i!=BOOKS[k][1]);assert piece.startswith(b'\n')==bool(lead)
    ls=list(map(list,piece[lead:].decode().splitlines(keepends=True)))
    for row in ed:
        if row['编号']!=k or int(row['原节'])!=i:continue
        s=ls[int(row['原件行'])-1];n=int(row['原件列'])-1
        assert s[n]==row['新符']
        s[n]=row['原符']
    return ''.join(map(''.join,ls)).encode()
def directory(k,pieces):
    first=BOOKS[k][1];at=1
    for j,b in enumerate(pieces,1):
        i=first+j-1;end=at+len(b.splitlines())-1
        yield [k,j,title(k,i),at,end,count(b),sha(b),url(i)]
        at=end+1
REFS='S0009-SP S0423 S0793 S0923 S0095-01'.split()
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
        for r in archive:
            if '铁路' not in r['篇名']:continue
            num=r['卷号'];seq=r['原序']
            part={('1001','0035'):37,('1001','0052'):59,('2003','56'):56}[(num,seq)]
            b=(lib/r['文件']).read_bytes();assert sha(b)==r['SHA256']
            ep,=[u for u in read(rec/'逐集视频.csv')if u['卷号']==num and u['分P']==str(part)]
            assert r['篇名']in ep['标题']
            yield row(f'{num}原{seq}第{part}集',r['作品']+'·'+r['篇名'],r['作者'],b)
        b=(v/'library/临高启明同人底稿续校/主线可开工/2211 创造阿多尼斯计划/02 正文.txt').read_bytes()
        u,=[r for r in read(rec/'八部制作清单.csv') if r['卷号']=='2211'and r['分集']=='18']
        assert sha(b)==u['底稿SHA256'] and u['原题']=='第十七节铁路？铁路！'
        l=b.splitlines(keepends=True)
        assert l[1164].decode().strip()==u['原题']and l[1302].decode().startswith('第十八节')
        yield row('2211第18集',u['书名']+'·'+u['原题'],u['作者'],b''.join(l[1164:1302]))
NOTES={(5,3):'指挥搬家，两个指令分别收引',(8,19):'点名与应答，五组引语各自闭合',(8,21):'布置任务，叙述前收引',(9,19):'三个星号为规格分隔符，原样保留',(9,25):'落款收引',(10,31):'命令收引',(10,33):'拟声重复照录，闭引',(10,45):'问答各自收引',(11,5):'算式中星号为乘号，末句收引',(11,11):'提议收引',(11,19):'外文专名照录',(11,21):'借物和票证称谓各自收引',(13,19):'车次11XX、12XX、10XX表示范围，保留六个X。两句通话和票联各一对引号'}
def lines(k,old):
    name,a,z,start,end=BOOKS[k]
    for i in range(a,z+1):
        u,ed=fix(k,i,old[i])
        for j,(l,r) in enumerate(zip(old[i].splitlines(keepends=True),u[int(i>a):].splitlines(keepends=True),strict=True),1):
            if not count(l):continue
            assert count(l)==count(r)
            yield [k,i,j,real(i)+j-1,real(i)+j-start,count(l),sha(l),sha(r),sum(1 for e in ed if e[4]==j),NOTES.get((i,j),''),url(i)]
def data(k,old,p):
    name,a,z,start,end=BOOKS[k]
    def select(file):return [r for r in read(p/'sources'/file)if r['编号']==K]
    main=select('collection-3-parts.csv')
    assert len(main)==27 and main[26]['分区']=='番外'and main[26]['阅读地址']==url(27)
    other=[r for r in select('parts.csv')if r['类型']=='分章或分帖']
    orig=read(p/'sources/railway-crosswalk.csv')
    for i in range(a,z+1):
        x=main[i-1];y=other[i-1]
        r,=[w for w in orig if w['目录序']==str(i)]
        assert r['原帖题头']==r['新版题头']==x['分件']==y['题名']==title(k,i)and x['署名']==AUTHOR
        assert r['新版地址']==x['阅读地址']==y['定位']==url(i) and y['关联来源']==WORK
        assert sha(old[i])==x['分件 SHA-256']==r['新版正文 SHA-256']==r['原楼分段 SHA-256']
        assert str(count(old[i]))==r['新版字符']==r['原帖该节合计字符']==x['正文非空白字符']
        assert r['原址'].endswith('#pid'+r['发文号']) and 'thread-20268-'in r['原址']
        b,ed=fix(k,i,old[i])
        yield [k,i-a+1,i,title(k,i),AUTHOR,x['章节或发文号'],x['阅读地址'],r['原帖楼层'],r['发文号'],r['原址'],real(i),real(i+1)-2,real(i)-start+1-int(i>a),real(i+1)-start-1,count(b),sha(old[i]),sha(b),len(ed)]
H={'S0009-05':(13191,12079,17,'86a427f3d14f171fe15a2a64792843764f090c9c0558f190e105400c05c49f1d','9510a09d108db3077f9394ccf857e38ddfc3ddf93dd1e729983c7aa77e67fd8a'),
   'S0009-11':(6531,6000,7,'35039c7d209e6237bb179e8409e3da8f5aced2a4b608da42d64f2053e0b9aebe','f8397e85df0ae123b54e769e5ed20a2f74ad36cc0935bc2e8629dfc587a8d73d')}
def verify(v,p,o=None,d=None,all_files=False):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    if str(v)=='-':v=None
    if str(d)=='-':d=None
    if all_files and not v:raise ValueError('全库复验需提供私库')
    def grab(n,fp):return read(ROOT/f'rail-{n}-304.csv',fp)
    edits=grab('edits','76fae175774a07825889317da9a8eabec4c66a01cdbd17d1f6c583afa6cb3d67')
    records=grab('lines','e45c3d7cd257b8886bd6b7dde712656aedeacf008e5e5be6523c9f691e0697cd')
    chapters=grab('parts','43e15ff09232a8d14237c9418285057098e458a341473c9fdb68ab053a254803')
    comp=grab('project','2570d0841ea03c97d73fb99a762bef8b29bb8121ad4762e77e2a2400c1464f0f')
    def subset(rows,k):return [r for r in rows if r['编号']==k]
    def one(f,k):
        row,=subset(read(f),k)
        return row
    prod={r['编号']:r for r in read(p/'production/list.csv')}
    assert prod['S0009-SP']['已生成音频']=='是' and '1/1'in prod['S0009-SP']['制作范围']
    assert all(prod[j]['已生成音频']=='是'for j in ('1001','2003','2211','S0793'))
    sp=(c/'text/S0009-SP/manuscript.txt').read_bytes()
    assert sha(sp)==SP and one(c/'chapters-028.csv','S0009-SP')['来源'].endswith('#pid532667155')
    assert one(c/'catalog.csv',K)['存本SHA256']==ORIG
    parts=prior(v) if v else None
    for k,(name,a,z,start,end) in BOOKS.items():
        n,m,ne,h,fp=H[k]
        if d:
            book=d/k;dest=book/'分章';b=(book/'02 整理正文.txt').read_bytes()
            table=read(book/'目录.csv')
            meta=[one(book/'来源与校记.csv',k)]
        else:
            book=c/'text'/k;dest=book/'chapters';b=(book/'manuscript.txt').read_bytes()
            table=subset(read(c/'chapters-304.csv'),k)
            meta=[one(c/f,k)for f in ('ready.csv','catalog.csv')]
            item=one(c/'text/index.csv',k)
            assert item['选本SHA256']==h and item['来源']==url(a)
            assert prod[k]['版本指纹']==h[:12]
        assert all(r['署名']==AUTHOR and r['作品']==BOOK+'·'+name and r['存本SHA256']==h and r['来源']==url(a)for r in meta)
        pieces=[(dest/f'{j:03}.txt').read_bytes()for j in range(1,z-a+2)]
        assert len(pieces)==len(list(dest.glob('*.txt')))and b''.join(pieces)==b
        same(directory(k,pieces),table)
        s=norm(b.decode())
        assert count(b)==n and len(s)==m and sha(b)==h and len(b.splitlines())==end-start+1
        assert not re.search('[□�]|待续|未完|唱|歌',b.decode())
        old={};ed=[]
        for i,u in enumerate(pieces,a):
            old[i]=restore(k,i,u,edits)
            fixed,log=fix(k,i,old[i]);ed.extend(log)
            assert fixed==u
            if parts:assert old[i]==parts[i]
            assert len(old[i].splitlines())==real(i+1)-real(i)-1
            for t in u.decode().splitlines():
                assert re.fullmatch('(?:“”)*',''.join(re.findall('[“”]',t)))
                assert t.count('（')==t.count('）')
        assert sha(b'\n'.join(old.values()))==fp
        assert len(ed)==ne
        same(ed,subset(edits,k));same(lines(k,old),subset(records,k));same(data(k,old,p),subset(chapters,k))
        lineset=b.decode().splitlines()
        assert len([a for a in lineset if a])==len(set(a for a in lineset if a))
        assert b.count(b'*')==(3 if a==5 else 1)
        assert re.findall(r'\d+X+',b.decode())==([] if a==5 else ['11XX','12XX','10XX'])
        hits=subset(comp,k);assert len(hits)==9 and max(int(x['最长连续同文'])for x in hits)<=7
        same(refs(k,s,p,v),hits if v else hits[:len(REFS)])
        if all_files:
            results,stats=project(b,v,k)
            assert not results and sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    if v:
        lib=v/'library';raw,=(lib/'临高启明同人官坛三辑/分书/S0009 临高铁路二三事/附录').glob('*.txt')
        assert sha(raw.read_bytes())=='92ec44a8a635de5bdf3b87951d7a4157f5f01c57e68b53695e0c5d8e997b68fd'
        assert [(i,j,l,r)for i,(x,y)in enumerate(zip(raw.read_text().splitlines(),sp.decode().splitlines(),strict=True),1)for j,(l,r)in enumerate(zip(x,y,strict=True),1)if l!=r]==[(19,34,'“','”')]
        assert read(lib/'临高启明同人官坛四辑/铁路分帖对照.csv')==read(p/'sources/railway-crosswalk.csv')
        for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            t=(v/'records/audio'/f).read_text()
            assert not any(word in t for word in (BOOK,AUTHOR,'柳晴川','修路风波','通勤改善计划','省港铁路')),f
    print('S0009-05、S0009-11共9件19722字，24处引号可逆，旧帖与作品馆双址核合。', '私档和项目分集'if v else'纯公库', '重核3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(description='私库 补遗库 [原书库占位 [暂存目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    for name in ['private','public']:a.add_argument(name,type=Path)
    for name in ['original','stage']:a.add_argument(name,nargs='?',type=Path)
    a.add_argument('--all',action='store_true')
    q=a.parse_args()
    verify(q.private,q.public,q.original,q.stage,q.all)
