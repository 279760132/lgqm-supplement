"""核2477-02《补充一条》署名、已制范围、正文和历史对照。无需联网。"""
import argparse,csv,hashlib,io,re,subprocess,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
from urllib.parse import unquote,urlsplit
if not __debug__:raise SystemExit('请启用断言')
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('public',type=Path)
for key in ['candidate','private','original','north','extract','old-index','cloud-index']:
    cli.add_argument('--'+key,type=Path)
q=cli.parse_args()
c=q.public/'sources/cloud'
cid='2477-02';m='2477'
digest='d286286e4b3c9a8c1fb287ee8e3c5d14362d6010d48300213bf5050ef44ea6b0'
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
base='fe19bafd28ef29928070c36dc3623d3d389eef91'
def h(z):return hashlib.sha256(z if isinstance(z,bytes)else z.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def rows(name):return read((c/name).read_bytes())
def one(records,k=m):return next(r for r in records if r['编号']==k)
def git(repo,r,f):return subprocess.check_output(['git','-C',repo,'show',r+':'+f])
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def longest(a,b):return SequenceMatcher(None,a,b,autojunk=False).find_longest_match().size
ann=one(rows('annex-025.csv'));url=ann['来源']
assert url.endswith('#L91-L97') and ann['非空白字符']=='152'
raw=Path(__file__).with_name('sweets-204.csv').read_bytes()
assert h(raw)=='50d47a1f4e563150bc519dc4c1ec21d2e8556c8bbccdfebdfa27a097230e937c'
pos=read(raw)
assert len(pos)==5
if q.original:
    path=unquote(urlsplit(url).path).split('/'+rev+'/')[1]
    page=git(q.original,rev,path)
    assert h(page)=='8466050fadc521aaa55bbc0e5a95763a4a00a73989549b1422991c3057fc573e'
    z=['']+page.decode().splitlines()
    assert 'huang20831' in z[10] and '3080233933' in z[11] and not z[26].split('=')[-1].strip()
    segments=[]
    for r in pos:
        j=int(r['旧页行']);a=int(r['起位']);b=int(r['止位']);part=z[j][a-1:b]
        assert h(part)==r['片段SHA256'] and h(z[j])==r['旧页行SHA256']
        assert r['来源']==url.partition('#')[0]+'#L'+str(j)
        segments.append(part)
    assert segments[:3]==['补充一条','出个IS7','补充一条：']
    clean=(segments[2]+segments[3]+'\n\n'+segments[4]+'\n').encode()
    assert h(clean)==digest
    assert [j for j in range(98,len(z))if z[j].strip()]==[98,104,118]
if q.extract:
    assert q.original and not q.candidate
    d=q.extract/cid;d.mkdir(parents=True,exist_ok=False);(d/'分章').mkdir()
    for path in ['00 存本.txt','02 整理正文.txt','分章/001.txt']:(d/path).write_bytes(clean)
    with (d/'目录.csv').open('w',encoding='utf-8-sig',newline='')as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow('编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源'.split())
        w.writerow([cid,1,'补充一条',1,3,138,digest,url])
    q.candidate=d
if q.candidate:
    d=q.candidate
    b=(d/'02 整理正文.txt').read_bytes()
    assert b==(d/'00 存本.txt').read_bytes()==(d/'分章/001.txt').read_bytes()
    part,=read((d/'目录.csv').read_bytes())
else:
    d=c/'text'/cid
    b=(d/'manuscript.txt').read_bytes()
    assert b==(d/'chapters/001.txt').read_bytes()
    idx=one(rows('text/index.csv'),cid)
    assert idx['署名']=='出个IS7' and idx['选本SHA256']==digest
    job=one(read((q.public/'production/list.csv').read_bytes()),cid)
    assert len(job['版本指纹'])>=12 and digest.startswith(job['版本指纹'])
    part,=[r for r in rows('chapters-204.csv')if r['编号']==cid]
assert part['来源']==url and part['SHA256']==digest and part['顺序']=='1'
assert h(b)==digest and len(''.join(b.decode().split()))==138
v=norm(b.decode());assert len(v)==125
parent=(c/'text'/m/'manuscript.txt').read_bytes()
ledger=one(rows('ledger-119.csv'))
assert h(parent)==ledger['选本SHA256']=='5c08823ed8ca3af3e7adb44a3fd520d02a8c7d0ea86150141de037252ec2dd0d'
assert ledger['范围快照']=='音频 3/3 集' and ledger['项目音频']=='是'
assert [p['非空白字符']for p in rows('chapters-025.csv') if p['编号']==m]==['591','320','227']
assert longest(v,norm(parent.decode()))==3
assert longest(v,norm((c/'text/2514-02/manuscript.txt').read_text()))==1
for ref,status in [('013d9f973a40b7ab88efee3a04281304187f650a','部分'),('fc5bcbf4b922684b54d9b2dce5ab21d1b7a60744','是'),(base,'是')]:
    allrows=read(git(q.public,ref,'production/list.csv'));r=one(allrows)
    assert r['版本指纹']==h(parent)[:12] and r['已生成音频']==status
    assert r['底稿范围']=='贾乐所列三罪' and '另署补充独存' in r['底稿依据']
    assert not any(x['编号']==cid for x in allrows)
if q.north:
    L=git(q.north,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/613300.md').decode().splitlines()
    assert [i for i,t in enumerate(L,1) if '/p/3080233933' in t]==[180,1732]
    assert longest(v,norm('\n'.join(L)))==2
if q.private:
    f=q.private/'cloud/025/2477/附录/001.txt';al=f.read_text().splitlines()
    assert h(f.read_bytes())==ann['SHA256'] and '\n'.join(al[4:])+'\n'==b.decode()
    lib=q.private/'library/临高启明同人底稿总集'
    idx=read((lib/'底稿索引.csv').read_bytes())
    ref=idx[3037];assert ref['卷号']==m
    old=(lib/ref['文件']).read_bytes()
    assert h(old)==ref['SHA256']=='171f32f8b3095357b09d89a4557ebb6847dad3bdcec38be7f6d9c74d7adb988a'
    assert old.decode('utf-8-sig').splitlines()[38:]==al
    assert all(int(r['总集行'])-int(r['附录行'])==38 for r in pos)
    a=q.private/'records/audio'
    def cake(name):
        item,=[r for r in read((a/name).read_bytes())if '奶油蛋糕'in r['标题']]
        assert item['卷号']=='1001'
        return item
    video=cake('逐集视频.csv');script=cake('底稿对照.csv')
    assert video['分P']=='131' and script['原序']=='117'
    ref=idx[130];s=(lib/ref['文件']).read_bytes()
    assert h(s)==script['SHA256']==ref['SHA256'] and longest(v,norm(s.decode()))==4
    for f in list(a.glob('*.csv'))+[a/'投稿记录.json']:
        t=f.read_text(encoding='utf-8-sig').lower()
        assert not any(w in t for w in ['出个is7','补充一条','三大罪','甜食','蛋挞','贾乐'])
# 任意连续15字必含一段与候选8字网格对齐的完整8字，预筛后逐字核最长同文。
tokens=re.compile('|'.join(re.escape(v[i:i+8])for i in range(0,len(v)-7,8)))
def compare(f,dig,num,expected):
    assert h(f.read_bytes())==dig
    hits={}
    with f.open(encoding='utf-8')as st:
        for i,r in enumerate(st,1):
            key,t=r.rstrip('\n').split('\t',1)
            if tokens.search(t):
                mm=SequenceMatcher(None,v,t,autojunk=False).find_longest_match()
                if mm.size>=15:hits[key]=(mm.a,mm.b,mm.size)
    assert i==num and hits==expected
if q.old_index:compare(q.old_index,'3655199685c82c488bfff614e5124b374a13a349ad0ccdc2eb54155ad568726a',15582,{'L2477/3039':(0,1038,125),'W昔日芳草地肆业生贾乐：凄风苦雨忆当年历数髡贼三大罪':(4,1426,121)})
if q.cloud_index:compare(q.cloud_index,'febbaacb81d6e749b1c20bc24be4d6062292c7cd4c083270ac066fa92d3ef836',1477,{})
print('2477-02，一件两段138字，归一125字。复核',','.join(k for k,v in vars(q).items()if v))
