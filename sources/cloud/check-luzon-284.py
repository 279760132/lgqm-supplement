import csv,html,re,hashlib,json,unicodedata,subprocess,gzip
from pathlib import Path
from urllib.parse import quote
K='2675';CHILD='2675-03';AUTHOR='周围'
NAME='祖先的土地与神话·吕宋的故事'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
FILE='data/wikitext/祖先的土地与神话.txt'
HASH='bbe2d68c74312dbd32ce7e2d6178bcda1e32fcc9c9b2537a86ddb7626a931982'
OLD='373af0d643b8765bdbdcacee2a0eb82a6fca5f7e2858d3fdd4992ab7f4dccae2'
BASE='127eaada52e066be42686d8304f70de7c748e79f6990b5af225d2ca14c283d65'
H='7aa95c1ac18bde8242a916a8603c036499655cb6935c3340d55f65bc0e8af288'
M='6af52f720fbaf9c29f30f0e3a776d6a9576af9d4ac34c90c9e8ef09781533c95'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
NF='content/beichao/776360.md'
NORTH='20665ef1cb6f2d60d4e330d9172238aa3f772b6e23fbc3f0ac2f2a9b6b9dadeb'
SNAP='45970de45143a335df79c029c32acb2cfe9d18e3cd377c23d35e50d642565255'
WIKI='9af25bbb6912448b929cf1eff901f46155e8ea66cd56654ad9b56d68da53f86b'
def url(a,b):return f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(FILE)}#L{a}-L{b}'
def northlink(a,b):return f'https://github.com/lzjluzijie/beichao/blob/{NR}/{NF}#L{a}-L{b}'
def unpack(b,fp):
    assert sha(b)==fp
    return [b'']+b.splitlines(keepends=True)
def rebuild(private):
    data=unpack((private/'cloud/092/2675/02 整理正文.txt').read_bytes(),HASH)
    b=b''.join(data[141:248]);assert sha(b)==H
    return [b]
def directory(pieces):
    b,=pieces
    yield [CHILD,1,'三、吕宋的故事',1,107,count(b),sha(b),url(247,354)]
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
PUB=['2384','2163','S0801','2205','S0727-01']
PRIV={'2844-R':'cloud/036/2844-R/02 整理正文.txt','S0795':'cloud/033/S0795/02 整理正文.txt','S0727':'cloud/006/S0727/02 整理正文.txt','2435':'cloud/040/2435/02 整理正文.txt','2665':'library/临高启明同人底稿续校/主线可开工/2665 石城银矿/02 正文.txt'}
PIDS={12414654:'a75d769062904b5615395ac1bcf09f4eeb8fc71d5fc0b201c3404a9ab4402f10',12571290:'2631ce8c668dad6234ec74713db76dd9c37ba882ce18839d8aa01e97b40a289e',12572753:'c78822b5f7ce46b721169bca3ef07f530cffbe1b988dad848a867ca92afa985f',12572832:'54963ac45fb5f6dadc8ca11241ee1483de4982c39acde303dd1fb1b8606af1bb'}
def thread(path):
    with gzip.open(path,'rb')as g:
        for line in g:
            if b'776360'not in line:continue
            r=json.loads(line)
            if str(r['tid'])!='776360':continue
            ps={int(x['pid']):x for x in r['posts']}
            assert {j:sha(ps[j]['content'].encode()) for j in PIDS}==PIDS
            assert ps[12414654]['uid']==ps[12571290]['uid']==ps[12572832]['uid']!=ps[12572753]['uid']
            return ps
    raise ValueError('缺776360')
def witness(ps):
    for j,a,b,u in [(12414654,10,16,'首帖作者说明'),(12571290,526,528,'第三章全帖'),(12572753,532,534,'读者指出年代与人物错置'),(12572832,538,544,'同署回应，未给替文')]:
        yield [CHILD,776360,j,ps[j]['post_time'],u,PIDS[j],northlink(a,b)]
def compare(v0,s,key,seq,title,a,b):
    y=norm(v0.decode('utf-8-sig'))
    p,q,m=longest(s,y)
    return [CHILD,key,seq,title,a,b,sha(v0),len(y),p,q,m,sha(s[p:p+m].encode())]
def refs(s,p,v):
    c=p/'sources/cloud'
    cat={r['编号']:r for r in read(c/'catalog.csv')}
    for k in PUB+(list(PRIV) if v else []):
        y=((c/'text'/k/'manuscript.txt') if k in PUB else (v/PRIV[k])).read_bytes()
        assert sha(y)==cat[k]['存本SHA256']
        yield compare(y,s,k,'全稿',cat[k]['作品'],1,len(y.splitlines()))
    if not v:return
    audio=v/'records/audio'
    rec=read(audio/'八部制作清单.csv');back=read(audio/'八部备份核验.csv')
    for key,name,total in [('2695','竹域养马场',23),('2844','阶梯计划',48)]:
        ep=[r for r in rec if r['卷号']==key]
        ar=[r for r in back if r['书名']==name]
        assert [int(r['分集'])for r in ep]==[int(r['集号'])for r in ar]==list(range(1,total+1))
        assert [r['分集名']for r in ep]==[r['分集名']for r in ar]and all(AUTHOR in r['作者']for r in ep)
        folder=v/'library/临高启明同人底稿续校/主线可开工'/(key+' '+name)
        raw=(folder/'02 正文.txt').read_bytes()
        core=ep[:22]if key=='2695'else ep
        assert all(z['底稿SHA256']==sha(raw)for z in core)
        seq=raw.splitlines(keepends=True);titles=[z.decode().strip()for z in seq]
        boundaries=[titles.index(z['原题'])for z in core]+[len(seq)]
        assert boundaries[0]==(0 if key=='2695'else 2)and boundaries==sorted(set(boundaries))
        if key=='2844':assert titles[:2]==['旧版','']
        for e,a,b in zip(core,boundaries[:-1],boundaries[1:],strict=True):
            yield compare(b''.join(seq[a:b]),s,key,e['分集'],e['分集名'],a+1,b)
        if key=='2695':
            ann=(folder/'03 附录.txt').read_bytes()
            assert sha(ann)==ep[-1]['底稿SHA256']
            yield compare(ann,s,key,23,ep[-1]['分集名'],1,len(ann.splitlines()))
def rawwiki(o):
    return unpack(subprocess.check_output(['git','-C',o,'show',REV+':'+FILE]),WIKI)
def northdata(north):
    return unpack(subprocess.check_output(['git','-C',north,'show',NR+':'+NF]),NORTH)
NOTES={1:'北朝独立发文，原题保留章次',3:'第三章起始月份',5:'黄冘抵达菲律宾',7:'黄宗洛出面接待，与黄冘分清',31:'生藩与熟藩，后文有番字异写，照存',45:'说明此行要验收传说',61:'人物与朝代有误，北朝12572753指出，12572832回应未给替文',63:'承前谈周武王，原答话相连，不补说话人',75:'转述伪托材料',83:'叙述者交代故事来历',87:'56列左括号无配对。苗语小括号自合，建议在122列后暂收外层释义，不改底稿',91:'原作蚩尤皇帝大战，保留皇字',95:'叙及海军测绘',101:'棉兰岛，后有棉兰老岛异写',103:'苏禄岛结果',107:'以棉兰老岛任务失败与信仰变迁收束'}
def lines(b,wl=None,nb=None,raw=None):
    ll=unpack(b,H);assert len(ll)==108 and all(ll[i]==b'\n'for i in range(2,107,2))
    at=0
    for i in range(1,108,2):
        x=ll[i].decode().rstrip('\n');j=247 if i==1 else 247+i
        if wl:assert wl[j].decode().rstrip('\n')==('=='+x+'==' if i==1 else x)
        y='**'+x+'**' if i==1 else x
        if nb:assert nb[at:at+len(y)]==y
        if raw:assert x in raw
        yield [CHILD,i,i+140,i+178,i+180,j,at+1,at+len(y),sha(ll[i]),NOTES.get(i,''),url(j,j)]
        at+=len(y)
    assert at==4328
    if nb:assert at==len(nb)
ROOT=Path(__file__).resolve().parent
def verify(v,p,o=None,d=None,all_files=False,north=None,post_file=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    src=read(ROOT/'luzon-lines-284.csv','e3fd1286fc100c62fcce5effe7678e907e1f3305f07376bed091a9abeeef8bd2')
    comp=read(ROOT/'luzon-project-284.csv','e00aa4fe4017b257c721e30688883a10135509e16507d21f6004d1a306c34f56')
    posts=read(ROOT/'luzon-posts-284.csv','7c51663d50753e144d1a94845ba0de1d2dcbc4206fe32bb3eedd38299191289b')
    mother=select(c/'chapters-092.csv',K)[2]
    assert mother['SHA256']==H and mother['分件名']=='三、吕宋的故事' and mother['来源']==url(247,354)
    wit=one(c/'history-092.csv',K)
    assert wit['旧页SHA256']==WIKI and wit['续校SHA256']==BASE
    assert one(c/'editions-092.csv',K)['整理SHA256']==HASH
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert all(production[k]['已生成音频']=='是'for k in ['2695','2844'])
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-284.csv')
        for table in ['ready.csv','catalog.csv']:
            item=one(c/table)
            assert item['存本SHA256']==H and item['署名']==AUTHOR and item['分类']=='A'
            assert item['来源']==url(247,354)
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==url(247,354)
        assert production[CHILD]['版本指纹']==H[:12]
    else:
        root=Path(d);dest=root/'分章';b=(root/'02 整理正文.txt').read_bytes()
        chapter_rows=read(root/'目录.csv')
        item=one(root/'来源与校记.csv')
        assert item['存本SHA256']==H and item['来源']==url(247,354)
    assert len(list(dest.glob('*.txt')))==1
    assert (dest/'001.txt').read_bytes()==b and sha(b)==H and count(b)==4310
    same(directory([b]),chapter_rows)
    s=norm(b.decode());assert len(s)==3797 and sha(s.encode())==M
    ll=['']+b.decode().splitlines()
    assert len(ll)==108 and '三、吕宋的故事'==ll[1]and '神话传播任务以失败告终'in ll[107]
    for i,w in [(45,'验收'),(61,'大禹建立了商朝'),(87,'格蚩爷老'),(91,'蚩尤皇帝大战')]:assert w in ll[i]
    assert [(i,x) for i,x in enumerate(ll[87],1)if x in '（）']==[(56,'（'),(71,'（'),(99,'）')]
    assert ll[87][118:122]=='英雄之意'
    for i,x in enumerate(ll):
        for a,z in ('“”','（）','()','‘’','《》'):assert x.count(a)-x.count(z)==int(i==87 and a=='（')
    assert not re.search('[□*�]|[Xx×]{2,}|待续|未完|唱|歌',b.decode())
    assert s[1412:1443]==s[2540:2571]and s[1412:1443]in norm(ll[51])and s[2540:2571]in norm(ll[95])
    assert len(set(x for x in ll if x))==54
    if str(v)=='-':v=None
    if not o or str(o)=='-':o=None
    same(refs(s,p,v),comp if v else comp[:len(PUB)])
    wl=rawwiki(o) if o else None
    nl=northdata(north)if north else None
    if post_file:
        ps=thread(post_file)
        same(witness(ps),posts)
        raw=html.unescape(re.sub(r'<[^>]+>','',ps[12571290]['content']))
        assert ''.join(raw.split())==''.join(b.decode().split())
    else:raw=None
    if wl:
        assert AUTHOR in wl[7].decode() and '未完结'in wl[26].decode()and b'776360'in wl[8]
        assert wl[364].strip()==b'</div>'and not any(x.strip()for x in wl[355:364])
    if nl:
        assert AUTHOR in nl[526].decode()and AUTHOR in nl[538].decode()
        assert '大禹建立了商朝'in nl[534].decode() and '我瞎了'in nl[544].decode()
        assert sha(b''.join(nl[526:531]))==SNAP
    nb=nl[528].decode().rstrip('\n')if nl else None
    if v:
        base=v/'cloud/092/2675'
        assert rebuild(v)==[b] and (base/'分章/003.txt').read_bytes()==b
        old=unpack((base/'00 存本.txt').read_bytes(),BASE)
        assert b''.join(old[179:])==b
        hist=unpack((v/'library/临高启明同人底稿总集/历史底稿/26xx/2675 祖先的土地与神话.txt').read_bytes(),OLD)
        assert hist[:20]+hist[22:]==old and hist[21].decode().strip()=='〔图注  〕' and b''.join(hist[181:])==b
        wl=unpack((base/'对照/旧页原档.txt').read_bytes(),WIKI)
        nb=unpack((base/'对照/北朝776360-526.txt').read_bytes(),SNAP)[3].decode().rstrip('\n')
        for j,r in enumerate(select(c/'annex-092.csv',K),1):
            assert sha((base/'附录'/f'{j:03}.txt').read_bytes())==r['SHA256']
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            text=(rec/name).read_text()
            assert not any(w in text for w in '祖先的土地 吕宋的故事 黄冘 黄宗洛 776360 12571290'.split()),name
        if all_files:
            hits,stats=project(b,v)
            assert hits==[[CHILD,K,'1','祖先的土地与神话',0,6328,3797,1,107,M,OLD]]
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    same(lines(b,wl,nb,raw),src)
    print('2675-03 吕宋的故事4310字，54个非空行一致。','母档及71集'if v else'公开选本','旧页'if o else'','北朝'if north else'','四条原帖'if post_file else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true');args.add_argument('--north',type=Path);args.add_argument('--threads',type=Path)
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all,a.north,a.threads)
