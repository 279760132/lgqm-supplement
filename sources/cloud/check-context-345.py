"""核345批前的增量文本及官坛发文，参数为私存根、公库根。"""
from pathlib import Path
from collections import Counter,defaultdict
import csv,sys,io,hashlib,re,unicodedata,json,html,subprocess,runpy
if not __debug__:raise SystemExit('请打开断言')
v,p=map(Path,sys.argv[1:3]);c=p/'sources/cloud';build=__name__=='__assemble__'
folder=Path('study345') if build else c
base='785a662f2dfee3223be02d35baa784c65907ae77'
def rows(name):return list(csv.DictReader((c/(name+'.csv')).open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def table(name,h,rs):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rs)
 f=folder/(name+'-345.csv');b=s.getvalue().encode('utf-8-sig')
 if build:f.write_bytes(b)
 assert f.read_bytes()==b,f
def git(path):return subprocess.check_output(['git','-C',p,'show',base+':sources/cloud/'+path])
def old(path):return list(csv.DictReader(io.StringIO(git(path+'.csv').decode('utf-8-sig'))))
slots={a['编号']:a['选本SHA256']for a in rows('slots-173')}
queue={a['编号']:a for a in rows('queue-344')}
keys={a for a in slots if a in queue};assert len(keys)==21
items=[r for r in rows('places-173') if r['编号']in keys]
assert len(items)==110 and len({r['固定阅读位置']for r in items})==53
plain={r[1]:v/'library'/nm for nm,r in json.loads((v/'inventory/library.json').read_text()).items()if nm.endswith('.txt')and r[2]=='plain'}
books={}
for k in keys:
 h=slots[k];assert h[:12]==queue[k]['版本指纹']
 if k=='S0261':
  hs=[r['校后分件SHA256']for r in rows('segments-085')if r['编号']==k]
  b=b'\n'.join(plain.get(z,v/'cloud/085/S0261/007 校后.txt').read_bytes()for z in hs)
 elif h in plain:b=plain[h].read_bytes()
 else:b=next(f.read_bytes()for f in v.glob('cloud/*/'+k+'/02*.txt')if sha(f.read_bytes())==h)
 assert sha(b)==h
 books[k]=b.decode('utf-8-sig').splitlines()
patterns=[]
for r in items:
 k=r['编号'];i=int(r['选本行'])-1;j=int(r['行内首位'])-1;m=r['记号'];s=books[k][i]
 assert sha(s.encode())==r['选本行SHA256']
 b0=plain[r['原分件SHA256']].read_bytes();assert sha(b0)==r['原分件SHA256']
 u=b0.decode('utf-8-sig').splitlines()[int(r['分件行'])-1]
 assert sha(u.encode())==r['原行SHA256'] and norm(s)==norm(u)
 if m!='引句整行':
  start0=int(r['分件内首位'])-1
  assert u[start0:start0+len(m)]==m
 if m=='引句整行':patterns.append(('', '', '引句另核'));continue
 assert s[j:j+len(m)]==m
 left=norm(''.join(books[k][max(0,i-2):i])+s[:j])[-8:]
 right=norm(s[j+len(m):]+''.join(books[k][i+1:i+3]))[:8]
 patterns.append((left,right,'核间隔' if min(len(left),len(right))>=5 else '上下文不足'))
print('原位',len(items),Counter(z for x,y,z in patterns),flush=True)
def sources():
 for d in sorted((v/'cloud').iterdir()):
  if not re.fullmatch('[0-9]{3}',d.name) or not 105<=int(d.name)<=344:continue
  for f in sorted(d.rglob('*')):
   if f.suffix.lower()in ['.html','.txt','.md']and f.is_file():yield d.name,f.suffix,f.read_bytes()
 oldhash={r['存本SHA256'] for r in old('catalog') if r['存本SHA256']}
 for r in old('text/index'):
  k=r['编号'];assert r['选本SHA256'] in oldhash
  f=c/'text'/k/'manuscript.txt'
  b=f.read_bytes()if f.exists()else b''
  if sha(b)!=r['选本SHA256']:b=git('text/'+k+'/manuscript.txt')
  assert sha(b)==r['选本SHA256']
  yield '公库','.txt',b
lookup=defaultdict(list)
for i,(a,b,flag)in enumerate(patterns):
 if flag=='核间隔':lookup[a].append((i,b))
search=re.compile('(?=('+'|'.join(sorted(lookup))+'))')
ct=Counter();unique=set();src=[];out=[];found=[];before={r['存本SHA256'] for r in csv.DictReader(io.StringIO(subprocess.check_output(['git','-C',p,'show','e4183449^:sources/cloud/catalog.csv']).decode('utf-8-sig')))}
for batch,ext,b in sources():
 h=sha(b);ct['输入']+=1
 if h in unique or h in before:continue
 unique.add(h)
 t=b.decode('utf-8-sig')
 if ext=='.html':t=html.unescape(re.sub(r'<[^>]*>','',t))
 t=norm(t)
 src.append([batch,ext,h,len(t)])
 for match in search.finditer(t):
  start=match.start()+len(match[1])
  for i,y in lookup[match[1]]:
   end=t.find(y,start,start+len(y)+13)
   if end<0:continue
   ct[i,end-start]+=1
   found.append([items[i]['编号'],items[i]['选本行'],items[i]['行内首位'],batch,ext,h,start,end-start])
   if end>start:out.append((i,batch,h,start,end,sha(t[start:end].encode())))
evidence=[]
for i,r in enumerate(items):
 a,b,flag=patterns[i];n=sum(ct[i,j]for j in range(1,14))
 evidence.append([r['编号'],r['选本行'],r['行内首位'],r['记号'],len(a),len(b),flag,ct[i,0],n,r['固定阅读位置'],r['选本行SHA256']])
table('context','编号 选本行 行内首位 记号 左取 右取 类型 无间隔命中 有间隔命中 固定阅读位置 选本行SHA256',evidence)
table('context-set','来源 分组 去重件数 归一字符 指纹表SHA256',[[grp,ext,len(s),sum(a[3]for a in s),sha(''.join(sorted(a[2]for a in s)).encode())]for grp,ext in sorted({(a[0],a[1])for a in src})if (s:=[a for a in src if a[:2]==[grp,ext]])])
print('输入',ct['输入'],'保留',len(src),'字符',sum(a[3]for a in src),'无间隔',sum(ct[i,0]for i in range(len(items))),'有间隔',len(out),out[:2],flush=True)
if build:Path('study345/matches.json').write_text(json.dumps(out))
table('context-hits','编号 选本行 行内首位 来源 格式 对照件SHA256 左文末位 间隔字数',found)
assert not out and len(found)==14 and len(src)==2404
urls={}
for r in rows('receipts-174')+rows('receipts-173'):
 k=r['编号']
 if k not in keys:continue
 u=r.get('原入口',r.get('首页'))
 m=re.fullmatch('https://lgqmonline.top/thread-([0-9]+)-([0-9]+)-1.html',u)
 tid,page=m.groups()
 new=f'https://lgqmonline.top/forum.php?mod=viewthread&tid={tid}&page={page}'
 urls[new]=[k,u,new,r.get('固定发文号','')]
dest=Path('study345/raw') if build else v/'cloud/345'
receipts=[]
for i,(url,(k,u,_,pins))in enumerate(urls.items()):
 f=dest/f'查档/{i}.json';z=json.loads(f.read_text())
 assert z['url']==url and z['archived_snapshots']=={}
 receipts.append([k,queue[k]['作品'],i,u,url,pins,sha(f.read_bytes()),'此次未返回快照'])
assert len(receipts)==28
table('receipts','编号 作品 回执号 旧地址 动态地址 分页已知发文号 回执SHA256 结果',receipts)
if not build:
 for r in rows('review-345'):
  k=r['编号'];assert r['选本SHA256']==slots[k]and r['分类']==queue[k]['分类']
