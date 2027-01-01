"""在私存、公库、北朝、资料库及帖子存档上核对春晚回帖及撤稿状态。先传批次目录。"""
from pathlib import Path
import hashlib,subprocess,re,sys,csv,gzip,json,html
if not __debug__:raise SystemExit('请启用断言')
B='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
K='S0920'
T='临高春晚与兰度的艺术人生（回帖拟题）'
def sha(b):return hashlib.sha256(b).hexdigest()
def compact(t):return ''.join(t.split())
def load(p):
 with p.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def git(p,rev,name):return ['']+subprocess.check_output(['git','-C',p,'show',rev+':'+name]).decode('utf-8-sig').splitlines()
def ref(k,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{B}/content/beichao/{k}.md#L{i}-L{j}'
def mirror(k,i,j):return f'https://github.com/lzjluzijie/lgqm-sjk/blob/{M}/content/9025/{k}.md#L{i}-L{j}'
def build(root,V,P,N,S,Z,write=False):
 def save(x,b):
  f=root/K/x
  if write:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  assert f.read_bytes()==b
 def table(x,header,r):
  f=root/x
  if write:
   with f.open('w',encoding='utf-8-sig',newline='')as fp:csv.writer(fp,lineterminator='\n').writerows([header.split()]+r)
  with f.open(encoding='utf-8-sig')as fp:assert list(csv.reader(fp))==[header.split()]+[list(map(str,y))for y in r]
 posts={}
 with gzip.open(Z)as fp:
  for y in fp:
   if b'"tid": 214501,'not in y and b'"tid": 715326,'not in y:continue
   obj=json.loads(y);posts[obj['tid']]=obj
   if len(posts)==2:break
 rows=[]
 for tid,who in [(214501,'look234'),(715326,'十二月夜空')]:
  a=git(N,B,f'content/beichao/{tid}.md');m=git(S,M,f'content/9025/{tid}.md')
  def record(pid,i,j,u,v):
   p,=[p for p in posts[tid]['posts'] if p['pid']==pid]
   assert p['uid']==posts[tid]['author'] and a[i]==m[u]and a[i].startswith(who+' 于 '+p['post_time'])
   raw=p['content']
   rows.append([tid,pid,who,p['post_time'],sha(raw.encode()),ref(tid,i,j),mirror(tid,u,v)])
   return raw
  if tid==214501:
   raw=record(3830999,176,194,166,182)
   def plain(x):return re.sub(r'\[motazra\]\([^)]+\)','motazra',x)
   t=[plain(a[j])for j in [188,192,194]]
   assert t==[plain(m[j])for j in [176,180,182]]
   body=compact(html.unescape(re.sub('<[^>]+>','',raw.split('</blockquote>')[1])))
   assert body==compact(t[0]+'-'*137+t[1]+t[2])
   assert compact(a[190]).replace(chr(92),'')=='-'*137
   assert not re.search('[＊*■□�]',''.join(t))
   save('00 存本.txt',('\n'.join(a[176:195])+'\n').encode())
   save('对照/资料库.txt',('\n'.join(m[166:183])+'\n').encode())
   save('原发/3830999.txt',raw.encode())
   parts=[];ch=[]
   for j,txt,head,lo,hi in [(1,t[:1],'春晚总导演',188,188),(2,t[1:],'兰度的艺术人生',192,194)]:
    b=('\n'.join(txt)+'\n').encode();save(f'分章/{j:03}.txt',b);parts.append(b)
    ch.append([K,j,head,j,1 if j==1 else 3,len(compact(b.decode())),sha(b),ref(tid,lo,hi)])
   b=b''.join(parts);save('02 整理正文.txt',b)
   table(K+'/目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',ch)
   print('两场合计',len(compact(b.decode())),len(re.sub(r'[\W_]+','',b.decode())))
  else:
   assert '飞云号上的钱朵朵'in posts[tid]['title']
   record(10459619,10,12,10,12)
   for i,pid in zip([20,28,36,44,52,60,68,100,108],[10459628,10459629,10459635,10459636,10459637,10459639,10459642,10459664,10459669]):
    raw=record(pid,i-4,i,i-4,i)
    assert a[i]==m[i]=='编辑掉'and '编辑掉'in raw
   raw=record(10470162,204,214,194,202)
   assert a[214]==m[202] and '版主'in a[214]and '删除'in raw
 table('posts-184.csv','帖号 发文号 署名 时间 内容字段SHA256 北朝 资料库',rows)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
