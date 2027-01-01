import csv,html,re,hashlib,json,unicodedata,subprocess
from pathlib import Path
from urllib.parse import quote
K='2342';CHILD='2342-10';AUTHOR='always红领巾'
NAME='屠瑶瑶在临高·乡客'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
FILE='data/wikitext/屠瑶瑶在临高.txt'
HASH='5b32522f5e7e17fd75557e7c6fb97868d5d6b5539a70c6b7ad0cdf5ca7ac6403'
OLD='cc0e49ed4ded1d3ae1e640e19beada4856a0bfbb13f7fe8918faef8b85968dd2'
PRE='39e5c63ffed96b8dfa7d773e62b1e3dcd521aed13b4f7ae908c1da36cc3b6729'
H='ce853e4cb79fce69a4bd3e1194f4f496a137eb08f8cde5c00f9edda4c2bed005'
M='d265f773c4df5d7fa84d4298710a4bc07119eab3daf7621a8e125149ab07f6f7'
WIKI='0329abe884b74a548bd3a38eb52b5ad0c7cb65c83db89a99c453ae46161c7bae'
def url(a,b):return f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(FILE)}#L{a}-L{b}'
def unpack(b,fp):
    assert sha(b)==fp
    return [b'']+b.splitlines(keepends=True)
def rebuild(private):
    data=unpack((private/'cloud/030/2342/02 整理正文.txt').read_bytes(),HASH)
    b=b''.join(data[267:310]);assert sha(b)==H
    return [b]
def directory(pieces):
    b,=pieces
    yield [CHILD,1,'乡客',1,43,count(b),sha(b),url(405,453)]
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
PUBLIC=['2734','2450','S0746','2742','2917','2114','2160','2160-02']
PRIVATE={'2117':'025','2264':'022','S0677':'148','2804':'088','2720':'087','2160-01':'090','2588':'095','S0897':'151'}
def refrow(s,k,title,feature,location,v):
    y=norm(v.decode('utf-8-sig'));a,b,m=longest(s,y)
    return [CHILD,k,title,feature,location,sha(v),len(y),a,b,m,sha(s[a:a+m].encode())]
def refs(s,p,v,o):
    c=p/'sources/cloud'
    cat={r['编号']:r for r in read(c/'catalog.csv')}
    for k in PUBLIC:
        y=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(y)==cat[k]['存本SHA256']
        yield refrow(s,k,cat[k]['作品'],'关联署名',f'text/{k}/manuscript.txt',y)
    seq={f'{i:04}':i for i in range(1,16)}
    seq.update({'8004':16,'8004.01':17,'0014.02':18,'8004.02':19})
    record={};vid={}
    if v:
        r=v/'records/audio'
        record={i['阅读地址'].rsplit('/',1)[1][:-3]:i for i in read(r/'底稿对照.csv') if i['卷号']=='2015' and '/content/2015/'in i['阅读地址']}
        vid={int(i['分P']):i['标题']for i in read(r/'逐集视频.csv') if i['卷号']=='2015'}
        assert len(record)==23 and set(vid)==set(range(1,20))
    for name in [*seq,'0014.01','0011.01','8004.03','0003.01']:
        u=(p/'content/2015'/(name+'.md')).read_text()
        title,body=u.split('\n# ',1)[1].split('\n\n',1)
        y=(body.strip()+'\n').encode()
        if v:
            assert record[name]['SHA256']==sha(y),name
            if name in seq:assert title.split('节选-')[-1] in vid[seq[name]],name
        feature='分P'+str(seq[name])if name in seq else'另存异文及附录'
        yield refrow(s,'2015',title,feature,f'../../content/2015/{name}.md',y)
    if v:
        for k,tag in PRIVATE.items():
            y=(v/'cloud'/tag/k/'02 整理正文.txt').read_bytes()
            assert sha(y)==cat[k]['存本SHA256']
            yield refrow(s,k,cat[k]['作品'],'关联署名',f'第{tag}批',y)
    if o:
        name='data/wikitext/读书人的新生命.txt'
        y=subprocess.check_output(['git','-C',o,'show',REV+':'+name])
        if v:
            r,=[i for i in read(v/'records/audio/底稿对照.csv') if i['卷号']=='2015' and i['分类']=='合订本']
            assert sha(y)==r['SHA256']
        yield refrow(s,'2015','读书人的新生命','历史合订本',f'https://github.com/lzjluzijie/lgqm/blob/{REV}/{quote(name)}',y)
def rawwiki(o):
    return unpack(subprocess.check_output(['git','-C',o,'show',REV+':'+FILE]),WIKI)
NOTES={1:'知乎题录第十题，保留原题，整篇只此一件',3:'客栈招徕客人，接第九篇开业后',5:'海阳米商因会馆无空位到店',7:'陈连海出面交涉',9:'交涉后登记，髨照原字',11:'从没没有，叙述层叠字。没建议读一次',19:'邀请请，叙述层叠字。请建议读一次。同段俗语不涉及引唱',23:'右引号后整段括注为原文，叙述者插话，与服务员话语分开',27:'介绍完毕退场',29:'看看看看系商人感叹，建议按两次看看分读，保留急切语气',37:'我不娶她她说不定，前一她作宾语，后一她为主语，两字间稍停',41:'商定稍后吃饭',43:'以陈连海的议论作结，以下无正文'}
def lines(b,wl=None):
    ll=unpack(b,H)
    assert len(ll)==44
    assert all(ll[i]==b'\n'for i in range(2,44,2))
    for i in range(1,44,2):
        j=405 if i==1 else i+405
        x=ll[i];w=b'=='+x.rstrip(b'\n')+b'==\n'if i==1 else x
        if wl:assert wl[j]==w
        yield [CHILD,i,i+266,i+270,j,count(x),sha(x),sha(w),NOTES.get(i,''),url(j,j)]
ROOT=Path(__file__).resolve().parent
ANN='f6927e90adee4a1c79208d4dfd7bd33a99de66c1d1540dca36cd5435bb16cc2d'
def verify(v,p,o=None,d=None,all_files=False):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    def select(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        item,=select(path,k);return item
    src=read(ROOT/'guests-lines-275.csv','8ff3e32fc211ea73e9bb572d5a92a84736514298476113cbd3ace9895f118a66')
    comp=read(ROOT/'guests-project-275.csv','2eeaa98fba87bb77746b9944fed5e7a50ed3bdd12f842f3175af285c6adfa08e')
    assert one(c/'annex-030.csv',K)['SHA256']==ANN
    mother=select(c/'chapters-030.csv',K)[9]
    assert mother['SHA256']==H and mother['分件名']=='乡客'
    production={r['编号']:r for r in read(p/'production/list.csv')}
    assert all(production[k]['已生成音频']=='是'for k in ['2015','2917'])
    if d is None or str(d)=='-':
        root=c/'text'/CHILD;dest=root/'chapters';b=(root/'manuscript.txt').read_bytes()
        chapter_rows=select(c/'chapters-275.csv')
        for table in ['ready.csv','catalog.csv']:
            item=one(c/table)
            assert item['存本SHA256']==H and item['署名']==AUTHOR and item['分类']=='A'
            assert item['来源']==url(405,453)
        item=one(c/'text/index.csv')
        assert item['选本SHA256']==H and item['来源']==url(405,453)
        assert production[CHILD]['版本指纹']==H[:12]
    else:
        root=Path(d);dest=root/'分章';b=(root/'02 整理正文.txt').read_bytes()
        chapter_rows=read(root/'目录.csv')
        item=one(root/'来源与校记.csv')
        assert item['存本SHA256']==H and item['来源']==url(405,453)
    assert len(list(dest.glob('*.txt')))==1
    assert (dest/'001.txt').read_bytes()==b and sha(b)==H and count(b)==3952
    same(directory([b]),chapter_rows)
    s=norm(b.decode());assert len(s)==3544 and sha(s.encode())==M
    ll=['']+b.decode().splitlines()
    assert len(ll)==44 and '乡客'==ll[1] and '海阳米商' in ll[5] and '陈连海' in ll[43]
    for i,w in [(11,'从没没有'),(19,'邀请请'),(29,'看看看看'),(37,'她她')]:assert w in ll[i]
    for x in ll:
        for a,z in ('“”','（）','()','‘’','《》'):assert x.count(a)==x.count(z)
    assert not re.search('[□*�]|[Xx×]{2,}|待续|未完',b.decode())
    if str(v)=='-':v=None
    if not o or str(o)=='-':o=None
    same(refs(s,p,v,o),comp[:31]+(comp[31:39]if v else [])+(comp[39:]if o else []))
    wl=rawwiki(o)if o else None
    same(lines(b,wl),src)
    if wl:
        assert AUTHOR in wl[16].decode() and '未完结'in wl[35].decode()
        assert 'https://zhuanlan.zhihu.com/p/35964497 屠瑶瑶在临高—乡客'in wl[26].decode()
        assert '自立'in wl[385].decode()and wl[402].strip()==b'</div>' and wl[453].strip()==b'</div>'
        assert all(not z.strip()for z in wl[449:453])
        assert sha(wl[64]+b'\n'+wl[360])==ANN
        assert b'\n\n'.join([wl[405].strip().strip(b'='),*[x.rstrip(b'\n') for x in wl[408:453]if x.strip()]])+b'\n'==b
    if v:
        base=v/'cloud/030/2342'
        assert rebuild(v)==[b] and (base/'分章/010.txt').read_bytes()==b
        assert sha((base/'附录/001.txt').read_bytes())==ANN
        old=unpack((base/'00 存本.txt').read_bytes(),HASH)
        assert b''.join(old[267:])==b and 'XXXX'in old[75].decode()
        prev=(base/'对照/上次选篇.txt').read_bytes()
        assert sha(prev)==PRE and '乡客'not in prev.decode()
        data=unpack((v/'library/临高启明同人底稿总集/历史底稿/23xx/2342 屠瑶瑶在临高.txt').read_bytes(),OLD)
        assert b''.join(data[271:])==b
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            raw=(rec/name).read_text()
            assert not any(w in raw for w in '乡客 always红领巾 屠瑶瑶 龙福客栈 陈连海 郭庆红 海阳米商 35964497'.split()),name
        if all_files:
            hits,stats=project(b,v)
            assert hits==[[CHILD,K,'1','屠瑶瑶在临高',0,15133,3544,1,43,M,OLD]]
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    print('2342-10 乡客3952字，原题与21段正文分章一致。','母档及19集题录'if v else'公开选本','旧页'if wl else'','总集3523件'if all_files else'')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原书库 [分书目录]]。纯公库用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true')
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all)
