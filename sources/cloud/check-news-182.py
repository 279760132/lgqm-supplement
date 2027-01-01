"""在私存、公库、北朝、资料库及帖子存档上核对两份署名。先传批次目录。"""
from pathlib import Path
import hashlib,subprocess,re,sys,csv,gzip,json,html
if not __debug__:raise SystemExit('请启用断言')
B='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
K='S0919'
T='“立春”号上的受降仪式（回帖拟题）'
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
   if b'"tid": 726211,'not in y and b'"tid": 712984,'not in y:continue
   obj=json.loads(y);posts[obj['tid']]=obj
   if len(posts)==2:break
 rows=[]
 for tid,pid,who,start,end,u,v in [(726211,10833998,'项天鹰',164,168,150,154),(712984,10383920,'翔龙',10,12,10,12)]:
  a=git(N,B,f'content/beichao/{tid}.md');m=git(S,M,f'content/9025/{tid}.md')
  p,=[p for p in posts[tid]['posts'] if p['pid']==pid]
  assert a[start]==m[u] and a[start].startswith(who+' 于 '+p['post_time'])
  assert (posts[tid]['author']==p['uid'])==(tid==712984)
  raw=p['content'];body=compact(html.unescape(re.sub('<[^>]+>','',raw)))
  rows.append([tid,pid,who,p['post_time'],sha(raw.encode()),ref(tid,start,end),mirror(tid,u,v)])
  if tid==726211:
   assert body==compact(a[166]+a[168])==compact(m[152]+m[154])
   assert a[166].endswith('号。') and '日本'not in a[166]and '日本'in a[168][:12] and '篡明'in a[168]
   assert not re.search(r'[*＊�■□]',a[166]+a[168])
   save('00 存本.txt',('\n'.join(a[start:end+1])+'\n').encode())
   save('对照/资料库.txt',('\n'.join(m[u:v+1])+'\n').encode())
   save('原发/10833998.txt',raw.encode())
   story=(a[166]+'\n').encode();appendix=(a[168]+'\n').encode()
   save('02 整理正文.txt',story);save('分章/001.txt',story);save('附录/001.txt',appendix)
   table(K+'/目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',[[K,1,T,1,1,len(compact(a[166])),sha(story),ref(tid,164,166)]])
   table(K+'/附录目录.csv','编号 顺序 分件名 非空白字符 SHA256 来源',[[K,1,'同帖何鸣演说，导语国名待核',len(compact(a[168])),sha(appendix),ref(tid,168,168)]])
   print('报道和演说',len(compact(a[166])),len(compact(a[168])))
  else:
   t=a[12].split('编辑 ')[1].split('![]')[0]
   assert compact(t)in body and compact(t)in compact(m[12])
   f,=V.glob('library/*/原卷与补遗/2014 */正文/0038 *.txt')
   b=f.read_bytes();c=b.decode('utf-8-sig').splitlines()
   assert c[0]=='作者：翔龙' and c[-1][26]=='但'and t[26:28]=='惟因'and c[-1][:26]+'惟因'+c[-1][27:]==t
   x,=[x for x in load(P/'catalog.csv')if x['卷号']=='2014'and x['篇名']=='阉人']
   assert x['原底稿SHA256']==sha(b)
   a1,=[x for x in load(V/'records/audio/底稿对照.csv')if x['卷号']=='2014'and x['标题']=='阉人']
   a2,=[x for x in load(V/'records/audio/逐集视频.csv')if x['卷号']=='2014'and x['标题'].endswith('阉人')]
   assert a1['SHA256']==sha(b)and a1['原序']==a2['分P']=='38' and a2['说明']=='已匹配'
   table('variant-182.csv','编号 目录题 原序 对照段首列 合集字 单发字 合集SHA256 单发段SHA256 原发号 处理',[[2014,'阉人',38,27,'但','惟因',sha(b),sha(t.encode()),pid,'已制，不重排']])
 table('posts-182.csv','帖号 发文号 署名 时间 内容字段SHA256 北朝 资料库',rows)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
