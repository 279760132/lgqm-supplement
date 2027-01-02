"""第505批。私库根与公开库根。按固定批次核出未取题名在整件存稿、附页及独立附录中的位置。"""
from collections import defaultdict,deque
import csv,os,re,unicodedata
from pathlib import Path
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def machine(keys):
 adj=[{}];back=[0];out=[[]]
 for t,k in keys:
  p=0
  for a in t:
   if a not in adj[p]:
    adj[p][a]=len(adj);adj.append({});back.append(0);out.append([])
   p=adj[p][a]
  out[p].append((k,t))
 q=deque(adj[0].values())
 while q:
  x=q.popleft()
  for a,y in adj[x].items():
   z=back[x]
   while z and a not in adj[z]:z=back[z]
   back[y]=adj[z].get(a,0);out[y].extend(out[back[y]]);q.append(y)
 def scan(s):
  j=0
  for i,a in enumerate(s):
   while j and a not in adj[j]:j=back[j]
   j=adj[j].get(a,0)
   if out[j]:
    for k,t in out[j]:yield k,t,i+2-len(t)
 return scan
import io,sys,json,hashlib,subprocess,runpy
if not __debug__:raise SystemExit('请启用断言')
V,P=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
build='--make'in sys.argv
D=Path('trace505')if build else C
raw=D if build else V/'cloud/505'
B='2f8f6e5fc4b4c4e43645aa5337a810cd5f1f3be6'
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,h,rs):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rs)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-505.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes(),name
def old(n):
 s=subprocess.check_output(['git','-C',P,'show',B+':sources/cloud/'+n+'.csv']).decode('utf-8-sig')
 return list(csv.DictReader(io.StringIO(s)))
catalog={r['编号']:r for r in old('catalog')};a={k:x for k,x in catalog.items()if x['云端存档']=='仅线索'}
assert len(a)==505 and sum(x['基线']=='十四辑线索'for x in a.values())==483
m=runpy.run_path(str(C/'check-corpus-389.py'))
ref=[(k,r['存本SHA256']) for k,r in catalog.items()if r['存本SHA256']]
ch=[r for r in old('chapters')if r['编号']=='S0631']
find=machine([(norm(x['作品']),k) for k,x in a.items()])
hits=defaultdict(list);counts=defaultdict(int);same=defaultdict(set);separate=defaultdict(set);evidence=[];markers=[]
def take(k,i,h,b):
 assert h==sha(b)
 s=b.decode('utf-8-sig');t=norm(s);lines=s.splitlines()
 evidence.append(f'{k} {i} {h}')
 offsets=set();batches=[];j=0
 for n,x in enumerate(lines,1):
  z=norm(x)
  if z:batches.append((j+1,j+len(z),n));offsets.add((j+1,len(z)));j+=len(z)
 assert j==len(t)
 bidx=0
 for target,z,pos in find(t):
  counts[target]+=1
  if norm(catalog[k]['署名'])==norm(a[target]['署名']) and '待核'not in catalog[k]['署名']:same[target].add(k)
  if (pos,len(z))in offsets:separate[target].add(k)
  if len(z)>=4 or (pos,len(z))in offsets:
   while bidx>0 and batches[bidx][0]>pos:bidx-=1
   while batches[bidx][1]<pos:bidx+=1
   end=bidx
   while batches[end][1]<pos+len(z)-1:end+=1
   hits[target].append([target,a[target]['作品'],k,i,h,pos,batches[bidx][2],batches[end][2],'是'if(pos,len(z))in offsets else'否'])
for k,i,h,mode,b in m['entries'](V,C,ref,ch):take(k,i,h,b)
assert len(evidence)==1659,len(evidence)
for k in '2044 N0051 2285 2296 2828 S0484 S0553'.split():
 for row in old('text/'+k+'/bonus/index'):
  take(k,'附页'+row['文件'],row['SHA256'],(C/'text'/k/'bonus'/row['文件']).read_bytes())
assert len(evidence)==1667
rr=[[k,x['作品'],x['署名'],x['基线'],len(norm(x['作品'])),counts[k],len(hits[k]),'、'.join(sorted(same[k])),'、'.join(sorted(separate[k])),x['来源']]for k,x in a.items()]
emit('trace-index','编号 作品 署名 来源组 归一题长 全文匹配次数 位置表条数 同署名命中编号 单独整行命中编号 待取原址',rr)
emit('trace-lines','线索编号 待核题名 存稿号 范围 存稿SHA256 归一起位 起行 止行 是否整行',[r for k in a for r in hits[k]])
before=counts.copy()
hits.clear();same.clear();separate.clear()
inv=raw/'records/annex-list.csv'
if build:
 seen=set();data=[]
 for prefix,rt,pat in [('存档',V,'cloud/[0-9][0-9][0-9]/*/附录/*.txt'),('存档',V,'cloud/013/开工/*/附录/*.txt'),('选本',P,'sources/cloud/text/*/annex/*.txt')]:
  for file in sorted(rt.glob(pat)):
   k=file.parent.parent.name
   if k not in catalog or (prefix=='存档' and int(file.relative_to(V).parts[1])>503):continue
   h=sha(file.read_bytes())
   if h in seen:continue
   seen.add(h);data.append([prefix,str(file.relative_to(rt)),k,h])
 with inv.open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['类型','位置','存稿号','SHA256']);w.writerows(data)
files=list(csv.DictReader(inv.open(encoding='utf-8-sig')))
assert len(files)==len({r['SHA256']for r in files})==2112
for t in files:
 root=V if t['类型']=='存档' else P
 fn=root/t['位置'];assert fn.resolve().is_relative_to(root.resolve())and fn.suffix=='.txt'
 take(t['存稿号'],'附录'+fn.stem,t['SHA256'],fn.read_bytes())
emit('annex-find','线索编号 待核题名 存稿号 范围 存稿SHA256 归一起位 起行 止行 是否整行',[r for k in a for r in hits[k]])
emit('annex-count','编号 作品 附录匹配次数 位置表条数 同署名命中编号 独占整行命中编号',[[k,x['作品'],counts[k]-before.get(k,0),len(hits[k]),'、'.join(sorted(same[k])),'、'.join(sorted(separate[k]))] for k,x in a.items()])
record=sha(('\n'.join(evidence)+'\n').encode())
print('存稿及附页',len(evidence)-len(files),'附录',len(files),'合计指纹',record)
print('正文及附页命中',sum(v>0 for v in before.values()),'附录命中',sum(counts[k]>before.get(k,0)for k in a),'附录题名定位',sum(bool(r)for r in hits.values()),sum(len(r) for r in hits.values()))
assert record=='c4be761521ed6ee224d74b2387a2b9aa205b077a3c1d1dd2fb5cfbe929066e9a'
