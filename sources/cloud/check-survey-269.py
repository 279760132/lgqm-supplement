import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
from urllib.parse import quote
K='2772';CHILD='2772-06';AUTHOR='王企益与张筱奇 / 王企益'
NAME='蓝色航迹·苗法鲁的日记'
TITLE='第六节 苗法鲁的日记'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
FILE='data/wikitext/蓝色航迹.txt'
HASH='32491b39aba5ade708cb064aeef0bff3611e3276a6305c8277c3d3544a91400a'
OLD='05c1910bbf7da18bdd8d7acd3b460806c2d1a2439a9236abe2eecae5b51a9cd5'
H='4dc59142ffca8b9291018e2e7302bf7d6e4dde1cbb4178f183a1d43acb7e35e9'
M='ec7393af8d2060f2e25189858b0cb977cc20bba5d01ec6f14ac46d240886b154'
SNAP='160854b72fe14d3fc74c6f8b02f07679828f92c10951087efbf81e3e788f6043'
WIKI='11c812a9bc397058808f4fe48a533402e828b12abfc11bfa957f9aa74b3ad13f'
SNAPLINK='https://web.archive.org/web/20230129060205/https://lgqm.huijiwiki.com/wiki/'+quote('蓝色航迹')
URL=SNAPLINK+'#'+quote(TITLE.replace(' ','_'))
ZH='https://zhuanlan.zhihu.com/p/107189532'
def url(a,b):return f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(FILE)}#L{a}-L{b}'
def unpack(b,fp):
    assert sha(b)==fp
    return [b'']+b.splitlines(keepends=True)
def rebuild(private):
    data=unpack((private/'cloud/167/2772/02 整理正文.txt').read_bytes(),HASH)
    v=b''.join(data[229:260]);assert sha(v)==H
    return [v]
def directory(pieces):
    v,=pieces
    yield [CHILD,1,TITLE,1,len(v.splitlines()),count(v),sha(v),URL]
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
NODEFP='26c47109c5b9e754c4230dd06c96fb148a960bec34cf667bfb2617977cb6c818'
BASEFP='ce49dc32e4d0935cda939e871a691c05650ba2037debce10fd90cf1b47f032e7'
AIDX=[618,619,*range(622,650),651]
OIDX=[523,525,*range(529,562,2),*range(562,585,2)]
XIDX=list(range(461,522,2))
def oldwiki(o):
    return unpack(subprocess.check_output(['git','-C',o,'show',REV+':'+FILE]),WIKI)
def dewiki(z):
    t=z.decode().strip()
    if t.startswith('==='):return t.strip('=')
    if t.startswith("'''"):return t.strip("'")
    if t.startswith('{{向右对齐|'):return t.split('|',1)[1].removesuffix('}}')
    return t
def snapshot(q):
    return unpack(q.read_bytes(),SNAP)
def dehtml(z):return html.unescape(re.sub('<[^>]+>','',z.decode())).strip()
def previous(i,t):
    if i==1:return '中国南海（7）'
    if i==31:return '----苗法鲁'
    return t
def details(b,v=None,wl=None,sl=None):
    if v:
        old=unpack((v/'library/临高启明同人底稿总集/历史底稿/27xx/2772 蓝色航迹.txt').read_bytes(),OLD)
        d=v/'cloud/167/2772'
        base=unpack((d/'00 存本.txt').read_bytes(),BASEFP);assert b''.join(base[230:261])==b
        nb=(d/'旧页节点.json').read_bytes();assert sha(nb)==NODEFP
        nodes=json.loads(nb)
        assert len(nodes)==678 and len([z for z in nodes if 618<=z[0]<=651])==30
        by={z[0]:z[4]for z in nodes}
        assert by[618]==TITLE and by[654].startswith('第七节')
        assert b''.join((by[j]+'\n').encode()for j in by if 618<=j<=651)==b
        assert b==(d/'分章/007.txt').read_bytes()
    if wl:
        assert '王企益'in wl[13].decode()and'王企益与张筱奇'in wl[34].decode()
        assert ZH in wl[28].decode()and '3751'in wl[35].decode()
        assert '同人注释start'in wl[527].decode()and'同人注释end'in wl[585].decode()
        assert [i for i in range(523,586)if i not in(527,585) and wl[i].strip()]==OIDX
    if sl:
        assert ZH in sl[314].decode()and TITLE in sl[314].decode()
        assert 'id="'+TITLE.replace(' ','_')+'"' in sl[618].decode()
        assert '王企益与张筱奇'in sl[301].decode()and'王企益'in sl[302].decode()
        assert all('第三节'in sl[i].decode()for i in (310,311))
        assert '第七节'in sl[654].decode()
        assert all(not dehtml(sl[i])for i in (620,621,650,652,653))
    for i,(z,a,o,x)in enumerate(zip(b.splitlines(keepends=True),AIDX,OIDX,XIDX,strict=True),1):
        t=z.decode().rstrip('\n');prev=previous(i,t)
        if v:assert old[x].decode().strip()==prev
        if wl:assert dewiki(wl[o])==prev
        if sl:assert dehtml(sl[a])==t
        why={1:'同一原帖改题，用第六节',11:'两版同为双句号，停顿一次',13:'外文短语及原标点保留',19:'原快照同一段跨两行',20:'接上行，仅叙述战歌',21:'叙述战歌，没有引唱',31:'依新版签名横线'}.get(i,'同文')
        yield [CHILD,i,228+i,229+i,a,o,x,sha(z),sha(prev.encode()),why,url(o,o)]
def compare(v0,s,key,seq,title,a,b):
    y=norm(v0.decode('utf-8-sig'))
    p,q,m=longest(s,y)
    return [CHILD,key,seq,title,a,b,sha(v0),len(y),p,q,m,sha(s[p:p+m].encode())]
def project_rows(s,v):
    audio=v/'records/audio'
    ep=[row for row in read(audio/'八部制作清单.csv')if row['卷号']=='2148']
    assert [int(z['分集'])for z in ep]==list(range(1,96))
    assert all('王企益与张筱奇'in z['作者']and'王企益'in z['作者']for z in ep)
    folder=v/'library/临高启明同人底稿续校/主线可开工/2148 人到中年'
    raw=(folder/'02 正文.txt').read_bytes();ann=(folder/'03 附录.txt').read_bytes()
    assert all(z['底稿SHA256']==sha(raw) for z in ep[:-1])and sha(ann)==ep[-1]['底稿SHA256']
    seq=raw.splitlines(keepends=True);titles=[z.decode().strip()for z in seq]
    boundaries=[titles.index(z['原题'])for z in ep[:-1]]+[len(seq)]
    assert boundaries[0]==0 and boundaries==sorted(set(boundaries))
    for e,a,b in zip(ep[:-1],boundaries[:-1],boundaries[1:],strict=True):
        yield compare(b''.join(seq[a:b]),s,'2148',e['分集'],e['分集名'],a+1,b)
    yield compare(ann,s,'2148','95',ep[-1]['分集名'],1,len(ann.splitlines()))
    lib=v/'library/临高启明同人底稿总集'
    for r in read(lib/'底稿索引.csv'):
        if r['卷号']!='2008' or r['原序']!='12' or r['分类']=='同文索引':continue
        q=(lib/r['文件']).read_bytes();assert sha(q)==r['SHA256']
        yield compare(q,s,'2008','12'if r['分类']=='正文'else'18',r['篇名'],1,len(q.splitlines()))

ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,archive=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    table=read(ROOT/'survey-lines-269.csv','7c2b98ec7116d933b46dc6925e34d9b12529c66298df05e981b945a9659668d9')
    comparison=read(ROOT/'survey-project-269.csv','aaf1fedd06ce8ced31bd6a0164bda37b6a4cdc853fe69baff39cd616a0013825')
    evidence=one(c/'witness-167.csv',K)
    assert evidence['响应SHA256']==SNAP and evidence['修订']=='30934' and evidence['快照']==SNAPLINK
    assert evidence['旧稿SHA256']==OLD
    pt,=[z for z in select(c/'origins-167.csv',K)if z['原发入口']==ZH]
    assert pt['行']=='314'and pt['题名']=='蓝色航迹 第一章 '+TITLE
    production={r['编号']:r for r in read(p/'production/list.csv')}
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-269.csv')
        for table0 in ['ready.csv','catalog.csv']:
            item=one(c/table0)
            assert item['存本SHA256']==H and item['署名']==AUTHOR and item['分类']=='A'
            assert item['来源']==URL
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==URL
        assert production[CHILD]['版本指纹']==H[:12]
    else:
        root=Path(d);dest=root/'分章';b=(root/'02 整理正文.txt').read_bytes()
        chapter_rows=read(root/'目录.csv')
        item=one(root/'来源与校记.csv')
        assert item['存本SHA256']==H and item['来源']==URL
    assert len(list(dest.glob('*.txt')))==1
    assert (dest/'001.txt').read_bytes()==b and sha(b)==H and count(b)==2802
    same(directory([b]),chapter_rows)
    s=norm(b.decode());lines=['']+b.decode().splitlines()
    assert len(s)==2570 and len(lines)==32 and sha(s.encode())==M
    assert lines[1]==TITLE and lines[2].startswith('1637年3月18日 星期三') and lines[31]=='—— 苗法鲁'
    assert lines[11].endswith('。。')and all('战歌'in lines[i]for i in(20,21))
    assert not re.search(r'[xX]{2,}|[＊*□�]',b.decode())
    assert len(set(map(norm,lines[1:])))==31
    for line in lines:
        for lr in ['“”','‘’','（）','()','《》','「」','【】']:
            balance=0
            for ch in line:
                balance+=(ch==lr[0])-(ch==lr[1])
                assert balance>=0
            assert balance==0
    mother=select(c/'chapters-167.csv',K)
    assert len(mother)==14 and mother[6]['SHA256']==H and mother[6]['分件名']==TITLE
    assert mother[6]['起行']=='229'and mother[6]['止行']=='259'
    assert mother[5]['分件名'].startswith('第五节')and mother[7]['分件名'].startswith('第七节')
    assert len(select(c/'annex-167.csv',K))==5
    assert production['2148']['已生成音频']=='是'and '95/95'in production['2148']['制作范围']
    assert production['2008']['已生成音频']=='是'
    assert len(comparison)==97 and max(int(x['最长连续同文'])for x in comparison)==7
    assert [z['分集']for z in comparison if z['对照号']=='2148']==[str(i)for i in range(1,96)]
    wl=oldwiki(o)if o and str(o)!='-'else None
    sl=snapshot(archive)if archive else None
    same(details(b,v if str(v)!='-'else None,wl,sl),table)
    if str(v)!='-':
        assert rebuild(v)==[b]
        same(project_rows(s,v),comparison)
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            raw=(rec/name).read_text()
            assert not any(w in raw for w in '苗法鲁 蓝色航迹 齐冬岛 107189532 远望号'.split()),name
        vids=read(rec/'逐集视频.csv')
        assert {r['分P']for r in vids if r['卷号']=='2008'and '变数'in r['标题']}=={'12','18'}
        ar=[x for x in read(rec/'八部备份核验.csv') if x['书名']=='人到中年']
        assert len(ar)==95 and {int(x['集号'])for x in ar}==set(range(1,96))
        for item in select(c/'annex-167.csv',K):
            assert sha((v/'cloud/167/2772/附录'/f"{int(item['顺序']):03}.txt").read_bytes())==item['SHA256']
        if all_files:
            hits,stats=project(b,v)
            assert hits==[[CHILD,K,'1','蓝色航迹',9,16559,2561,2,31,'a84ad22b06641bf1db2533a9017ce51d7cbce4267c7635c62458b4a6a14d301e',OLD]]
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    print('2772-06 日记2802字，31行，同版入口与分章一致。', '母档与97件对照'if str(v)!='-'else'公开选本','原库'if wl else'','快照'if sl else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--archive',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.archive)
