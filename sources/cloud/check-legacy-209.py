"""复验旧页行序、叙事正文、另存范围及四处标点。用法为 python3 check-legacy-209.py 私库目录 只读原库目录。"""
import hashlib,csv,re,io,sys,subprocess
from pathlib import Path
from urllib.parse import unquote
if not __debug__:raise SystemExit('需启用断言')
V,O=map(Path,sys.argv[1:3]);base=Path(__file__).resolve().parent
build=__name__=='__assemble__'
D=base if build else V/'cloud/209'
hist=V/'library/临高启明同人底稿总集'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,b):
 if build:
  p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 assert p.read_bytes()==b,p.name
def table(n,h,ls):
 f=io.StringIO();w=csv.writer(f,lineterminator='\n');w.writerow(h.split());w.writerows(ls)
 save(base/(n+'-209.csv'),f.getvalue().encode('utf-8-sig'))
W=[];N=[];L=[];P=[];E=[];R=[]
idx={x['卷号']:x for x in csv.DictReader((hist/'底稿索引.csv').open(encoding='utf-8-sig'))}
for k,sl,ul in [('2528',27,range(13,19)),('2612',26,[14,15]),('2914',14,[10]),('2791',26,[11])]:
 d=D/k;r=idx[k];b=(hist/r['文件']).read_bytes();assert sha(b)==r['SHA256']
 save(d/'00 存本.txt',b)
 a=['']+b.decode('utf-8-sig').splitlines()
 url=r['来源'];rev,path=url.split('blob/')[1].split('/',1)
 assert rev=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
 raw=subprocess.check_output(['git','-C',O,'show',rev+':'+unquote(path).split('#')[0]])
 x=['']+raw.decode().splitlines();assert '未完结'in x[sl] and r['作者'] in ''.join(x[:sl])
 f,=V.glob('library/*续校/*/'+k+' */02 *.txt')
 if k=='2791':assert f.read_text().splitlines()==[s.split('http')[0].rstrip() if j in (5,9)else s for j,s in enumerate(a)if j>=3]
 else:assert f.read_bytes()==b
 W.append([k,r['作品'],r['作者'],url,sha(raw),sha(b),sha(f.read_bytes()),sl,'未完结'])
 for i in ul:L.append([k,i,re.search(r'https?://[^\s\]]+',x[i]).group()])
 j=0;ids=[]
 for i,t in enumerate(a):
  if not t:continue
  j=next(q for q in range(j+1,len(x))if t.strip()in x[q]);ids.append(i)
  N.append([k,i,j,sha(t.encode()),sha(x[j].encode())])
 def note(i,s):R.append([k,i,1,len(a[i]),s])
 def fix(i,j,u,v,n):
  t=a[i];assert t[j-1:j-1+len(u)]==u and j<=len(t)+1
  a[i]=t[:j-1]+v+t[j-1+len(u):]
  E.append([k,i,j,u,v,n,sha(t.encode()),sha(a[i].encode())])
 if k=='2528':
  parts=[(i,j-2,a[i])for i,j in zip([1,15,85,117,141,245,343],[15,85,117,141,245,343,431])];ap=[]
  note(343,'存页第六章，知乎六个章节入口未单列序章')
 if k=='2612':
  start=[5,71,163,237,287,333];ref=[61,157,225,281,325,367]
  parts=[(i,j-2,a[7 if i==5 else i])for i,j in zip(start,ref)]
  ap=[(1,3,'概要和背景')]+[(i,j-2,'第%d节参考文献'%n)for n,(i,j)in enumerate(zip(ref,start[1:]+[373]),1)]
  for i in ref:assert a[i]=='参考文献：'
  for i,j in [(57,59),(265,269),(315,321)]:note(i,'跨段引语至旧%d行，保留'%j)
  note(363,'著作权讨论中提及歌词，保留人物讨论')
  fix(131,118,'“','‘','同段内引开');fix(131,122,'”','’','同段内引闭')
 if k=='2914':
  parts=[(1,9,'教育、心理学')];ap=[(11,11,'未完待续')];note(11,'待转正不影响同人资格，结尾另标未完')
 if k=='2791':
  parts=[(11,79,'计算机三维颅面复原')];ap=[(1,9,'首发与导流'),(81,81,'未完提示与票务说明')]
  for i,why in [(11,'口授结束，13行转场'),(27,'厨师答话结束，29行换人另开引语')]:fix(i,len(a[i])+1,'','”',why)
  note(81,'未完提示及推荐票等附言另存')
 used=[];body=''
 for folder,ls in [('分章',parts),('附录',ap)]:
  pos=1
  for num,(l,h,title)in enumerate(ls,1):
   z=[i for i in ids if l<=i<=h];assert z[0]==l and z[-1]==h;used.extend(z)
   chunk=''.join(a[i]+'\n'for i in z);save(d/folder/('%03d.txt'%num),chunk.encode())
   P.append([k,folder,num,title,f'{l}–{h}',pos,pos+len(z)-1,len(''.join(chunk.split())),sha(chunk.encode())])
   if folder=='分章':body+=chunk
   pos+=len(z)
 assert sorted(used)==ids and body.count('“')==body.count('”') and body.count('‘')==body.count('’')
 save(d/'02 整理正文.txt',body.encode());print(k,len(parts),len(ap),len(''.join(body.split())))
table('positions','编号 类别 顺序 件名 旧稿范围 起行 止行 非空白字符 SHA256',P)
table('edits','编号 旧行 旧列 原符 新符 校记 改前段SHA256 改后段SHA256',E)
table('ranges','编号 旧行 首列 末列 处理',R)
table('witness','编号 作品 署名 快照 旧页SHA256 底稿SHA256 续校SHA256 完结栏行号 状态',W)
table('links','编号 旧页行 原发或作者入口',L)
table('nodes','编号 旧行 原页行 旧段SHA256 页行SHA256',N)
