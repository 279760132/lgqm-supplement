"""核验原库历史中的连续同文和疑字原位。默认只读公开目录。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from functools import lru_cache
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).resolve().parent
PUB='172493292f3a2f8f129f8553d0e0ab1833282ead'
TIPS=['8f230206025d0cdf9686bd2cbf62e90e3984727a','d0792c9149e555cbb346868e5d5db5d8b63b2bad','e1c698515d85259019437e62687fedeed8b3358e']
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p,*cmd):return subprocess.check_output(['git','-C',p,*cmd])
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def sheet(name,h):
 b=(ROOT/(name+'-168.csv')).read_bytes()
 assert sha(b)==h,name
 return rows(b)
@lru_cache(maxsize=8)
def page(original,c,p,h,d):
 b=git(original,'show',c+':'+p)
 assert sha(b)==d and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h
 z=html.unescape(re.sub('<[^>\n]{1,800}>','',b.decode()))
 s=norm(z)
 idx=[i for i,ch in enumerate(z)for _ in norm(ch)]
 assert len(idx)==len(s)
 return z,s,idx
def check(pub,private=None,original=None,census=False):
 def load(path):return {r['编号']:r for r in rows(git(pub,'show',PUB+':'+path))}
 def old(name):return load('sources/cloud/'+name+'.csv')
 books=old('scope-164');ready=old('ready');queue=old('queue-165');titles=old('catalog')
 li={k for k,r in load('production/list.csv').items()if r['可开始制作']=='是'}
 assert li==ready.keys()and li-old('text/index').keys()==books.keys()
 assert len(books)==123
 same=sheet('counterpart','d928d5d26137e81c854273003df153d80768ec09d1d330942e17cced6154697f')
 gaps=sheet('variants','0d6fa7abcde966e3b1064ef68acf7e9455ea5cfc393915eb0eb974c831bd7be3')
 assert len(same)==58 and len({r['编号']for r in same})==28
 assert len({Path(r["文件路径"]).stem for r in same})==27
 assert len(gaps)==70 and len({r['编号']for r in gaps})==8
 assert len({(r['编号'],r['疑点行'],r['疑点列'])for r in gaps})==34
 if census:
  assert original,'请指定 --original'
  assert int(git(original,'rev-list','--count',*TIPS))==232
  paths=git(original,'-c','core.quotePath=false','rev-list','--objects',*TIPS).decode().splitlines()
  assert len(paths)==46454
  assert sum(Path(line[41:]).suffix in {'.txt','.md','.html'}for line in paths)==43818
 if private:
  files={v[1]:private/'library'/nm for nm,v in json.loads((private/'inventory/library.json').read_text()).items()if nm.endswith('.txt')and v[2]=='plain'}
 @lru_cache(maxsize=None)
 def manuscript(k):
  h=titles[k]['存本SHA256']
  if k in books:
   f=private/'cloud'/books[k]['核稿批次']/k/'02 整理正文.txt'
  else:
   f=files.get(h)
   if not f:f=next(path for path in (private/'cloud').glob('*/'+k+'/*.txt')if sha(path.read_bytes())==h)
  b=f.read_bytes();assert sha(b)==h,k
  return b.decode('utf-8-sig')
 for k,q in books.items():
  assert q['公开范围']=='仅公开书目'and q['选本SHA256']==ready[k]['存本SHA256']==titles[k]['存本SHA256']
  if private:manuscript(k)
 for r in same+gaps:
  k=r['编号'];complete='归一全长'in r
  if complete:
   assert all(books[k][f]==r[f]for f in ('作品','署名','选本SHA256'))
   x,y=int(r['归一起点']),int(r['零基尾后'])
   assert y-x==int(r['归一全长'])
   if private:
    body=norm(manuscript(k))
    assert len(body)==y-x and sha(body.encode())==r['归一SHA256']
  else:
   assert queue[k]['作品']==r['作品']and titles[k]['存本SHA256']==r['存本SHA256']
   x,y=int(r['归一左界']),int(r['归一右界后'])
   u,v=int(r['左侧字数']),int(r['右侧字数']);marker=r['原标记']
   assert y-x==u+v+len(norm(marker))
   if private:
    lines=manuscript(k).splitlines();n=int(r['疑点行'])-1;j=int(r['疑点列'])-1
    assert lines[n][j:j+len(marker)]==marker
    left=norm(''.join(lines[max(0,n-4):n])+lines[n][:j])[-u:]
    right=norm(lines[n][j+len(marker):]+''.join(lines[n+1:n+4]))[:v]
  if not original:continue
  z,s,idx=page(original,r['原库提交'],r['文件路径'],r['Git对象'],r['原页SHA256'])
  for pos,col in ((x,'原页起行'),(y-1,'原页末行')):
   assert z.count('\n',0,idx[pos])+1==int(r[col]),(k,r[col])
  if complete:
   assert sha(s[x:y].encode())==r['归一SHA256']
  else:
   gap=z[idx[x+u-1]+1:idx[y-v]].replace('\\','')
   assert marker in gap and norm(gap)==norm(marker)
   if private:assert s[x:y]==left+norm(marker)+right
 print('第168批核合123项仅公开书目。28项58处归一连续同文，8项34个标记70处对照。',*[k for k,f in [('pub',pub),('private',private),('original',original),('census',census)]if f])
if __name__=='__main__':
 a=argparse.ArgumentParser()
 for f in ('pub','--private','--original'):a.add_argument(f,type=Path)
 a.add_argument('--census',action='store_true')
 check(**vars(a.parse_args()))
