"""python3 check-authors-360.py 私存库 补遗库"""
import hashlib,json,sys,csv,re
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
V,P=map(Path,sys.argv[1:]);D=V/'cloud/360';C=P/'sources/cloud'
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',s)
seen={}
for k,b,n in [('S0052','206',4),('S0157','216',8)]:
 book=V/'cloud'/b/k
 parts=read(book/'目录.csv')
 pos={r['来源'].split('#pid')[-1]:r for r in parts}
 assert len(pos)==n
 t=[]
 for post in json.loads((D/k/'发文.json').read_text()):
  pid=post['发文号'];s=post.pop('去引文')
  assert post['去引SHA256']==sha(s.encode()) and pid not in seen
  assert {'19538':'Explo~sion','19550':'zmr1628','15561':'冶山矿铁'}[post['账号']]==post['署名']
  assert post['来源'].endswith('#pid'+pid)
  if pid in pos:
   p=pos[pid];assert int(p['顺序'])==len(t)+1 and post['来源']==p['来源']
   x=(book/'分章'/('%03d.txt'%int(p['顺序']))).read_bytes()
   assert sha(x)==post['分件SHA256']==p['SHA256'] and norm(x.decode()) in norm(s)
   t.append(norm(x.decode()))
  else:assert not post['分件SHA256']
  seen[pid]=post
  if pid=='532635887':assert '已授权@zmr1628进行续写'in s
  if pid in ['532597071','532597072']:assert '已更'in s
 assert len(t)==n and ''.join(t)==norm((book/'02 整理正文.txt').read_text())
assert list(seen.values())==read(C/'author-posts-360.csv') and len(seen)==33
assert seen['532635947']['账号']=='19550' and seen['532635992']['显示末编']=='2025-11-4 19:38'
assert seen['532597068']['显示末编']=='2024-9-11 10:14' and seen['532597070']['显示末编']=='2024-9-2 23:38'
rr=read(C/'receipts-360.csv')
assert len(rr)==7 and len({r['入口']for r in rr})==7
for r in rr:
 src=(D/'查档'/(r['档号']+'.json')).read_bytes();j=json.loads(src)
 assert j['url']==r['入口'] and not j['archived_snapshots'] and sha(src)==r['回执SHA256']
print('三账号33条、12件正文和七份查档回执核合')
