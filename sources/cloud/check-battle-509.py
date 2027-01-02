"""参数为私库、公库、北朝库、北朝镜像库。验证三帖与五题新旧版本的衔接。"""
from pathlib import Path
import csv,json,subprocess,hashlib,sys,re,html,unicodedata,io
if not __debug__:raise SystemExit('需启用断言')
v,p,n,m=map(Path,sys.argv[1:5]);build='--make'in sys.argv
c=p/'sources/cloud';d=Path('pick509')if build else c
priv=d if build else v/'cloud/509'
def sha(x):return hashlib.sha256(x).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def compact(s):return ''.join(s.split())
def get(r,f):return subprocess.check_output(['git','-C',r,'show',f])
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def emit(name,head,arr):
 z=io.StringIO();w=csv.writer(z,lineterminator='\n');w.writerow(head.split());w.writerows(arr)
 f=d/(name+'-509.csv');a=z.getvalue().encode('utf-8-sig')
 if build:f.write_bytes(a)
 assert f.read_bytes()==a
 print(name,len(arr))
a='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';b='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
x='content/beichao/39277.md';y='content/9025/039277.md'
A=['']+get(n,a+':'+x).decode().splitlines();B=['']+get(m,b+':'+y).decode().splitlines()
u='https://github.com/lzjluzijie/beichao/blob/'+a+'/'+x+'#L';w='https://github.com/lzjluzijie/lgqm-sjk/blob/'+b+'/'+y+'#L'
places=[(152,859614,2238,1982,'塞那提斯','提议续写'),(153,859672,2244,1988,'钱水廷','邀接写'),(154,859894,2256,1998,'塞那提斯','确认分工'),(165,863221,2396,2122,'塞那提斯','前文'),(166,863261,2402,2128,'塞那提斯','续帖'),(167,865228,2414,2140,'平成球圣','后文')]
f=priv/'records/posts.json'
if build:
 z=json.loads((d/'39277.json').read_text())['posts']
 assert all(z[j-1]['uid']==7279 for j,*t in places if j in (152,154,165,166))
 assert len(z)==592
 f.write_text(json.dumps({str(j):{k:z[j-1][k]for k in ('pid','post_time','content')}for j,*_ in places},ensure_ascii=False,indent=1)+'\n')
posts=json.loads(f.read_text());table=[];body={}
for j,pid,i,l,author,kind in places:
 t=posts[str(j)];assert t['pid']==pid
 assert A[i]==B[l] and A[i].startswith(author+' 于 '+t['post_time'])
 raw=t['content'];s=html.unescape(re.sub('<[^>]+>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',raw)))
 body[j]=s.strip()
 table.append([j,author,pid,t['post_time'],kind,sha(raw.encode()),u+str(i),w+str(l)])
emit('battle-posts','存页顺序 署名 发文号 发文时间 作用 原发内容SHA256 北朝 镜像',table)
assert '我们就可以接上了'in body[153] and '明天中午写'in body[154]
old=v/'cloud/020/2247';base=(old/'02 整理正文.txt').read_bytes()
assert sha(base)=='393396f757c1c25d3e08078f020421fe3d21c7dfad9b46985afed4ba1dbc17b3'
assert base==get(p,'8d940d2210953ba4355f4dcbe75d93cd8c977c2d:sources/cloud/text/2247/manuscript.txt')
parts=[(old/f'分章/{i:03}.txt').read_bytes() for i in range(1,6)]
assert b''.join(parts)==base
orig=base.decode().splitlines(True);assert len(orig)==289
page=(old/'对照/原页.txt').read_bytes()
assert sha(page)=='49be0cf8dad43d6ac7de04077669cc8d0d5578e62773d912d47345c3adfab7c1'
src=page.decode().splitlines()
assert norm(src[321])==norm(orig[276]) and norm(src[323])==norm(orig[278]) and not src[322].strip()
assert '三人' in rows(old/'附录目录.csv')[0]['分件名']
assert all(k in (old/'附录/001.txt').read_text()for k in ['平成球圣','塞那提斯','auv'])
z=body[166].splitlines();assert len(z)==4 and all(z)
assert all(compact(r)==compact(A[2404+2*i])==compact(B[2130+2*i])for i,r in enumerate(z))
assert z[0].count('上的的士兵')==1 and '帮扣开'in z[2]
assert all(norm(r)not in norm(base.decode())for r in z)
proof=[]
for j,start,end,l,r,ll,rr in [(165,229,277,2398,2398,2124,2124),(167,279,289,2418,2428,2144,2154)]:
 def clean(t):return norm(t).removeprefix('才注意是标准型号和谐轮')
 origspan=''.join(orig[start-1:end])
 val=norm(origspan)
 assert val==clean(body[j])==clean(''.join(A[l:r+1]))==clean(''.join(B[ll:rr+1])),j
 assert len(val)==(1884 if j==165 else 1244)
 proof.append([posts[str(j)]['pid'],start,end,start+(8 if j==167 else 0),end+(8 if j==167 else 0),len(val),sha(val.encode()),u+str(l)+'-L'+str(r),w+str(ll)+'-L'+str(rr)])
emit('battle-sides','发文号 旧起 旧止 新起 新止 归一字数 归一SHA256 北朝 镜像',proof)
sel=[z[0].replace('上的的士兵','上的士兵'),*z[1:]]
emit('battle-lines','增补段 发文号 新稿行 第五件行 发文段SHA256 选段SHA256 校订 北朝 镜像',[[i+1,863261,279+i*2,153+i*2,sha(t.encode()),sha(sel[i].encode()),['上的的士兵→上的士兵，去一重字','照录','帮扣开依原字，未擅改动词','照录'][i],u+str(2404+2*i),w+str(2130+2*i)]for i,t in enumerate(z)])
assert orig[277]=='\n'
addition=''.join(t+'\n\n'for t in sel)
res=(''.join(orig[:278])+addition+''.join(orig[278:])).encode()
assert b''.join(res.splitlines(True)[:278]+res.splitlines(True)[286:])==base
assert res.count(addition.encode())==1 and len(res.splitlines())==297 and addition.count('“')==addition.count('”') and addition.count('‘')==addition.count('’')
if build:
 dest=d/'2247';(dest/'分章').mkdir(parents=True,exist_ok=True)
 (dest/'02 整理正文.txt').write_bytes(res)
 for j,text in enumerate(parts[:4]+[res[len(b''.join(parts[:4])):]],1):(dest/f'分章/{j:03}.txt').write_bytes(text)
else:
 dest=c/'text/2247'
 assert (dest/'manuscript.txt').read_bytes()==res==b''.join((dest/f'chapters/{j:03}.txt').read_bytes()for j in range(1,6))
 assert all((dest/f'chapters/{j:03}.txt').read_bytes()==parts[j-1] for j in range(1,5))
 assert rows(c/'editions-509.csv')[0]['整理SHA256']==sha(res)
print(len(compact(body[166])),len(compact(addition)),len(compact(res.decode())),sha(res))
