"""从北朝帖子、两份公开存档和原图复核芳草地报道。"""
import csv,sys,re,hashlib,json,subprocess,gzip,html,struct
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
B='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
K='S0918'
T='芳草地开展祭扫烈士公墓活动'
A='翔龙'
F='img/185037jquyqoddpod2pttd.png'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return ''.join(x.split())
def git(p,h,f):return subprocess.check_output(['git','-C',p,'show',h+':'+f])
def ref(i,j):return f'https://github.com/lzjluzijie/beichao/blob/{B}/content/beichao/736300.md#L{i}-L{j}'
def copy(a,b):return f'https://github.com/lzjluzijie/lgqm-sjk/blob/{M}/content/9025/736300.md#L{a}-L{b}'
def build(root,north,mirror,archive,write=False):
 def save(x,b):
  f=root/K/x
  if write:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  assert f.read_bytes()==b
 def table(x,header,r):
  f=root/x
  if write:
   with f.open('w',encoding='utf-8-sig',newline='')as fp:
    csv.writer(fp,lineterminator='\n').writerows([header.split()]+r)
  with f.open(encoding='utf-8-sig')as fp:
   assert list(csv.reader(fp))==[header.split()]+[list(map(str,y))for y in r]
 raw=git(north,B,'content/beichao/736300.md');z=git(mirror,M,'content/9025/736300.md')
 t=['']+raw.decode().splitlines();a=['']+z.decode().splitlines()
 assert T in t[4] and T in a[4]and t[5]==a[5]=='author: '+A
 with gzip.open(archive)as fp:
  d=next(json.loads(y)for y in fp if b'"tid": 736300,'in y and json.loads(y)['tid']==736300)
 assert d['title']==T and len(d['posts'])==5
 posts={p['pid']:p for p in d['posts']if p['uid']==d['author']}
 assert list(posts)==[11142887,11143239,11143355]
 pic=git(north,B,F)
 assert F in t[12] and F.split('/')[1] in a[12] and pic.startswith(b'\x89PNG') and struct.unpack('>II',pic[16:24])==(640,480)
 save('原图.png',pic)
 save('00 存本.txt',('\n'.join(t[1:25])+'\n').encode())
 save('对照/资料库首帖.txt',('\n'.join(a[1:19])+'\n').encode())
 table('picture-181.csv','编号 发文号 格式 宽 高 SHA256 原图 说明',[[K,11142887,'PNG',640,480,sha(pic),f'https://github.com/lzjluzijie/beichao/blob/{B}/{F}','墓园题字，正文自足。作者答复说明图中文字经修改']])
 notes=[];ann=[];ch=[]
 for s,(pid,i,j,u,v,name) in enumerate([(11142887,10,24,10,18,'祭扫报道'),(11143239,34,42,28,34,'作者答题图处理'),(11143355,52,60,44,50,'作者答祭扫对象')]):
  p=posts[pid];x=p['content']
  assert t[i]==a[u] and t[i].startswith(A+' 于 '+p['post_time'])
  body=canon(html.unescape(re.sub('<[^>]+>','',x)))
  assert canon(t[j])==canon(a[v]) and body.endswith(canon(t[j]))
  assert not any(a in t[j]for a in ['*','＊','�','□','■'])
  b=(t[j]+'\n').encode()
  notes.append([K,name,pid,p['post_time'],len(canon(t[j])),sha(x.encode()),sha(b),ref(i,j),copy(u,v)])
  if s:
   assert 'blockquote' in x
   save(f'附录/{s:03}.txt',b)
   ann.append([K,s,name,len(canon(t[j])),sha(b),ref(i,j)])
  else:
   assert t[j].startswith('【临高时报社1635年1月27日电】')and t[j].endswith('。')and t[j].count('“')==t[j].count('”')==2 and '2018-1-27 19:16' in x
   save('02 整理正文.txt',b);save('分章/001.txt',b)
   ch.append([K,1,T,1,1,len(canon(t[j])),sha(b),ref(j,j)])
 table(K+'/目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',ch)
 table(K+'/附录目录.csv','编号 顺序 分件名 非空白字符 SHA256 来源',ann)
 table('posts-181.csv','编号 分类 发文号 发文时间 非空白字符 原字段SHA256 分件SHA256 北朝库 资料库',notes)
 print('北朝三帖、两处正文存本及原图核合',ch[0][5],ch[0][6])
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
def compare(root,cloud,write=False):
 from difflib import SequenceMatcher
 from unicodedata import normalize
 def norm(x):return re.sub(r'[\W_]+','',normalize('NFKC',x).casefold())
 with (cloud/'text/index.csv').open(encoding='utf-8-sig')as f:catalog={x['编号']:x for x in csv.DictReader(f)}
 vals=['本号 对照号 对照篇名 对照分件 对照SHA256 归一最长同文'.split()]
 a=norm((root/K/'02 整理正文.txt').read_text())
 for j in ('S0764','N0086','2182','S0780'):
  x=catalog[j];b=(cloud/'text'/x['正文']).read_bytes()
  assert sha(b)==x['选本SHA256']
  n=SequenceMatcher(None,a,norm(b.decode()),autojunk=False).find_longest_match().size
  vals.append([K,j,x['作品'],x['正文分件'],sha(b),str(n)])
 f=root/'comparisons-181.csv'
 if write:
  with f.open('w',encoding='utf-8-sig',newline='')as fp:csv.writer(fp,lineterminator='\n').writerows(vals)
 with f.open(encoding='utf-8-sig')as fp:assert vals==list(csv.reader(fp))
 print('近题与合集核合',[(x[1],x[-1])for x in vals[1:]])
if __name__=='__main__':compare(Path(sys.argv[1]),Path(__file__).resolve().parent)
