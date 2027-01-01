"""复核2189两则接龙及S0832三份回帖，离线读取已校选本与历史存档。"""
import argparse,csv,gzip,hashlib,html,io,json,re,subprocess,unicodedata
from urllib.parse import unquote
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('public',type=Path)
for opt in ['original','private','north','threads','candidate','extract','old-index','cloud-index']:
    cli.add_argument('--'+opt,type=Path)
q=cli.parse_args()
c=q.public/'sources/cloud'
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
base='04dbb8e3d42c4fca3c9b0862c6f072ca4156f4fc'
def h(z):return hashlib.sha256(z if isinstance(z,bytes)else z.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def rows(name):return read((c/name).read_bytes())
def one(records,k):return next(r for r in records if r['编号']==k)
def git(repo,r,f):return subprocess.check_output(['git','-C',repo,'show',r+':'+f])
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(t)).casefold())
def longest(a,b):return SequenceMatcher(None,a,b,autojunk=False).find_longest_match()
def nums(t):return list(map(int,t.split('、')))
def manuscript(k):return(c/'text'/k/'manuscript.txt').read_bytes()
data=Path(__file__).with_name('branches-207.csv').read_bytes()
assert h(data)=='1c7e7c8e357d6eca7d0f4cf5a323c8fd2c9711dab99be36eafd745c27461c1a9'
meta=read(data)
assert len(meta)==5
assert sum(int(r['非空白字符'])for r in meta)==1041
parents={'2189':'1407babaa928102ab79445565a63b8867285b57e1d0e80ca59f10b2740b2d102','S0832':'baa8a30c8dc365f6418ff08ad057dcaf5ff3f79e64a2091eaf52511672c46eb7'}
for m,d in parents.items():assert h(manuscript(m))==d
for ref,state in [('004e5d6ab29174d4d566e885aad9df268a55ac1a','未见'),('8a8404ac6ac61a04fcc672bb723460f715c59ddb','是'),(base,'是')]:
    jobs=read(git(q.public,ref,'production/list.csv'))
    for m,d in parents.items():
        job=one(jobs,m)
        assert job['版本指纹']==d[:12]
        if m=='2189':
            assert job['已生成音频']=='未见' and job['底稿范围']=='仅关帝庙恶搞一幕，作者说明和评论分存'
        else:
            assert job['已生成音频']==state and job['底稿范围']=='仅lmx1982首稿全篇，三份异署战报与发起说明另存'
    assert not {r['编号']for r in meta}&{r['编号']for r in jobs}
assert one(jobs,'S0853')['制作范围']=='音频 1/1 集'
ledger=one(rows('ledger-119.csv'),'S0832')
assert ledger['选本SHA256']==parents['S0832'] and ledger['范围快照']=='音频 1/1 集' and ledger['项目音频']=='是'
if q.north:
    b=git(q.north,nr,'content/beichao/471369.md')
    assert h(b)=='a1ad5ec0f182a3e9fba3b050a7f4bb957a557d790462c2504e63aaa060ac13bb'
    north=['']+b.decode().splitlines()
    assert '刘梦龙' in north[124] and '13:32 编辑' in north[124]
if q.threads:
    with gzip.open(q.threads,'rb')as f:
        t=next(d for line in f if b'471369'in line and str((d:=json.loads(line))['tid'])=='471369')
    posts={str(p['pid']):p for p in t['posts']}
if q.private:
    lib=q.private/'library/临高启明同人底稿总集'
    ref,=[r for r in read((lib/'底稿索引.csv').read_bytes())if r['卷号']=='2189']
    b=(lib/ref['文件']).read_bytes()
    assert h(b)==ref['SHA256']=='e4a44fe36921f201b0b0ac967bac36e1084a707677f30c64e0f50b221f90f7a3'
    old=['']+b.decode('utf-8-sig').splitlines()
    a=q.private/'records/audio'
    for name in '全书总表 八部制作清单 八部备份核验 公开稿件 底稿对照 逐集视频 投稿记录'.split():
        f=a/(name+('.json'if name=='投稿记录'else'.csv'))
        t=f.read_text(encoding='utf-8-sig').casefold()
        assert not any(w in t for w in '崔道长 巫蛊 邹维琏 郑芝龙 南安 晋江 厦门 野蛮冲撞 麻痹戒指 道长换装 度娘的口令 不可知论 下水道里的鳄鱼 刘梦龙 mariner'.split())
        if f.suffix=='.csv':assert not any(r.get('卷号') in parents for r in read(f.read_bytes()))
if q.extract:assert q.original and not q.candidate
vs={}
for r in meta:
    k=r['编号'];m=k.split('-')[0];a=r['署名'];ix=int(r['附录顺序']);by=int(r['旧页署名行'])
    u=r['来源'];di=r['选本SHA256'];ls=nums(r['旧页正文行']);tag='027'if m=='2189'else'076'
    ann,=[s for s in rows('annex-'+tag+'.csv')if s['编号']==m and int(s['顺序'])==ix]
    assert a in ann['分件名'] and u==ann['来源'].split('#')[0]+'#L%d-L%d'%(by,ls[-1])
    if q.original:
        path=unquote(u.split('/'+rev+'/')[1].split('#')[0])
        page=git(q.original,rev,path)
        assert h(page)==('98420e257e9d4c688911e18128b8af6fa5917c5eb891acfdbc4e882f9fa84c0b'if m=='2189'else'b35abbf9cf0de59ba0d52fdb156c5ab4b17efe8bd131391fd35c93deeae27150')
        z=['']+page.decode().splitlines()
        if m=='2189':
            assert 'ldj517'in z[10] and '4811389028'in z[11] and '恶搞'in z[84]
            assert z[by].replace("'''","")==a+'   评论：' and z[ls[0]-1].rstrip()=='{{Quote|' and z[ls[-1]+1]=='}}</div>'
        else:assert z[by]=='==='+a+' 回帖版===' and '471369'in z[10] and '发起'in z[4]
        assert [j for j in range(ls[0],ls[-1]+1)if z[j].strip()]==ls
        clean=('\n\n'.join(z[j]for j in ls)+'\n').encode()
        assert h(clean)==di
    if q.extract:
        d=q.extract/k;d.mkdir(parents=True,exist_ok=False);(d/'分章').mkdir()
        for f in ['00 存本.txt','02 整理正文.txt','分章/001.txt']:(d/f).write_bytes(clean)
        with (d/'目录.csv').open('w',encoding='utf-8-sig',newline='')as stream:
            w=csv.writer(stream,lineterminator='\n')
            w.writerow('编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源'.split())
            w.writerow([k,1,r['作品'],1,2*len(ls)-1,r['非空白字符'],di,u])
    if q.candidate or q.extract:
        d=(q.candidate or q.extract)/k
        b=(d/'02 整理正文.txt').read_bytes()
        assert b==(d/'00 存本.txt').read_bytes()==(d/'分章/001.txt').read_bytes()
        part,=read((d/'目录.csv').read_bytes())
    else:
        b=manuscript(k)
        assert b==(c/'text'/k/'chapters/001.txt').read_bytes()
        idx=one(rows('text/index.csv'),k)
        assert idx['署名']==a and idx['选本SHA256']==di
        job=one(read((q.public/'production/list.csv').read_bytes()),k)
        assert len(job['版本指纹'])>=12 and di.startswith(job['版本指纹'])
        part,=[s for s in rows('chapters-207.csv')if s['编号']==k]
    assert part['来源']==u and part['SHA256']==di and part['顺序']=='1' and part['分件名']==r['作品']
    assert h(b)==di and len(''.join(b.decode().split()))==int(r['非空白字符'])
    paras=b.decode().rstrip('\n').split('\n\n')
    assert len(paras)==len(ls)
    vs[k]=norm(b.decode())
    assert len(vs[k])==int(r['归一字数'])
    if q.private:
        f=q.private/'cloud'/tag/m/'附录'/f'{ix:03}.txt'
        assert h(f.read_bytes())==ann['SHA256']
        if m=='2189':
            i=int(r['总集署名行'])
            assert old[i:i+5]==f.read_text().splitlines()
            assert old[i]==a+'   评论：' and old[i+2:i+5:2]==paras
        else:assert b==f.read_bytes()
    if m=='S0832':
        row=next(s for s in rows('memorial-076.csv')if s['撰者']==a)
        assert row['旧950行号']==r['旧页正文行'] and row['北朝471369行号']==r['北朝正文行']
        assert h(''.join(paras))==row['未归一合行SHA256']
        if q.north:
            assert north[int(r['北朝署名行'])]==a+' 于 '+r['原发时间']+' 发表了：'
            assert [north[i] for i in nums(r['北朝正文行'])]==paras
        if q.threads:
            p=posts[r['发文PID']];s=p['content']
            assert p['post_time']==r['原发时间'] and h(s)==r['原帖内容SHA256']
            assert '<blockquote'not in s and [z.strip()for z in re.sub('<[^>]*>','',re.sub('<i.*?</i>','',s)).splitlines()if z.strip()]==paras
        if ix==3:assert [s.count('xx')for s in paras]==[0,2,1,0,1]
assert [longest(v,norm(manuscript(k.split('-')[0]).decode())).size for k,v in vs.items()]==[3,3,3,7,6]
assert [longest(v,norm(manuscript('S0853').decode())).size for v in vs.values()]==[2,2,2,1,1]
assert max(longest(v,t).size for k,v in vs.items()for j,t in vs.items()if k!=j)==4
# 每段连续十五字均覆盖至少一个从候选自身第8n字起的完整八字块。
tokens={k:re.compile('|'.join(re.escape(v[i:i+8]) for i in range(0,len(v)-7,8)))for k,v in vs.items()}
def compare(f,dig,num,expected):
    assert h(f.read_bytes())==dig
    matches={}
    with f.open(encoding='utf-8')as st:
        for i,r in enumerate(st,1):
            key,t=r.rstrip('\n').split('\t',1)
            for k,pattern in tokens.items():
                if pattern.search(t):
                    mm=longest(vs[k],t)
                    if mm.size>=15:matches[k,key]=tuple(mm)
    assert i==num and matches==expected
if q.old_index:
    name='W关于巫蛊案收网时的一个脑洞';report='W福建巡抚邹维琏奏报髡贼入寇'
    expected={('2189-02',name):(0,2330,141),('2189-03',name):(0,2518,123),
              ('2189-02','L2189/2746'):(0,1978,141),('2189-03','L2189/2746'):(0,2125,123)}
    for k,w,n,g in [('S0832-02',562,1317,(18,561,72)),('S0832-03',793,1561,(0,1360,44)),('S0832-04',872,2970,(277,1471,18))]:
        expected[k,report]=(0,w,len(vs[k]))
        expected[k,'N471369']=(0,n,len(vs[k]))
        expected[k,'R0006/0059']=g
    compare(q.old_index,'3655199685c82c488bfff614e5124b374a13a349ad0ccdc2eb54155ad568726a',15582,expected)
if q.cloud_index:compare(q.cloud_index,'febbaacb81d6e749b1c20bc24be4d6062292c7cd4c083270ac066fa92d3ef836',1477,{})
print('2189两篇、S0832三篇，共五件1,041字。复核',','.join(k for k,v in vars(q).items()if v))
