"""在私存、公库、北朝、资料库及帖子存档上核对异署改写及旧页连载。先传批次目录。"""
from pathlib import Path
import hashlib,subprocess,re,sys,csv,gzip,json,html
if not __debug__:raise SystemExit('请启用断言')
B='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
K="2814-18"
from difflib import SequenceMatcher
import unicodedata
def norm(t):return re.sub(r"[\W_]+","",unicodedata.normalize("NFKC",t).casefold())
def sha(b):return hashlib.sha256(b).hexdigest()
def compact(t):return ''.join(t.split())
def load(p):
 with p.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def git(p,rev,name):return ['']+subprocess.check_output(['git','-C',p,'show',rev+':'+name]).decode('utf-8-sig').splitlines()
def ref(k,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{B}/content/beichao/{k}.md#L{i}-L{j}'
def mirror(k,i,j):return f'https://github.com/lzjluzijie/lgqm-sjk/blob/{M}/content/9025/{k}.md#L{i}-L{j}'
def build(root,V,P,N,S,Z,archive,original,write=False):
 def save(x,b):
  f=root/key/x
  if write:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  assert f.read_bytes()==b
 def table(x,header,r):
  f=root/x
  if write:
   with f.open('w',encoding='utf-8-sig',newline='')as fp:csv.writer(fp,lineterminator='\n').writerows([header.split()]+r)
  with f.open(encoding='utf-8-sig')as fp:assert list(csv.reader(fp))==[header.split()]+[list(map(str,y))for y in r]
 from lxml import html as web
 def raw(k):
  base=V/'library/临高启明同人底稿总集'
  r,=[r for r in load(base/'底稿索引.csv')if r['卷号']==k]
  b=(base/r['文件']).read_bytes()
  assert sha(b)==r['SHA256']
  return b,['']+b.decode('utf-8-sig').splitlines()
 def join(seq):return ('\n'.join(seq)+'\n').encode()
 def split(raw):return raw.decode().splitlines()
 def idmap(d):return {p['pid']:p for p in d['posts']}
 def size(x):return len(compact(x.decode()))
 def book(parts,ann):
  i=1;r=[];y=[]
  for j,(title,b,url)in enumerate(parts,1):
   marks=''.join(re.findall('[“”‘’"]',b.decode()))
   assert re.fullmatch('(?:“(?:‘’)*”|‘’)*',marks),(key,marks[:64])
   save(f'分章/{j:03}.txt',b)
   r.append([key,j,title,i,i+len(split(b))-1,size(b),sha(b),url]);i+=len(split(b))
  for j,(title,b,url)in enumerate(ann,1):
   save(f'附录/{j:03}.txt',b);y.append([key,j,title,size(b),sha(b),url])
  table(key+'/目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',r)
  table(key+'/附录目录.csv','编号 顺序 分件名 非空白字符 SHA256 来源',y)
  b=b''.join(z for _,z,_ in parts)
  save('02 整理正文.txt',b);print(key,size(b),len(norm(b.decode())),len(r),len(y))
 key=K
 a=git(N,B,'content/beichao/670370.md');b=git(N,B,'content/beichao/667321.md')
 m=git(S,M,'content/9025/670370.md');l=git(S,M,'content/9025/667321.md')
 posts={}
 with gzip.open(Z)as f:
  for line in f:
   if b'"tid": 670370,'not in line and b'"tid": 667321,'not in line:continue
   d=json.loads(line);posts[d['tid']]=idmap(d)
   if len(posts)==2:break
 rec=[]
 for tid,pid,i,j,u,v in [(670370,9119069,10,32,10,32),(670370,9119073,36,42,36,42),(670370,9119450,46,48,46,48),(670370,9120319,70,78,68,74),(670370,9120733,82,90,78,84),(670370,9120734,94,102,88,94),(667321,9108120,4160,4262,2774,2826)]:
  g,h=(a,m)if tid==670370 else (b,l)
  p=posts[tid][pid];t=p['content'];who=g[i].split(' 于 ')[0]
  assert g[i]==h[u] and p['post_time'] in g[i] and norm(g[j])==norm(h[v])
  body=norm(html.unescape(re.sub('<[^>]+>','',t)))
  assert norm(g[j]) in body
  if pid==9119069:
   assert body==norm(''.join(a[12:33]))==norm(''.join(m[12:33]))
  if pid==9108120:assert body.endswith(norm(''.join(b[4166:4263])))
  rec.append([tid,pid,who,p['post_time'],sha(t.encode()),ref(tid,i,j),mirror(tid,u,v)])
  save(f'原发/{pid}.txt',t.encode())
 table('posts-185.csv','帖号 发文号 署名 时间 内容字段SHA256 北朝 资料库',rec)
 assert a[90]==a[102]and posts[670370][9120733]['uid']==posts[670370][9120734]['uid']
 save('00 存本.txt',join(a[10:33]))
 save('对照/发文及说明.txt',join(a[36:51]+a[70:103]))
 save('对照/资料库.txt',join(m[10:33]))
 save('对照/原节.txt',join(b[4160:4263]))
 _,c=raw('2814');part=c[1145:1194:2];rev=a[12:33:2]
 assert part==[x.strip('*')for x in b[4166:4263:4]]
 assert list(map(norm,part))==list(map(norm,l[2778:2827:2]))
 wiki=git(original,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/邪术同人急就章.txt')
 assert list(map(norm,part))==list(map(norm,wiki[1308:1358:2]))
 for mode in ['编校','续校']:
  f,=(V/'library').glob('*'+mode+'/*/2814 */02*.txt')
  assert norm(''.join(f.read_text(encoding='utf-8-sig').splitlines()[1144:1194]))==norm(''.join(part))
 edits=[]
 for j,indices in [(18,[399,404,423,455,488,524]),(24,[161,164,200,203,211,214,221,224,226,229,234,237,248,253,267,273,299,302,333,419,424,440])]:
  for col in indices:
   oldline=rev[(j-12)//2];q=oldline[col-1];q1={'“':'‘','”':'’'}[q]
   new=oldline[:col-1]+q1+oldline[col:]
   edits.append([K,j,col,q,q1,'引中引',sha(oldline.encode()),sha(new.encode())]);rev[(j-12)//2]=new
 table('edits-185.csv','编号 北朝行 原列 原符 新符 校记 改前段SHA256 改后段SHA256',edits)
 book([('第十八节 风水与道观3（改写）',join(rev),ref(670370,12,32))],[('改写者说明',join(a[38:43:2]),ref(670370,36,42)),('原作者对改写的评论',join([a[48]]),ref(670370,46,48)),('拟用版本及原作者答复',join([a[78],a[90]]),ref(670370,70,102))])
 trace=[]
 for i,x in enumerate(rev):
  for j,y in enumerate(part):
   block=SequenceMatcher(None,norm(x),norm(y),autojunk=False).find_longest_match()
   if block.size<8:continue
   trace.append([12+i*2,1145+j*2,4166+j*4,1308+j*2,block.a+1,block.b+1,block.size,sha(a[12+i*2].encode()),sha(y.encode())])
 table('moves-185.csv','改写行 历史行 原帖行 旧页行 改写归一起位 旧节归一起位 最长连续 改写段SHA256 旧节段SHA256',trace)
 print('段对',len(trace))
 key='2873'
 old,o=raw(key);save('00 存本.txt',old)
 for mode in ['编校','续校']:
  f,=(V/'library').glob('*'+mode+'/*/2873 */02*.txt');assert old==f.read_bytes()
 buf=(archive/'idx532.tmp').read_bytes()
 url=json.loads((archive/'idx532.json').read_text())['archived_snapshots']['closest']['url'].replace('http://','https://',1)
 p=web.fromstring(buf.decode()).get_element_by_id('mw-content-text')
 assert '"wgRevisionId":9366' in buf.decode()
 items=[e for e in p.xpath('.//h2|.//p')if e.sourceline>=475]
 assert [x.text_content().strip()for x in items]==o[1::2]and len(items)==50
 assert '未满15岁'in p.text_content() and '未完结'in p.text_content() and '3522430327'in buf.decode()
 assert o[71][:108]+o[71][-1]==o[85] and len(o[71])==118
 save('对照/存页440至547.html',b''.join(buf.splitlines(keepends=True)[439:547]));save('对照/存页回执.json',(archive/'idx532.json').read_bytes())
 table('nodes-185.csv','编号 旧行 存页行 标签 段SHA256 归属 快照 响应SHA256',[[key,j,e.sourceline,e.tag,sha(o[j].encode()),'附录1'if 73<=j<=81 else '附录2'if j==85 else '正文1'if j<=71 else '正文2',url,sha(buf)]for j,e in zip(range(1,100,2),items)])
 book([(o[1],join(o[1:72:2]),url),(o[83],join([o[83]]+o[87:100:2]),url)],[('作者说明及题名订正',join(o[73:82:2]),url),('第二题开头复述上题末段的短本',join([o[85]]),url)])
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
