"""依次传私存、北朝库、资料库、原始帖子压缩文件。可另传工作目录。"""
import csv,re,gzip,hashlib,unicodedata,html,json,sys,subprocess
from difflib import SequenceMatcher
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
BASE='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
SJK='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
K='N0004-24'
def git(p,ref,name):return subprocess.check_output(['git','-C',p,'show',ref+':'+name]).decode('utf-8-sig').splitlines()
def sha(b):return hashlib.sha256(b).hexdigest()
def compact(t):return ''.join(t.split())
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def pack(a):return ('\n'.join(a)+'\n').encode()
def link(a,b):return f'https://github.com/lzjluzijie/beichao/blob/{BASE}/content/beichao/724328.md#L{a}-L{b}'
def build(V,N,M,Z,root=None,write=False):
 if root is None:root=V/'cloud/179'
 def keep(name,b):
  f=root/K/name
  if write:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  assert f.read_bytes()==b
 def table(name,cols,values):
  f=root/name
  if write:
   with f.open('w',encoding='utf-8-sig',newline='')as out:
    w=csv.writer(out,lineterminator='\n');w.writerow(cols.split());w.writerows(values)
  with f.open(encoding='utf-8-sig')as fp:
   assert list(csv.reader(fp))==[cols.split()]+[list(map(str,v))for v in values]
 t=git(N,BASE,'content/beichao/724328.md')
 z=git(M,SJK,'content/9025/724328.md')
 f,=(V/'library').glob('*/续补/N0004 */04 主线待补.txt')
 a=['']+f.read_text().splitlines()
 h=(V/'cloud/024/2377/02 整理正文.txt').read_bytes()
 assert sha(h)=='50ca878c497542e6c779e6eef7c5499baf19bc79942b1c13685b71c3d5da49c7'
 with gzip.open(Z)as fp:
  d=next(json.loads(y) for y in fp if b'"tid": 724328,'in y and json.loads(y)['tid']==724328)
 assert d['title'].find('平民元老')>=0
 posts={p['pid']:p for p in d['posts']}
 source=[];comparison=[];edits=[];parts=[];extras=[];original=[];selected=[];first=1
 for j,(i,l,r,x,y,m,pid)in enumerate([(1540,1544,1586,1643,1689,1510,10808163),(1590,1594,1626,1691,1723,1560,10808169),(1630,1634,1674,1725,1765,1600,10808179),(1678,1682,1716,1767,1801,1648,10808194),(1720,1724,1758,1803,1839,1690,10808196)],24):
  post=posts[pid];assert post['uid']==d['author']and t[i-1].startswith('表情生动泰瑞尔 于 '+post['post_time'])
  raw=post['content'];v=compact(''.join(t[l-1:r]))
  assert v==compact(''.join(a[x:y+1]))==compact(''.join(z[m-1:m+r-l])) and v in compact(html.unescape(re.sub('<[^>]+>','',raw)))
  source.append([j,a[x].strip(),pid,post['post_time'],i,l,r,m,x,y,len(v),sha(v.encode()),sha(raw.encode()),link(i,r)])
  seq=SequenceMatcher(None,norm(v),norm(h.decode()),autojunk=False)
  blocks=seq.get_matching_blocks()
  comparison.append([j,len(norm(v)),max(q.size for q in blocks),sum(q.size for q in blocks if q.size>=15),'、'.join(str(q.a+1)+'/'+str(q.b+1)+'/'+str(q.size)for q in blocks if q.size>=15),'本次分选'if j<26 else '异版对照，未选'if j<28 else '公祭后续，未选'])
  if j>=26:continue
  k=j-23;keep(f'对照/{k:03}.txt',pack(t[i-1:r]));keep(f'原发/{pid}.txt',raw.encode())
  original.append(pack(t[l-1:r]+(['']if k==1 else[])))
  lines=[]
  for pos in range(x,y+1):
   s=a[pos].strip()
   if not s:continue
   if pos in (1649,1673,1689):
    col={1649:123,1673:38,1689:92}[pos]
    old='“'if pos!=1673 else ''
    assert s[col-1:col-1+len(old)]==old
    if pos==1673:assert s[col-1:].startswith('刘翔应答道')
    new=s[:col-1]+'”'+s[col-1+len(old):]
    edits.append([pos,col,old,'”',sha(s.encode()),sha(new.encode())])
    keep(f'对照/旧{pos}.txt',pack([s,new]))
    s=new
   assert re.fullmatch('(“”)*',''.join(u for u in s if u in '“”"‘’')) and not re.search('[■□*＊�]',s)
   lines.append(s)
  b=pack(['\n\n'.join(lines)]+(['']if k==1 else[]));selected.append(b)
  assert norm(v)==norm(b.decode())
  keep(f'分章/{k:03}.txt',b)
  end=first+len(b.splitlines())-1
  parts.append([K,k,lines[0],first,end,len(compact(b.decode())),sha(b),link(l,r)]);first=end+1
 for k,(j,label) in enumerate([(14,'作者卷首说明'),(946,'作者谈改编用典')],1):
  b=pack([t[j-1]]);keep(f'附录/{k:03}.txt',b)
  extras.append([K,k,label,len(compact(b.decode())),sha(b),link(j,j)])
 keep('00 存本.txt',b''.join(original));keep('02 整理正文.txt',b''.join(selected))
 table(K+'/目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',parts)
 table(K+'/附录目录.csv','编号 顺序 分件名 非空白字符 SHA256 来源',extras)
 table('guangzhou-179.csv','原章 章题 发文号 发文时间 署名行 起行 止行 镜像起行 旧稿起行 旧稿止行 非空白字符 去空白SHA256 原字段SHA256 出处',source)
 table('paired-179.csv','原章 归一长度 最长同文 有序匹配合计 原章起位及2377起位及长度 处理',comparison)
 table('edits-179.csv','旧行 列 原符 校符 原段SHA256 校后SHA256',edits)
 print('五章定位和对照、两件正文、两件附录、三处校引',sum(x[5]for x in parts))
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
