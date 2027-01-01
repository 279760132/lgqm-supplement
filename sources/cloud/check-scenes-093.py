"""原书库目录历史、北朝原位、分件与易混作品复核。只读，不输出正文。"""
from pathlib import Path
import csv,sys,subprocess,hashlib,unicodedata,re,difflib
from urllib.parse import unquote
if len(sys.argv)not in (5,6) or not __debug__:
    sys.exit('python3 check-scenes-093.py 原书库 北朝 资料库 补遗库 [授权存档]')
w,b,m,p=map(Path,sys.argv[1:5])
c=p/'sources/cloud'
def rows(name):
    with (c/(name+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def digest(data):return hashlib.sha256(data).hexdigest()
def git(repo,*args):return subprocess.check_output(['git','-C',repo,*args])
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def seg(a,i,j):return ('\n'.join(a[i-1:j])+'\n').encode()
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
history=rows('paths-093')
paths={r['编号']:'data/wikitext/'+unquote(r['来源'].split('#')[0].split('/')[-1])for r in history}
assert len(paths)==45
rev=git(w,'rev-list',wr).decode().splitlines()
assert len(rev)==65
seen={k:[]for k in paths}
for v in rev:
    tree=git(w,'ls-tree','-rz',v,'--','data/wikitext/').split(b'\0')
    d={x.split(b'\t',1)[1].decode():x.split(b'\t',1)[0].split()[-1].decode()for x in tree if x}
    for k,n in paths.items():
        if n in d:seen[k].append((v,d[n]))
for r in history:
    assert seen[r['编号']]==[(wr,r['文件对象'])]
wiki={}
for r in rows('history-093'):
    k=r['编号'];data=git(w,'show',wr+':'+paths[k])
    assert digest(data)==r['旧页SHA256']
    wiki[k]=data.decode().split('\n')
for r in rows('witnesses-093'):
    t=re.fullmatch(r'(北朝|镜像)(\d+)-(\d+)',r['版本'])
    if not t:continue
    platform,n,i=t.groups()
    a,z=map(int,r['来源'].split('#L')[1].split('-L'))
    repo,key=(b,nr+':content/beichao/')if platform=='北朝'else(m,sr+':content/9025/')
    src=git(repo,'show',key+n+'.md').decode().splitlines()
    assert a==int(i) and z<=len(src)and digest(seg(src,a,z))==r['SHA256']
n=git(b,'show',nr+':content/beichao/523325.md').decode().splitlines()
y=wiki['2292']
assert norm(''.join(y[24:39]))==norm(''.join(n[13:26]))
assert norm(''.join(y[43:55]))==norm(''.join(n[27:36]).split('![](')[0])
assert '未完' in wiki['2112'][25] and '未完'in wiki['2143'][13] and '未完'in wiki['2465'][25]
if len(sys.argv)>5:
    v=Path(sys.argv[5]);folder=v/'cloud/093'
    for k in wiki:
        raw=(folder/k/'00 存本.txt').read_text().splitlines()
        body=(folder/k/'02 整理正文.txt').read_text().splitlines()
        assert ''.join(norm(t)for t in body)==''.join(norm(''.join(raw[int(r['校前起'])-1:int(r['校前止'])]))for r in rows('ranges-093')if r['编号']==k and r['分区']=='选本')
        assert all(''.join(re.findall('[“”]',t))=='“”'*t.count('“')for t in body)
    import itertools
    todo={r['对照号']:r for r in rows('related-093')}
    for f in itertools.chain(v.glob('cloud/*/*/02*.txt'),v.glob('library/*续校/*/*/02*.txt'),v.glob('library/*/分书/*/02*.txt')):
        k=f.parent.name.split()[0]
        if k not in todo or digest(f.read_bytes())!=todo[k]['对照SHA256']:continue
        r=todo.pop(k)
        left=norm((folder/r['编号']/'00 存本.txt').read_text())
        right=norm(f.read_text())
        h=difflib.SequenceMatcher(None,left,right,autojunk=False).find_longest_match()
        assert [h.a+1,h.b+1,h.size]==[int(r[t])for t in ['本稿首位','对照首位','最长归一同文']]
    assert not todo
print('65次提交中45条路径核清。十五份历史稿与北朝位置复验通过。')
