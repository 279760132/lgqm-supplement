"""按发文人、重发段和附注位置检查第092批，参数为原书库、北朝、补遗库，可选授权私库存档。"""
import csv, subprocess, sys, unicodedata, re, hashlib
from pathlib import Path
from urllib.parse import unquote
from functools import lru_cache
if not __debug__ or len(sys.argv) not in (4,5):
    sys.exit('python3 check-scenes-092.py 原书库 北朝 补遗库 [私库存档]')
wiki,north,pub=map(Path,sys.argv[1:4])
cloud=pub/'sources/cloud'
def rows(name):
    with (cloud/(name+'-092.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def digest(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def get(repo,key):return subprocess.check_output(['git','-C',repo,'show',key]).decode().splitlines()
@lru_cache(None)
def thread(n):return get(north,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa:content/beichao/'+n+'.md')
def seg(s,a,b):return ('\n'.join(s[a-1:b])+'\n').encode()
def frag(s,a,b):return norm(''.join(s[a-1:b]))
ids=set('2174 2548 2652 2675 2816 2661 2563'.split())
w={}
for r in rows('history'):
    k=r['编号']
    if k not in ids:continue
    name=unquote(r['来源'].split('/')[-1])
    w[k]=get(wiki,'a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/'+name)
    assert digest('\n'.join(w[k]).encode())==r['旧页SHA256']
assert set(w)==ids
for r in rows('witnesses'):
    m=re.fullmatch(r'北朝(\d+)-(\d+)',r['版本'])
    if not m or r['编号']not in ids:continue
    n,i=m.groups()
    a,b=map(int,r['来源'].split('#L')[1].split('-L'))
    assert a==int(i) and b<=len(thread(n)) and digest(seg(thread(n),a,b))==r['SHA256'],r['版本']
s=thread('715684')
assert [s[i-1].split(' 于 ')[0] for i in [296,382,440,500]]==['愚玄散人','cqduoluo','愚玄散人','愚玄散人']
assert frag(w['2816'],304,346)==frag(s,394,436)
assert '}}'in w['2816'][347] and '第四节'in w['2816'][355]
s=thread('10396')
a=[norm(t)for t in w['2563'][55:60:2]]
b=[norm(t)for t in w['2563'][61:66:2]]
assert ''.join(a)in frag(s,12,16) and b==[norm(t)for t in s[99:104:2]]
assert [len(x)-len(y)for x,y in zip(a,b)]==[1,0,1]
assert '原作者只写到这里'in w['2563'][643]
assert '十二'in w['2661'][696] and '临央台'in w['2661'][781]
if len(sys.argv)==5:
    d=Path(sys.argv[4])/'cloud/092'
    for k in ids:
        raw=(d/k/'00 存本.txt').read_text().splitlines()
        body=norm((d/k/'02 整理正文.txt').read_text())
        assert body==''.join(frag(raw,int(r['校前起']),int(r['校前止']))for r in rows('ranges')if r['编号']==k and r['分区']=='选本')
        if k=='2816':
            assert frag(raw,215,257) not in body and frag(raw,259,281)in body
        if k=='2563':
            assert body.count(a[1])==1 and ''.join(a)in body and ''.join(b)not in body
        if k=='2661':
            assert frag(raw,617,641)not in body and frag(raw,691,691)in body
print('七份旧页及北朝原址、改写署名、重段与附注复核通过')
