"""复核lin_elf同署线索、三部缺稿及查询结果。参数为补遗根、私存根。"""
import csv,io,hashlib,sys,json,re
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
p,v=map(Path,sys.argv[1:]);c=p/'sources/cloud';make=__name__=='__assemble__'
d=Path('study425')if make else c
q=(d if make else v/'cloud/425')/'records'
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def emit(name,keys,ls):
 f=d/(name+'-425.csv');s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(keys.split());w.writerows(ls)
 b=s.getvalue().encode('utf-8-sig')
 if make:f.write_bytes(b)
 assert b==f.read_bytes()
 print(name,len(ls))
auth=[r for r in rows(p/'sources/works.csv') if r['署名或账号']=='lin_elf']
assert [r['题录号'] for r in auth]==['S0184','S0394','S0399','S0417']
pieces=[r for r in rows(p/'sources/collection-11-parts.csv') if r['编号']=='S0417']
assert [r['发文号']for r in pieces]==['532450616','532450632']
files=[]
for r in pieces:
 f,=(v/'library').glob('*十一辑/分书/S0417*/'+('分件'if r['分区']=='正文'else'附录')+'/*.txt')
 assert sha(f.read_bytes())==r['分件 SHA-256']
 files.append(f.read_text(encoding='utf-8-sig'))
z=[]
for x in auth:
 k=x['题录号'];t=x['作品'];u=x['入口']
 if k!='S0417':
  assert not any(t in txt for txt in files)
  batch='219'if k=='S0184'else'238'
  r,=[r for r in rows(c/('receipts-'+batch+'.csv')) if r['编号']==k]
  b=(v/'cloud'/batch/'回执'/r['文件']).read_bytes();old=json.loads(b)
  assert u==old['url'] and not old['archived_snapshots'] and not old.get('error')and sha(b)==r['回执SHA256']
  z.append([k,t,'lin_elf',batch,'静态首页未返回快照。同署院讯及附录均无此题名',u,sha(b)])
 else:
  for r in pieces:z.append([k,t,'lin_elf','十一辑',r['分区']+'发文'+r['发文号']+'，单独保留',r['阅读地址'],r['分件 SHA-256']])
emit('lin','编号 作品 署名 见证批次 核对 来源 旧回执或存件SHA256',z)
receipts=[]
for i,k in enumerate(['S0184','S0394','S0399','S0095','S0095','S0432','S0401']):
 b=(q/f'{i}.json').read_bytes();r=json.loads(b);x=r['response']
 assert r['k']==k and x['url']==r['u'] and x['timestamp']=='20261231' and not x['archived_snapshots']
 assert x.get('error',{}).get('code')==('timeout'if i in (0,3)else None)
 receipts.append([k,i,x['url'],r['time'],x['timestamp'],'服务端超时，存档情况未知'if x.get('error')else'本次未返回快照',sha(b)])
emit('receipts','编号 查询号 查档地址 查询时间 目标日期 结果 回执SHA256',receipts)
g=json.loads((q/'search.json').read_text())
assert len(g)==10 and [len(x['links'])for x in g]==[0,0,4,0,0,0,0,0,0,0]
assert sorted(Path(a).stem for a in g[2]['links'])==['714962','714962','715499','715499']
emit('search','编号 GitHub代码检索式 返回条数 对照',[[k,x['query'],len(x['links']),'714962和715499，另署btiger333及同源镜像' if x['links']else'未命中'] for k,x in zip(['S0184']*3+['S0394','S0399','S0399','S0095','S0095','S0432','S0401'],g)])
