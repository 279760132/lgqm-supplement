"""七份连载的续查原位，传入私存根、公库根。"""
from pathlib import Path
import sys,json,hashlib,csv,io,re,unicodedata
if not __debug__:raise SystemExit('须启用断言')
v,p=map(Path,sys.argv[1:3]);c=p/'sources/cloud';build=__name__=='__assemble__'
folder=Path('study350') if build else c
base=Path('study350/raw') if build else v/'cloud/350'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=folder/(name+'-350.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
scopes=[('S0157','216',19362,2,9,8),('S0098-F','331',21205,4,6,1),('S0114','038',13352,2,3,7),('S0400','038',11570,2,3,4),('S0214','221',20046,2,3,6),('S0508','142',7442,2,3,7),('S0515','142',3906,2,5,38)]
info={x['编号']:x for x in rows(c/'serials.csv')}
parts=[];positions=[];receipts=[];total=0
for k,batch,tid,first,last,expected in scopes:
 x=info[k];assert x['分类']=='D'and f'thread-{tid}-' in x['来源']
 d=v/'cloud'/batch/k
 b=(d/'02 整理正文.txt').read_bytes()
 assert sha(b)==x['存本SHA256']
 ch=[r for r in rows(c/('chapters-'+batch+'.csv'))if r['编号']==k]
 assert len(ch)==expected==len(list((d/'分章').glob('*.txt')))
 bodies=[];norms=[]
 for j,r in enumerate(ch,1):
  seg=(d/f'分章/{j:03}.txt').read_bytes()
  assert r['顺序']==str(j)and sha(seg)==r['SHA256']
  assert len(''.join(seg.decode().split()))==int(r['非空白字符'])
  bodies.append(seg)
  z=re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',seg.decode()).casefold())
  assert z and z not in norms
  norms.append(z)
  parts.append([k,batch,j,r['分件名'],r['非空白字符'],sha(seg),sha(z.encode()),r['来源']])
 assert b''.join(bodies)==b
 firstpid=re.search('#pid([0-9]+)',r['来源'])
 t=b.decode().splitlines();i=max(i for i,s in enumerate(t,1) if s.strip())
 positions.append([k,x['作品'],x['署名'],len(ch),x['非空白字符'],r['分件名'],firstpid[1]if firstpid else '灰机修订',i,sha(t[i-1].encode()),sha(b),r['来源']])
 total+=int(x['非空白字符'])
 for pg in range(first,last+1):
  n=len(receipts);f=base/f'查档/{n}.json';a=json.loads(f.read_bytes())
  assert a['url']==f'https://lgqmonline.top/forum.php?mod=viewthread&tid={tid}&page={pg}'
  hit=a['archived_snapshots'].get('closest')
  assert bool(hit)==(k=='S0157'and pg==8)
  ref='';rsha='';tag='未返回快照'
  if hit:
   assert hit['status']=='200'and hit['timestamp']=='20240917113647'
   ref=hit['url'].replace('http://','https://',1)
   rd=base/'查档/8页回读.json';test=json.loads(rd.read_bytes());rsha=sha(rd.read_bytes())
   assert test['final']==ref and test['status']==404 and test['sha']=='31e8b1cf013699d0a0ac66db42f087b6a0a3907e5a8d7b011ab33aa3b8b0f731'
   tag='查询标记200，实际回读404，未取页文'
  receipts.append([k,tid,pg,n,a['url'],sha(f.read_bytes()),ref,tag,rsha])
assert len(receipts)==23 and len(parts)==71
emit('serial-parts','编号 原批次 顺序 分件名 非空白字符 分件SHA256 归一SHA256 来源',parts)
emit('serial-ends','编号 作品 署名 现存件数 非空白字符 最后一件 末件发文 末非空行 该行SHA256 选本SHA256 末件来源',positions)
emit('receipts','编号 主题号 页码 回执号 地址 查询SHA256 快照地址 结果 回读记录SHA256',receipts)
print('7份连载',len(parts),'件',total,'字，按分件顺序还原正文，存档索引与回读结果分列')
