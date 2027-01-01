import csv,html,re,hashlib,json,unicodedata
from functools import lru_cache
from pathlib import Path
K='S0718';CHILD='S0718-03'
NAME='从书信看澳宋邮政发展史·帝国时代七题选'
PLAN=[(4,1,3),(4,53,115),(4,117,155),(4,157,197),(5,77,103),(5,105,159),(6,1,17),(6,19,57),(6,59,63)]
PIDS={4:532313857,5:532313858,6:532313859}
SHA={4:'0bc6170e52797ab69bb22f58d9281958bc280374e588f8857e29fc037dff5993',5:'f30a6cfd8fbe478de9d4ebf1ac0ff048e25b82ba71a58cc3ded48b8a33106a37',6:'6d2dc04826b5bb4202e9dfb1a4bc0c0715141e0c4445c5671e49d5925b5dd7d2'}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def url(i):return 'https://lgqmonline.top/thread-6648-1-1.html#pid'+str(PIDS[i])
def originals(private):
    root=private/'cloud/025/S0718';archive=private/'library/临高启明同人官坛三辑/分书/S0718 从书信看澳宋邮政发展史'
    data={}
    for i in PIDS:
        f,=(archive/'分件').glob(f'{i:03} *.txt')
        b=f.read_bytes()
        assert sha(b)==SHA[i] and b==(root/'附录'/f'{i-3:03}.txt').read_bytes()==(root/'对照'/f'分件{i}.txt').read_bytes()
        data[i]=b.splitlines(keepends=True)
    return data
def rebuild(private):
    data=originals(private)
    return [b''.join(data[i][a-1:z])+(b'\n'if k<9 else b'')for k,(i,a,z)in enumerate(PLAN,1)]
def directory(pieces):
    start=1
    for j,(b,(i,a,z))in enumerate(zip(pieces,PLAN,strict=True),1):
        end=start+len(b.splitlines())-1
        yield [CHILD,j,b.decode().splitlines()[0],start,end,count(b),sha(b),url(i)]
        start=end+1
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

D=Path(__file__).resolve().parent
H='d60c3014129f2a9f2d3d5915a6463a7cb194dc834a4a4c990c1ba3918e87dab6'
M='01b226c36d8ba7a5281731bc7d78970c9129776df7a5f100be7fd8755c47bf53'
def verify(v,p,o=None,d=None,all_files=False):
    if not __debug__:raise SystemExit('请勿使用 -O')
    C=p/'sources/cloud'
    def sel(path,k=CHILD):return [r for r in read(path)if r['编号']==k]
    def one(path,k=CHILD):
        z,=sel(path,k);return z
    src=read(D/'correspondence-sources-250.csv','e4e9ec6294b865f024820af27efb431b3cd045f18bc8744e08657f98cadf7fcc')
    notes=read(D/'correspondence-notes-250.csv','b8638e8e3ae5cc87ef8899d90e8bcbefe658a2c56064150754306bb22627b8c3')
    vs=read(D/'correspondence-project-250.csv','dc45503c99e4ca3549de9bc92189fa57d81c5228fadc4e742cd18c2b5c6cccea')
    if d is None or str(d)=='-':
        directory_path=C/'text'/CHILD;dest=directory_path/'chapters'
        b=(directory_path/'manuscript.txt').read_bytes()
        chapter_rows=sel(C/'chapters-250.csv')
        for table in ['ready.csv','catalog.csv']:
            item=one(C/table)
            assert item['存本SHA256']==H and item['署名']=='softlu' and item['分类']=='A'
        assert one(C/'text/index.csv')['选本SHA256']==H
        job=one(p/'production/list.csv')
        assert job['版本指纹']==H[:12] and job['可开始制作']=='是'
    else:
        directory_path=Path(d);dest=directory_path/'分章'
        b=(directory_path/'02 整理正文.txt').read_bytes()
        chapter_rows=read(directory_path/'目录.csv')
        assert one(directory_path/'来源与校记.csv')['存本SHA256']==H
    pieces=[(dest/f'{i:03}.txt').read_bytes()for i in range(1,10)]
    assert b''.join(pieces)==b and sha(b)==H and count(b)==16220
    same(directory(pieces),chapter_rows)
    body=b.decode();s=norm(body);lines=['']+body.splitlines()
    assert len(lines)==298 and len(s)==14653 and lines[297]=='（正文结束）'
    assert '█████'in lines[137] and lines[149]=='注3：老师和学生的姓名因故隐去。'
    assert body.count('█')==5 and not re.search(r'[□�*]',body)
    for sign in ['“”','（）','【】','《》']:
        assert all(x.count(sign[0])==x.count(sign[1])for x in lines)
    assert len(src)==11 and len(notes)==20 and len(vs)==6
    assert sum(int(r['非空白字符'])for r in src if r['编号']==K)==7343
    old=sel(C/'letters-025.csv',K)
    assert [r['发文号']for r in old[3:]]==list(map(str,PIDS.values()))
    for j in PIDS:
        assert old[j-1]['基线SHA256']==SHA[j] and old[j-1]['来源']==url(j)
        u=[r for r in src if r['原序']==str(j)]
        assert int(u[0]['母档起行'])==int(old[j-1]['起行'])and int(u[-1]['母档止行'])==int(old[j-1]['止行'])
        assert all(int(x['母档止行'])+2==int(y['母档起行'])for x,y in zip(u,u[1:]))
        assert sum(int(x['非空白字符'])for x in u)==int(old[j-1]['基线字数'])
    for r in src:
        if r['编号']!=CHILD:continue
        j=int(r['顺序']);a,z=int(r['选本起行']),int(r['选本末文行'])
        part=('\n'.join(lines[a:z+1])+'\n').encode()
        assert sha(part)==r['原范围SHA256'] and sha(pieces[j-1])==r['公开分件SHA256']
        assert (int(r['原序']),int(r['分件起行']),int(r['分件止行']))==PLAN[j-1]
    assert body.count('【注')==len(re.findall(r'^注\d：',body,re.M))==20
    for r in notes:
        tag=r['注号'];lo=int(r['引用行']);hi=int(r['注文行']);part=chapter_rows[int(r['顺序'])-1]
        assert int(part['起行'])<=lo<hi<=int(part['止行'])
        assert '【注'+tag+'】'in lines[lo]and lines[hi].startswith('注'+tag+'：')and sha(lines[hi].encode())==r['注文SHA256']
    f=(C/'text'/K/'manuscript.txt').read_bytes()
    assert sha(f)==M and count(f)==27906 and longest(s,norm(f.decode()))[-1]==9
    for r in vs:
        i,j,m=map(int,(r['选本归一起点'],r['对照归一起点'],r['最长连续同文']))
        assert sha(s[i:i+m].encode())==r['同文归一SHA256']
    if v and str(v)!='-':
        v=Path(v)
        assert rebuild(v)==pieces
        archive=originals(v);main=v/'cloud/025/S0718';legacy=(main/'00 存本.txt').read_bytes()
        assert sha(legacy)==one(C/'editions-025.csv',K)['基线SHA256']
        assert (main/'02 整理正文.txt').read_bytes()==f
        memo=(main/'附录/004.txt').read_bytes()
        assert sha(memo)=='c8a4b27c6a948fb5025875dde23094ad1377b0bc65ceb093279a32268e3a0685'
        assert '《曾齐游学考》'in memo.decode()
        for r in src:
            i,a,z=map(int,(r['原序'],r['分件起行'],r['分件止行']))
            w=b''.join(archive[i][a-1:z]);assert sha(w)==r['原范围SHA256']
            assert w==b''.join(legacy.splitlines(keepends=True)[int(r['母档起行'])-1:int(r['母档止行'])])
        private_2237=norm((v/'cloud/023/2237/02 整理正文.txt').read_text())
        assert longest(s,private_2237)[-1]==7
        assert longest(norm(b''.join(archive[4][4:51]).decode()),private_2237)[-1]==1786
        rec=v/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            raw=(rec/name).read_text()
            assert not any(w in raw for w in '髡务留学 劝合伙书 补习班少年 予婉清书 巴顿的信 阵亡通知书 海外驻军家书 邮政发展史 蔡绍基 王婉清 刘志荣 巴斯蒂安 罗承礼'.split()),name
        vid=read(rec/'逐集视频.csv')
        assert [sum(r['卷号']==i for r in vid)for i in ['2003','2006','2022']]==[88,76,4]
        lib=v/'library/临高启明同人底稿总集'
        mats=read(lib/'底稿索引.csv')
        for r in vs:
            key=r['对照号']
            ref,=[z for z in mats if z['卷号']==key and z['原序']==r['对照原序']and z['SHA256']==r['对照文件SHA256']]
            text=(lib/ref['文件']).read_bytes();assert sha(text)==ref['SHA256']
            assert longest(s,norm(text.decode('utf-8-sig')))==tuple(int(r[x])for x in ('选本归一起点','对照归一起点','最长连续同文'))
        sister,=(v/'library/临高启明同人官坛四辑').glob('S0718*/附录/01*.txt')
        kai,=[z for z in mats if z['卷号']=='2006'and z['原序']=='32']
        assert longest(norm(sister.read_text()),norm((lib/kai['文件']).read_text()))[-1]==302
        if all_files:
            hits,stats=project(b,v);same(hits,vs)
            assert sum(z[0]for z in stats.values())==3555 and sum(z[1]for z in stats.values())==3523
    elif all_files:raise ValueError('全库复验需提供私库')
    print('S0718-03 七题、章引、结束语共16220字，20注齐。', '全库同文已复核。'if all_files else'已验选本和定位。')
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description='私库 补遗库 [原库占位 [分书目录]]。纯公库核验用 - .，私库可加 --all 重扫总集。')
    args.add_argument('private',type=Path);args.add_argument('public',type=Path)
    args.add_argument('original',nargs='?',type=Path);args.add_argument('stage',nargs='?',type=Path)
    args.add_argument('--all',action='store_true')
    a=args.parse_args()
    verify(a.private,a.public,a.original,a.stage,a.all)
