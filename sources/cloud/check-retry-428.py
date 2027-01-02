"""第428批。以补遗、私存为参数。核对截至425批的原始可用性回执及十五处超时复查。"""
import csv,io,hashlib,sys,json
from collections import defaultdict
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
p,v=map(Path,sys.argv[1:]);c=p/'sources/cloud';make=__name__=='__assemble__'
d=Path('study428')if make else c
q=(d if make else v/'cloud/428')/'records'
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,keys,ls):
 f=d/(name+'-428.csv');s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(keys.split());w.writerows(ls)
 b=s.getvalue().encode('utf-8-sig')
 if make:f.write_bytes(b)
 assert b==f.read_bytes()
 print(name,len(ls))
byurl=defaultdict(list)
for h in sorted((v/'cloud').iterdir()):
 if not h.name.isdigit()or not 1<=int(h.name)<=425:continue
 for f in sorted(h.rglob('*.json')):
  if f.stat().st_size>15000:continue
  try:b=f.read_bytes();x=json.loads(b)
  except (ValueError,UnicodeError):continue
  if not isinstance(x,dict):continue
  x=x.get('response',x)
  if not isinstance(x,dict) or 'url'not in x or 'archived_snapshots'not in x:continue
  err=x.get('error',{}).get('code','')
  assert err in ('timeout','')
  byurl[x['url']].append((h.name,sha(b),err,x['archived_snapshots'].get('closest',{}).get('timestamp','')))
def scan(y):
 vals=[r for u in byurl for r in byurl[u]if int(r[0])<=y];urls={u for u in byurl if any(int(r[0])<=y for r in byurl[u])}
 return [y,len(vals),len(urls),sum(x[2]=='timeout'for x in vals),sum(bool(x[3])for x in vals),sum(all(r[2]=='timeout' for r in byurl[u]if int(r[0])<=y)for u in urls)]
counts=[scan(424),scan(425)]
assert counts==[[424,1241,1198,17,148,13],[425,1248,1205,19,148,15]],counts
emit('retry-scope','截止批次 回执数 地址数 超时次数 有快照回执 仅有超时地址',counts)
bad={u for u in byurl if all(x[2]=='timeout'for x in byurl[u])}
ls=[];prior=[];cat={x['编号']:x for x in csv.DictReader((c/'catalog.csv').open(encoding='utf-8-sig'))}
for i,k in enumerate('S0004 S0144 S0493 S0505 S0518 S0643 S0723 2324 2846 S0114 S0194 S0032 2665 S0184 S0095'.split()):
 b=(q/f'{i}.json').read_bytes();r=json.loads(b);x=r['response'];u=r['u']
 assert k==r['k'] and u==x['url']and u in bad
 assert not x.get('error')and not x['archived_snapshots'] and x['timestamp']=='20270101'
 bad.remove(u);ids=sorted(set(j[0]for j in byurl[u]))
 for n,h,_,_ in byurl[u]:prior.append([k,n,i,h,'服务端超时'])
 ls.append([k,cat[k]['作品'],i,'、'.join(ids),len(byurl[u]),u,r['time'],x['timestamp'],'复查无超时，本次未返回快照',sha(b)])
assert not bad and len(prior)==18
emit('receipts','编号 作品 查询号 原批次 原超时数 查档地址 复查时间 目标日期 结果 复查回执SHA256',ls)
emit('retry-prior','编号 批次 查询号 旧回执SHA256 旧回执实际结果',prior)
a=byurl['http://bbs.northdy.com/thread-704846-2-1.html']
assert any(z[0]=='270'and z[2]=='timeout'for z in a) and any(z[0]=='279' and z[3]=='20170816235141'for z in a)
