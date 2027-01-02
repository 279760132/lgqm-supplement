"""第354批。传入私存根、公库根，可选加30378完整页路径。只读，不联网。"""
from pathlib import Path
import csv,sys,re,json,hashlib,io,subprocess
if not __debug__:raise SystemExit('须启用断言')
v,p=map(Path,sys.argv[1:3]);c=p/'sources/cloud'
build=__name__=='__assemble__'
folder=Path('study354') if build else c
base=folder/'raw' if build else v/'cloud/354'
def rows(f):return list(csv.DictReader((c/f).open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=folder/(name+'-354.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
cat={x['编号']:x for x in rows('catalog.csv')}
receipts=[];parts=[];info=[]
for k,tid,fn,num,tag,count in [('S0560',5843,'wiki-rights-122',3,'122',22),('2153',3097,'post-links-161',2,'011',20),('S0465',5875,'post-links-161',2,'161',17),('S0469',5867,'wiki-rights-122',2,'122',10),('2772',3751,'origins-167',2,'167',14)]:
 (orig,)=[z for x in rows(fn+'.csv')for z in x.values()if f'lgqm.gq/thread-{tid}-'in z]
 for j in range(num+1):
  i=len(receipts);f=base/f'查档/{i}.json';a=json.loads(f.read_bytes())
  url=orig if not j else f'https://lgqmonline.top/forum.php?mod=viewthread&tid={tid}&page={j}'
  assert a['url']==url and a['archived_snapshots']=={}
  receipts.append([k,tid,fn+'.csv',i,url,sha(f.read_bytes()),'本次查档未返回快照'])
 d=v/'cloud'/tag/k;ed=(d/'02 整理正文.txt').read_bytes();assert sha(ed)==cat[k]['存本SHA256']
 ch=[x for x in rows('chapters-'+tag+'.csv')if x['编号']==k]
 assert len(ch)==count
 arr=[];other=[]
 for j,x in enumerate(ch,1):
  assert int(x['顺序'])==j
  b=(d/f'分章/{j:03}.txt').read_bytes()
  assert sha(b)==x.get('SHA256',x.get('整理SHA256'))
  arr.append(b)
  sk='2153-01' if k=='2153' and x['发文号或分区']=='番外' else '2772-06' if k=='2772' and j==7 else ''
  if sk:other.append(b)
  parts.append([k,tag,j,x.get('分件名',x.get('题名')),len(''.join(b.decode().split())),sha(b),sk,x['来源']])
 sep=b'\n'if tag in ('011','122') else b''
 assert sep.join(arr)==ed
 if k=='2153':
  assert sep.join(other)==(d/'04 番外两篇.txt').read_bytes()==(c/'text/2153-01/manuscript.txt').read_bytes()
  assert sep.join(y for y in arr if y not in other)==(d/'03 主线存稿.txt').read_bytes()
 if k=='2772':assert other==[(c/'text/2772-06/manuscript.txt').read_bytes()]
 info.append([k,tid,count,cat[k]['非空白字符'],sha(ed),len(other),sha(sep.join(other)) if other else '',len(''.join(sep.join(other).decode().split()))])
assert len(receipts)==16 and len(parts)==83
emit('receipts','编号 旧题号 原链出处 回执号 入口 回执SHA256 查询结果',receipts)
emit('serial-parts','编号 原批次 顺序 分件名 非空白字符 SHA256 已单列 来源',parts)
emit('serial-scope','编号 旧题号 件数 非空白字符 存本SHA256 已单列件数 已单列合稿SHA256 已单列字符',info)
from html import unescape
d=v/'cloud/122/S0560'
b=(base/'30378-1100-1110.txt').read_bytes()
o=next(r for r in rows('wiki-rights-122.csv')if r['编号']=='S0560')
if len(sys.argv)>3:
 full=Path(sys.argv[3]).read_bytes()
 assert sha(full)==o['页面SHA256'] and b==b''.join(full.splitlines(keepends=True)[1099:1110])
lines=b.decode().splitlines()
assert len(lines)==11 and lines[2].startswith('<blockquote>')and lines[9].endswith('</blockquote>') and lines[10].startswith('<h2>')
raw=(d/'原页/题署与存文.txt').read_text().splitlines()
book=(d/'02 整理正文.txt').read_text().splitlines()
ev=[]
for a,z,r,s,j,t in [(1100,1101,1018,1018,945,'第十九节末段'),(1102,1109,1020,1024,0,'轮胎讨论'),(1110,1110,1026,1026,947,'第二十一节题')]:
 fragment=lines[a-1100:z-1099];txt=unescape(re.sub('<[^>]+>','','\n'.join(fragment))).strip()
 assert txt=='\n'.join(raw[r-1:s]),(a,len(txt))
 if j:assert book[j-1]==txt
 else:assert txt+'\n'==(d/'附录/013.txt').read_text()
 ev.append(['S0560',t,a,z,r,s,j or '附录13',len(''.join(txt.split())),sha((txt+'\n').encode()),sha(b),o['旧页快照']])
emit('gap','编号 性质 网页起行 网页止行 存文起行 存文止行 选本行或附录 非空白字符 文字加末换行SHA256 十一行原片段SHA256 快照',ev)
print('五部',len(parts),'件',sum(int(r[3])for r in info),'字，原分选',sum(r[-1]for r in info),'字，16入口。')
