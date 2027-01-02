"""私库 公库 北朝库 北朝镜像库。按发文号对照首稿、勘误、成品分集和新版指纹。"""
from pathlib import Path
import csv,json,subprocess,hashlib,sys,re,html,unicodedata,io
if not __debug__:raise SystemExit('请启用断言')
v,p,n,m=map(Path,sys.argv[1:5]);build='--make'in sys.argv
c=p/'sources/cloud';d=Path('dig508')if build else c
priv=d if build else v/'cloud/508'
def sha(x):return hashlib.sha256(x).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def compact(s):return ''.join(s.split())
def get(r,f):return subprocess.check_output(['git','-C',r,'show',f])
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def emit(name,head,arr):
 z=io.StringIO();w=csv.writer(z,lineterminator='\n');w.writerow(head.split());w.writerows(arr)
 f=d/(name+'-508.csv');a=z.getvalue().encode('utf-8-sig')
 if build:f.write_bytes(a)
 assert f.read_bytes()==a
 print(name,len(arr))
a='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';b='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
x='content/beichao/687942.md';y='content/9025/687942.md'
A=['']+get(n,a+':'+x).decode().splitlines();B=['']+get(m,b+':'+y).decode().splitlines()
u='https://github.com/lzjluzijie/beichao/blob/'+a+'/'+x+'#L';w='https://github.com/lzjluzijie/lgqm-sjk/blob/'+b+'/'+y+'#L'
places=[(440,10164545,7200,5650,'一则'),(539,10307735,8564,6730,'N0025'),(1683,11470081,23588,19040,'二则'),(2122,11934727,28564,23168,'N0026首帖'),(2123,11934728,28574,23178,'N0026续帖'),(2146,12002965,28770,23360,'读者质疑'),(2152,12006767,28838,23418,'作者勘误')]
f=priv/'records/posts.json'
if build:
 z=json.loads(Path('dig506/687942.json').read_text())['posts']
 assert all(z[j-1]['uid']==4604 for j,*t in places if j!=2146)
 assert sum(q['uid']==4604 for q in z)==42
 f.write_text(json.dumps({str(j):{k:z[j-1][k]for k in ('pid','post_time','content')}for j,*_ in places},ensure_ascii=False,indent=1)+'\n')
posts=json.loads(f.read_text());table=[];body={}
for j,pid,i,l,kind in places:
 t=posts[str(j)];assert t['pid']==pid
 author='punishment' if j==2146 else 'Avo17000'
 assert A[i]==B[l] and A[i].startswith(author+' 于 '+t['post_time'])
 raw=t['content'];s=html.unescape(re.sub('<[^>]+>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',raw)))
 body[j]=s
 table.append([j,author,pid,t['post_time'],kind,sha(raw.encode()),u+str(i),w+str(l)])
emit('fish-posts','存页顺序 署名 发文号 发文时间 身份 原发内容SHA256 北朝 镜像',table)
assert '鳕鱼' in posts['2146']['content'] and '一般cod' in A[28782] and '一般cod'in compact(B[23368])
assert 'punishment' in posts['2152']['content'] and '一般cod' in posts['2152']['content']
assert '我想写的是鲭鱼mackerel，然后写成了鳕鱼cod' in compact(body[2152])==compact(A[28844])==compact(B[23422])
h=v/'library/临高启明同人底稿总集';r=v/'records/audio'
matched=[];jots=[]
for j,ix,name in [(440,9,'一则'),(1683,10,'二则')]:
 t,=[q for q in rows(h/'底稿索引.csv') if q['卷号']=='2002' and q['原序']==str(ix) and q['分类']=='正文']
 ref,=[q for q in rows(r/'底稿对照.csv')if q['卷号']=='2002'and q['原序']==str(ix) and q['分类']=='正文']
 video,=[q for q in rows(r/'逐集视频.csv')if q['卷号']=='2002'and q['BV']=='BV1gz11zVEVC' and q['分P']==str(ix)]
 assert ref['标题']==name and video['标题'].endswith(name)
 data=(h/t['文件']).read_bytes();assert sha(data)==ref['SHA256']==t['SHA256']
 story=norm(body[j].replace('先来一段。','').replace('后面会接着来……',''))
 assert story==norm(data.decode().split('Avo17000',1)[1])==norm(''.join((p/f'content/2002/{ix:04}.md').read_text().splitlines()[15:]))
 i1,i2,l1,l2=(7204,7250,5654,5700) if j==440 else (23592,23604,19044,19056)
 assert story==norm(''.join(A[i1:i2+1]))==norm(''.join(B[l1:l2+1]))
 matched.append([posts[str(j)]['pid'],name,'2002',ix,len(story),sha(story.encode()),t['SHA256'],video['标题'],video['B站'],'项目已制同版本，不另建号'])
emit('fish-excluded','发文号 题名 项目卷号 原序 归一字数 归一SHA256 项目底稿SHA256 分集题名 分集链接 结论',matched)
k='N0026';g=v/'cloud/023'/k
base=(g/'02 整理正文.txt').read_bytes()
assert sha(base)=='d71e0b12aa8ac67b9208483d8f9ee88cae9dfa211cc1935c2b330a34172ecdec'
assert base==b''.join((g/f'分章/{j:03}.txt').read_bytes()for j in [1,2])
assert norm(body[539].split('伦敦。',1)[1])==norm((c/'text/N0025/manuscript.txt').read_text())
assert norm(body[2122])==norm((g/'附录/001.txt').read_text()+(g/'分章/001.txt').read_text())
assert norm(body[2123])==norm((g/'分章/002.txt').read_text())
lines=base.decode().splitlines()
assert len(lines)==15 and base.decode().count('鳕')==1 and '这鱼叫做鳕鱼' in lines[8]
for i,q in enumerate(lines[::2]):
 l,m0=(28570,23174) if i==0 else (28576+2*i,23180+2*i)
 assert compact(A[l])==compact(B[m0])==compact(q),l
 new=q.replace('鳕鱼','鲭鱼')
 jots.append([k,i*2+1,u+str(l),w+str(m0),sha(q.encode()),sha(new.encode()),'鳕鱼→鲭鱼' if q!=new else '保持',u+'28844'if q!=new else ''])
emit('fish-lines','编号 选本行 北朝 镜像 原行SHA256 校后行SHA256 校订 作者说明',jots)
val=base.decode().replace('鳕鱼','鲭鱼').encode()
assert len(compact(val.decode()))==2002 and val.decode().replace('鲭鱼','鳕鱼').encode()==base
if build:
 out=d/k;(out/'分章').mkdir(parents=True,exist_ok=True)
 (out/'02 整理正文.txt').write_bytes(val)
 for i in [1,2]:
  rel=f'分章/{i:03}.txt';(out/rel).write_text((g/rel).read_text().replace('鳕鱼','鲭鱼'))
else:
 book=c/'text'/k
 assert val==(book/'manuscript.txt').read_bytes()==b''.join((book/f'chapters/{i:03}.txt').read_bytes()for i in [1,2])
 assert (g/'分章/001.txt').read_bytes()==(book/'chapters/001.txt').read_bytes()
 assert sha(val)==rows(c/'editions-508.csv')[0]['整理SHA256']
print(sha(val))
