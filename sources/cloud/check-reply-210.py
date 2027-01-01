"""第210批核验两篇回帖的原署、题头、正文、母稿制作范围及重合位置。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
from urllib.parse import unquote
if not __debug__:raise SystemExit('请启用断言')
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('public',type=Path)
for opt in ['original','private','north','candidate','extract','old-index','cloud-index']:
    cli.add_argument('--'+opt,type=Path)
q=cli.parse_args()
c=q.public/'sources/cloud'
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
base='ada254e5e105b90bfb7df90810b2640d7368bfe1'
def h(z):return hashlib.sha256(z if isinstance(z,bytes)else z.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def rows(name):return read((c/name).read_bytes())
def one(records,k):return next(r for r in records if r['编号']==k)
def git(repo,r,f):return subprocess.check_output(['git','-C',repo,'show',r+':'+f])
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(t)).casefold())
def longest(a,b):return SequenceMatcher(None,a,b,autojunk=False).find_longest_match()
def manuscript(k):return(c/'text'/k/'manuscript.txt').read_bytes()
def table(name,digest):
    data=Path(__file__).with_name(name+'-210.csv').read_bytes()
    assert h(data)==digest
    return read(data)
meta=table('reply','479aab126cb67715588cb2f6ae11fed0e19eb948e7228bdc3a5f7b12f4bd0bb7')
pos=table('positions','203ed0911e98feee5d54aecd023d259d33dec6500ce452bbca9436174ac294c2')
echo=table('echoes','70a26cc5c0bac45c598fd9f08196b79a4f8dd1b02699975f8697df49c0cc3e08')
parents={'2802':'cb8fd4a7bc894053c604e34d27bbaef7ddab6c797a3ac7ac0a2ab13d026852fc','2751':'1d0e6c6ce7d4c11919fd69889489a9f651b255dc7c148eb3930eb45b3fb84834'}
archive='d2ab9bc39dbdc75e177da18ab733f34b0413c9a1d0bc198f3a140694a958e748'
for m,d in parents.items():assert h(manuscript(m))==d
for ref,state in [('43bdda02e0df7f10492d572183f32bd234b8a770','未见 未见 未见'),('bc9202f0a1599159197334a1e97ab0136e323476','是 未见 未见'),('205b4c4c88fe6d503bf4ee77da0a2cbe9462fed9','是 是 未见'),('e67fe22a89195508e0e6dbc8c499cf48d8794d01','是 是 是'),(base,'是 是 是')]:
    jobs=read(git(q.public,ref,'production/list.csv'))
    assert not {r['编号']for r in meta}&{r['编号']for r in jobs}
    x=one(jobs,'2751');y=one(jobs,'2802')
    assert x['底稿范围']=='zhaopeilin 原作七段' and x['版本指纹']==parents['2751'][:12]
    assert [x[a]for a in ['已生成音频','已制成视频','已上传B站']]==state.split()
    assert y['版本指纹']==(archive if ref.startswith('43bdda')else parents['2802'])[:12]
assert x['制作范围']=='音频 1/1 集，视频 1/1 集，投稿 1P' and x['BV']=='BV1TY2ezrExc'
assert y['成品依据']=='对照卷 1031' and '另署回帖分存'in y['底稿范围']
assert one(rows('ledger-119.csv'),'2751')['选本SHA256']==parents['2751']
assert [r['非空白字符']for r in rows('chapters-035.csv')if r['编号']=='2802']==['1696','3471','2288']
if q.north:
    def lines(n):return ['']+git(q.north,nr,'content/beichao/'+n+'.md').decode().splitlines()
    assert [i for i,t in enumerate(lines('613300'))if '3186180415'in t]==[1312,2022]
    north=lines('652460')
    assert '赤军黑尔的可耻下场'in north[1400] and '良青发的推理'in north[1512]
if q.private:
    lib=q.private/'library/临高启明同人底稿总集'
    refs=read((lib/'底稿索引.csv').read_bytes())
    def source(r):
        b=(lib/r['文件']).read_bytes()
        assert h(b)==r['SHA256']
        return b.decode('utf-8-sig')
if q.extract:assert q.original and not q.candidate
vs={};texts={}
for r in meta:
    k=r['编号'];m=k.split('-')[0];a=r['署名'];ix=int(r['附录顺序']);by=int(r['旧页署名行'])
    u=r['来源'];di=r['选本SHA256'];ls=list(map(int,r['旧页正文行'].split('、')));tag='035'if m=='2802'else'015'
    ann,=[s for s in rows('annex-'+tag+'.csv')if s['编号']==m and int(s['顺序'])==ix]
    assert u==ann['来源'].split('#')[0]+'#L%d-L%d'%(by,ls[-1])
    marks=[p for p in pos if p['编号']==k]
    assert [int(p['旧页行'])for p in marks]==[by]+ls
    if q.original:
        path=unquote(u.split('/'+rev+'/')[1].split('#')[0])
        page=git(q.original,rev,path)
        assert h(page)==('0263ff0fecca928f525a7090412006e5572c57ca0517877dcd51b9dbfa3fd6d9'if m=='2802'else'bff6ce7977fd21f7169beccb531f1f51f5bddd4185ffc2ec358ea9fa48a49165')
        z=['']+page.decode().splitlines()
        if m=='2802':
            assert '高级西点'in z[8] and '3186180415'in z[9] and z[309]=='==左武卫将军  回贴版=='
            assert z[347]=='}}' and [i for i in range(348,len(z))if z[i].strip()]==[350,351,365]
        else:
            assert 'zhaopeilin'in z[7] and '42258'in z[8] and z[53].replace("'''","")=='dby250   回帖继续推理：'
            assert z[36:49:2]==manuscript(m).decode().splitlines()[::2]
            assert z[59]==z[38] and '不是因为营养充足'in z[61] and '是因为营养充足'in z[40]
            assert '喀拉喀托'in z[65] and '快递'in z[67] and z[67].endswith('}}')
            assert [i for i in range(68,len(z))if z[i].strip()]==[68,72,73,87]
        assert [j for j in range(ls[0],ls[-1]+1)if z[j].strip()]==ls
        ss=[]
        for p in marks:
            i=int(p['旧页行']);v=z[i][int(p['起位'])-1:int(p['止位'])]
            assert h(v)==p['片段SHA256'] and h(z[i])==p['旧页行SHA256']
            assert p['来源']==u.split('#')[0]+'#L'+str(i)
            ss.append(v)
        assert ss[0]==a
        clean=('\n\n'.join(ss[1:])+'\n').encode()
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
        part,=[s for s in rows('chapters-210.csv')if s['编号']==k]
    assert part['来源']==u and part['SHA256']==di and part['顺序']=='1' and part['分件名']==r['作品']
    assert h(b)==di and len(''.join(b.decode().split()))==int(r['非空白字符'])
    paras=b.decode().rstrip('\n').split('\n\n')
    assert len(paras)==len(ls)
    vs[k]=norm(b.decode())
    texts[k]=b.decode()
    assert len(vs[k])==int(r['归一字数']) and len(paras)==int(r['段数'])
    for p,s in zip(marks[1:],paras):
        assert h(s)==p['片段SHA256'] and b.decode().splitlines()[int(p['选本行'])-1]==s
    if q.private:
        f=q.private/'cloud'/tag/m/'附录'/f'{ix:03}.txt'
        assert h(f.read_bytes())==ann['SHA256']
        assert f.read_text().split('\n',2)[2].encode()==b
        ref,=[w for w in refs if w['卷号']==m]
        assert ref['SHA256']==('c80b8a00df264db89942c08d27aa98e33324514fdd49f379000151387a21a1a7'if m=='2802'else'033a8260b244515f8d792fb0ae6622a059af89b05d9c4374e9fdc6fdae307602')
        old=['']+source(ref).splitlines()
        assert old[int(r['总集署名行']):]==f.read_text().splitlines()
        assert all(old[int(p['总集行'])]==f.read_text().splitlines()[int(p['附录行'])-1] for p in marks)
v,w=vs.values()
assert longest(v,norm(manuscript('2802').decode())).size==7
assert longest(v,norm(manuscript('2896').decode())).size==5
assert [longest(w,norm(manuscript(m).decode())).size for m in ['2763','2677','2854']]==[5,5,3]
p=norm(manuscript('2751').decode())
hits=[m for m in SequenceMatcher(None,w,p,autojunk=False).get_matching_blocks()if m.size>=15]
assert len(hits)==len(echo)==18 and sum(m.size for m in hits)==777
def where(t,rows,x):
    for j,s in zip(rows,t.splitlines()[::2]):
        if x<len(norm(s)):return f'{j}:{x+1}'
        x-=len(norm(s))
    raise ValueError
for m,e in zip(hits,echo):
    assert [int(e[col])for col in ['选本归一起位','母稿归一起位','连续归一字数']]==[m.a+1,m.b+1,m.size]
    assert h(w[m.a:m.a+m.size])==e['片段SHA256']==h(p[m.b:m.b+m.size])
    for off,mark in [(0,'起位'),(m.size-1,'止位')]:
        assert where(texts['2751-02'],range(55,68,2),m.a+off)==e['回帖旧行与归一'+mark]
        assert where(manuscript('2751').decode(),range(36,49,2),m.b+off)==e['首稿旧行与归一'+mark]
# 任意15字连续相同段都覆盖至少一个以参考稿8n为下标的八字块。
chunks={k:{s[i:i+8]for i in range(len(s)-7)}for k,s in vs.items()}
def overlap(key,s):
    words=chunks[key]
    return any(s[i:i+8]in words for i in range(0,len(s)-7,8))
if q.private:
    early=(q.private/'cloud/014/2802/00 存本.txt').read_bytes()
    assert h(early)==archive==h((q.private/'cloud/035/2802/00 存本.txt').read_bytes())
    assert norm(early.decode()).endswith(v)
    assert h((q.private/'cloud/015/2751/00 存本.txt').read_bytes())==parents['2751']
    audio=q.private/'records/audio'
    for name in '全书总表 八部制作清单 八部备份核验 公开稿件 底稿对照 逐集视频 投稿记录'.split():
        f=audio/(name+('.json'if name=='投稿记录'else'.csv'))
        t=f.read_text(encoding='utf-8-sig').casefold()
        assert not any(w in t for w in '左武卫将军 赤军 黑尔的替身 良青发 dby250 喀拉喀托 八尺协定'.split())
    videos=read((audio/'逐集视频.csv').read_bytes())
    assert {r['卷号']for r in videos if '黑尔'in r['标题'] or '兰度'in r['标题']}<={'1031','2004','2006'}
    for code,n,j,limit in [('1031',58,54,6),('2004',87,82,5)]:
        files=[r for r in refs if r['卷号']==code]
        assert len(files)==n and sum(r['卷号']==code for r in videos)==j
        assert max(longest(v,norm(source(r))).size for r in files)==limit
    for code,no,limit in [('1031','0003',3),('2006','53',3)]:
        r,=[s for s in refs if s['卷号']==code and s['原序']==no]
        t=norm(source(r))
        assert longest(v,t).size==limit
        if code=='1031':
            assert longest(norm(manuscript('2802').decode()),t).size==64
def compare(f,dig,num,expected):
    assert h(f.read_bytes())==dig
    matches={}
    with f.open(encoding='utf-8')as st:
        for i,r in enumerate(st,1):
            key,t=r.rstrip('\n').split('\t',1)
            for k in vs:
                if overlap(k,t):
                    mm=longest(vs[k],t)
                    if mm.size>=15:matches[k,key]=tuple(mm)
    assert i==num and matches==expected
u='2802-02';d='2751-02'
seen={(d,'2751'):(1561,993,157)}
if q.old_index:
    expected={**seen,(d,'L2751/3323'):(0,1203,1946),(u,'L2802/3376'):(0,9511,973),
        (u,'2802'):(0,6541,973),(d,'W良青发的推理'):(0,1463,1946),(u,'W赤军黑尔的可耻下场，战争开始！'):(0,9818,973)}
    compare(q.old_index,'3655199685c82c488bfff614e5124b374a13a349ad0ccdc2eb54155ad568726a',15582,expected)
if q.cloud_index:compare(q.cloud_index,'febbaacb81d6e749b1c20bc24be4d6062292c7cd4c083270ac066fa92d3ef836',1477,seen)
print('左武卫将军17段1074字，dby250七段2138字，合3212字。复核',','.join(k for k,v in vars(q).items()if v))
