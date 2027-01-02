"""第362批。传入私存根、公库根，北朝镜像Git根。只读，不联网。"""
from pathlib import Path
import csv,sys,re,json,hashlib,io,subprocess
if not __debug__:raise SystemExit('须启用断言')
v,p=map(Path,sys.argv[1:3]);c=p/'sources/cloud'
build=__name__=='__assemble__'
folder=Path('study362') if build else c
base=folder/'raw' if build else v/'cloud/362'
def rows(f):return list(csv.DictReader((c/f).open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=folder/(name+'-362.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
import unicodedata
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def get(repo,rev,path):return subprocess.check_output(['git','-C',str(repo),'show',rev+':'+path])
def snapshot(path):
 return {r['编号']:r for r in csv.DictReader(io.StringIO(get(p,'fc6e42133136936e6bc48884c5d90ff5a7e2976b',path+'.csv').decode('utf-8-sig')))}
cat=snapshot('sources/cloud/catalog')
pr=snapshot('production/list')
old={r['编号']:r for r in rows('tieba-003.csv')}
entry={r['编号']:r for r in rows('search-111.csv')}
nh='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
book=get(sys.argv[3],nh,'content/beichao/613300.md').decode().splitlines()
refs=[];rr=[];match=[]
texts={}
for pat in ['cloud/*/*/02*.txt','cloud/013/开工/*/整理正文.txt','library/*续校/*/*/02*.txt','library/*/分书/*/02*.txt']:
 for f in v.glob(pat):
  k=f.parent.name.split()[0]
  if k in cat and sha(f.read_bytes())==cat[k]['存本SHA256']:texts[k]=norm(f.read_text())
for k,x in cat.items():
 if x['分类']!='A':continue
 f=c/f'text/{k}/manuscript.txt'
 b=f.read_bytes()
 if sha(b)!=x['存本SHA256']:b=get(p,'fc6e4213','sources/cloud/text/'+k+'/manuscript.txt')
 assert sha(b)==x['存本SHA256']
 texts[k]=norm(b.decode())
assert len(texts)==1590,len(texts)
entries=[(r['编号'],r['定位'])for r in rows('receipts-285.csv') if r['编号'] in ('S0686','S0693')]
entries+=[(k,cat[k]['来源'])for k in 'S0689 S0681 S0684 S0688 S0708 S0710 S0714 S0844'.split()]
assert len(entries)==15
terms=['到底谁出的悬赏','崩坏的临高','大明1910','田横的故事','文德嗣穿越到D日','逐浪者','李丝雅','马督公逝世','元老院的折戈之地','临高纸老虎','黑尔回归','东林党同人']
for q in terms:
 for k,s in sorted(texts.items()):
  a=norm(q)
  if q=='李丝雅' and a in s:assert not ('dos'in s and 'linux'in s and 'windows'in s)
  if a in s:match.append([q,k,cat[k]['作品'],s.count(a),s.index(a)+1,cat[k]['存本SHA256']])
for k,q in [('2689','田横'),('S0880','督公'),('2277','圣诞')]:
 a=texts[k]
 match.append([q,k,cat[k]['作品'],a.count(q),a.find(q)+1 if q in a else '',cat[k]['存本SHA256']])

for i,(k,u)in enumerate(entries):
 x=cat[k];num=u.split('/')[-1]
 assert x['分类']=='E' and pr[k]['可开始制作']=='否' and not pr[k]['版本指纹']
 lines=[n for n,z in enumerate(book,1)if '/p/'+num in z]
 assert lines and len(lines)<=2 and norm(x['作品'])in norm(book[lines[0]-1]),(k,lines)
 for n in lines:
  url=f'https://github.com/lzjluzijie/beichao/blob/{nh}/content/beichao/613300.md#L{n}'
  raw=book[n-1];tail=raw.split('主题作者:')[-1].split()[0]if '主题作者:'in raw else ''
  refs.append([k,x['作品'],num,n,tail,sha(raw.encode()),url])
 f=base/f'查档/{i}.json'
 if not f.is_file() and build:continue
 b=f.read_bytes();a=json.loads(b)
 assert a['url']==u+'?see_lz=1' and not a['archived_snapshots']
 rr.append([k,x['作品'],i,num,lines[0],a['url'],sha(b),'本次未返回存页'])
assert len(rr)==15
emit('tieba-hits','检词 对照号 对照作品 次数 归一首位 对照指纹',match)
emit('tieba-locations','编号 作品 帖号 目录行 主题账号 原行SHA256 题录',refs)
emit('receipts','编号 作品 档号 帖号 目录行 入口 回执SHA256 结果',rr)
print(len(texts),len(match),len(refs),len(rr))
