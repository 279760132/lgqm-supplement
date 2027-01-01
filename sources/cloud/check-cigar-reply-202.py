"""仅核2514-02的叙事与原位。--extract 在新目录重建分章，绝不导出引唱。"""
import argparse,csv,hashlib,io,json,re,subprocess,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('public',type=Path)
for name in ['original','private','candidate','extract','old_index','cloud_index']:
    a.add_argument('--'+name.replace('_','-'),type=Path)
q=a.parse_args()
cid='2514-02';root=q.public/'sources/cloud'
old='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
base='846a1eb8412772a9bfd2d27927a7a4198e2dafa1'
made='013d9f973a40b7ab88efee3a04281304187f650a'
digest='855a4d7227732c4bd0adef1316364f89fbdd6484465f392843126be55bd327d7'
def h(z):return hashlib.sha256(z if isinstance(z,bytes)else z.encode()).hexdigest()
def lines(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def git(repo,c,f):return subprocess.check_output(['git','-C',repo,'show',c+':'+f])
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def longest(a,b):return SequenceMatcher(None,a,b,autojunk=False).find_longest_match().size
def one(rows,k):return next(r for r in rows if r['编号']==k)
data=Path(__file__).with_name('cigar-reply-202.csv').read_bytes()
assert h(data)=='efc822a8f4ada72c16df67de753d8c3fc08d27aa369699bdb1f979e44da3342c'
pos=lines(data)
assert len(pos)==5 and [int(r['旧页行'])for r in pos]==[48,50,52,54,54]
assert all(r['编号']==cid and r['固定位置'].endswith('#L'+r['旧页行']) for r in pos)
source=pos[0]['固定位置']+'-L54'
if q.original:
    b=git(q.original,old,'data/wikitext/来场大爆炸吧.txt')
    assert h(b)=='166a22848089e5aea9bf793995f397d9d49de1bb1f59cab7ee4aa6725ba28209'
    z=['']+b.decode().splitlines()
    assert '鹰从天降' in z[7] and '37791' in z[8] and z[48][3:9]=='knower'
    assert z[50].startswith('{{Quote|') and z[54][28]=='“' and z[54][40]=='”'
    assert all(h(z[int(r['旧页行'])])==r['原行SHA256'] for r in pos)
    assert [i for i in range(55,len(z))if z[i].strip()]==[55,60,61,75]
    parts=[z[50][8:90],z[52][:158],z[54][:28]]
    raw='\n\n'.join(parts)+'\n'
    out='\n\n'.join([parts[0]+'。',parts[1],parts[2]+'。'])+'\n'
    assert h(raw)=='96ee223a073bec12c3fd36ac64380bcf1ce175f2347c122f55d448f0e21d566e' and h(out)==digest
if q.extract:
    assert q.original and not q.candidate
    d=q.extract/cid;d.mkdir(parents=True,exist_ok=False);(d/'分章').mkdir()
    for f,t in [('00 存本.txt',raw),('02 整理正文.txt',out),('分章/001.txt',out)]:
        (d/f).write_bytes(t.encode())
    with (d/'目录.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源'.split())
        w.writerow([cid,1,'南海雪茄的限定版',1,5,270,digest,source])
    q.candidate=d
if q.candidate:
    d=q.candidate;b=(d/'02 整理正文.txt').read_bytes()
    assert h((d/'00 存本.txt').read_bytes())=='96ee223a073bec12c3fd36ac64380bcf1ce175f2347c122f55d448f0e21d566e'
    assert b==(d/'分章/001.txt').read_bytes()
    e,=lines((d/'目录.csv').read_bytes())
    assert e['编号']==cid and e['来源']==source and e['SHA256']==digest
else:
    d=root/'text'/cid;b=(d/'manuscript.txt').read_bytes()
    assert b==(d/'chapters/001.txt').read_bytes()
    row=one(lines((root/'text/index.csv').read_bytes()),cid)
    assert row['署名']=='knower' and row['选本SHA256']==digest and row['正文分件']=='1'
    r=one(lines((q.public/'production/list.csv').read_bytes()),cid)
    assert len(r['版本指纹'])>=12 and digest.startswith(r['版本指纹'])
assert h(b)==digest and len(''.join(b.decode().split()))==270
v=norm(b.decode());assert len(v)==234
for r in pos:
    if r['选本行']:assert h(b.decode().splitlines()[int(r['选本行'])-1])==r['选本行SHA256']
r=one(lines((root/'ledger-119.csv').read_bytes()),'2514')
parent=(root/'text/2514/manuscript.txt').read_bytes()
assert h(parent)==r['选本SHA256'] and r['范围快照']=='音频 1/1 集' and r['项目音频']=='是'
assert len(''.join(parent.decode().split()))==559 and longest(v,norm(parent.decode()))==3
assert longest(v,norm((root/'text/2699/manuscript.txt').read_text()))==3
for rev in [made,base]:
    jobs=lines(git(q.public,rev,'production/list.csv'))
    rec=one(jobs,'2514')
    assert '跟帖另存' in rec['底稿依据'] and rec['已生成音频']=='是' and rec['版本指纹']==h(parent)[:12]
    assert not any(u['编号']==cid for u in jobs)
if q.private:
    a=q.private/'cloud/013/开工/2514/附录/001.txt'
    ref=one(lines((root/'ready-annex-013.csv').read_bytes()),'2514')
    assert h(a.read_bytes())==ref['SHA256'] and ref['非空白字符']=='290'
    lib=q.private/'library/临高启明同人底稿总集'
    idx=lines((lib/'底稿索引.csv').read_bytes())[3078]
    assert idx['卷号']=='2514' and idx['原序']=='1'
    s=(lib/idx['文件']).read_bytes()
    assert h(s)==idx['SHA256']=='56133b33c9dc510c57e376ca9af45709f190e7a7cf02dd901f9e33a24f0abf4a'
    al=a.read_text().splitlines()
    assert s.decode('utf-8-sig').splitlines()[10:17]==al and norm(s.decode()).find(v)==515
    if q.original:assert [al[2],al[4],al[6][:28]]==parts
    folder=q.private/'records/audio'
    for f in list(folder.glob('*.csv'))+[folder/'投稿记录.json']:
        t=f.read_text(encoding='utf-8-sig').lower()
        assert not any(w in t for w in ['南海雪茄','沼气池爆炸','李荃限定','knower','初晴求安慰'])
    r,=[r for r in lines((folder/'逐集视频.csv').read_bytes()) if '南海农庄'in str(r)]
    assert (r['卷号'],r['分P'])==('1001','17')
keys=re.compile('|'.join(re.escape(v[j:j+8]) for j in range(0,len(v)-7,8)))
def compare(file,dig,count,expected):
    assert h(file.read_bytes())==dig
    hit={};near={'R1001/0017':5,'L2279/2837':5,'N3040':9}if expected else{}
    for n,t in enumerate(file.open(encoding='utf-8'),1):
        key,text=t.rstrip('\n').split('\t',1)
        if key in near:assert longest(v,text)==near.pop(key)
        if keys.search(text):
            m=SequenceMatcher(None,v,text,autojunk=False).find_longest_match()
            if m.size>=15:hit[key]=(m.a,m.b,m.size)
    assert n==count and hit==expected and not near
if q.old_index:compare(q.old_index,'3655199685c82c488bfff614e5124b374a13a349ad0ccdc2eb54155ad568726a',15582,{'L2514/3080':(0,515,234),'W来场大爆炸吧':(0,804,234)})
if q.cloud_index:compare(q.cloud_index,'6cf425f1aa2dd00dcd15c9fe45ea0d14f7bc901d89373074e4d1b344e379e7ff',1471,{})
print('2514-02：三段一件，270字，归一234字。已复核',','.join(k for k,v in vars(q).items()if v))
