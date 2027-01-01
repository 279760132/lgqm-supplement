"""查证两处官坛分帖、目录与现有文字。参数为补遗及原档仓库根目录。"""
from pathlib import Path
import csv,sys,hashlib,json
if not __debug__:raise SystemExit('请启用断言')
P,V=map(Path,sys.argv[1:]);C=P/'sources/cloud'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
r=rows(C/'receipts-232.csv')
assert len(r)==len({x['原入口']for x in r})==28
assert {x['原入口']for x in r if x['编号']=='S0338'}=={list(x.values())[6]for x in rows(P/'sources/parts.csv')if x['编号']=='S0338'}
assert [x['原入口']for x in r if x['编号']=='S0736']==[x['来源']for x in rows(P/'sources/forum.csv')if x['现编号']=='S0736']
for x in r:
 b=(V/'cloud/232/回执'/x['文件']).read_bytes()
 assert sha(b)==x['回执SHA256'] and json.loads(b)['url']==x['原入口'] and not json.loads(b)['archived_snapshots']
d=V/'cloud/038/S0400'
for f,kind in [('chapters','分章'),('annex','附录')]:
 z=[x for x in rows(C/(f+'-038.csv'))if x['编号']=='S0400']
 assert len(z)==4
 chunks=[(d/kind/f'{j:03}.txt').read_bytes()for j in range(1,5)]
 assert [sha(v)for v in chunks]==[x['SHA256']for x in z]
 if kind=='分章':
  b=b''.join(chunks);assert b==(d/'02 整理正文.txt').read_bytes()
  assert sha(b)==[x['存本SHA256']for x in rows(C/'catalog.csv')if x['编号']=='S0400'][0]
  t=['']+b.decode().splitlines()
  for i,w in [(3,'底价'),(29,'李家坡'),(31,'转型'),(33,'建设进度'),(35,'合同正本'),(35,'还请米老板相告'),(37,'开始动工'),(49,'农场主')]:assert w in t[i],i
print('核合28条回执、错错令两帖、南洋备份入口、粪霸转型记四段及四附录')
