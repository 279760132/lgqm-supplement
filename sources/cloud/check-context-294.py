"""python3 check-context-294.py 公库根 私库根 北朝只读仓库 [北朝发文包]"""
from pathlib import Path
import csv,json,re,html,subprocess,sys,gzip,hashlib,unicodedata
def read(p):
 with p.open(encoding='utf-8-sig')as h:return list(csv.DictReader(h))
def sha(x):return hashlib.sha256(x).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def compare(n,threads=None):
 rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
 posts={}
 if threads:
  for line in gzip.open(threads,'rt'):
   t=json.loads(line)
   if t['tid']in [766302,694631]:
    for r in t['posts']:posts[r['pid']]=r
    if 12110608 in posts and 9840397 in posts:break
 result=[]
 for k,tid,pid,uid,by,a,z in [('S0471',694631,9840397,101084,'xiaoxindehua',446,446),('S0506',766302,12110608,113114,'韃官貴人',60,68)]:
  rel=f'content/beichao/{tid}.md'
  raw=subprocess.check_output(['git','-C',str(n),'show',rev+':'+rel]).decode().splitlines()
  assert raw[{446:437,60:57}[a]].startswith(by+' 于 ')
  text='\n'.join(raw[a-1:z])+'\n'
  if threads:
   r=posts[pid];assert r['uid']==uid
   s=html.unescape(re.sub('(?s)<[^>]*>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',r['content'])))
   assert norm(s)==norm(text)
  result.append([k,tid,pid,by,a,z,len(norm(text)),sha(text.encode()),'https://github.com/lzjluzijie/beichao/blob/'+rev+'/'+rel+f'#L{a}-L{z}'])
 return result
def main(p,v,n,t=None):
 c=p/'sources/cloud';d=v/'cloud/294/S0928'
 evidence=compare(n,t)
 with (c/'crosslinks-294.csv').open(encoding='utf-8-sig')as f:assert list(csv.reader(f))[1:]==[list(map(str,row))for row in evidence]
 info={r['编号']:r for r in read(c/'catalog.csv')}
 for k in ['S0471','S0506']:assert info[k]['分类']=='E'and info[k]['云端存档']=='仅线索'
 books={r['文章号']:r for r in read(c/'yang-articles-290.csv')}
 h=(d/'原发.html').read_bytes()
 assert sha(h)==books['49880727']['原文节点SHA256']
 ps=re.findall(r'<p>(.*?)</p>',h.decode(),re.S)
 lines=[html.unescape(re.sub('<[^>]*>','',x)).strip()for x in ps]
 assert len(lines)==44 and 'X'*9 in lines[42]
 assert [i for i,z in enumerate(lines,1) if re.match('第.{2,4}象',z)]==[2,12,23,34]
 b=('\n\n'.join(lines)+'\n').encode()
 assert b==(d/'00 存本.txt').read_bytes()==(d/'02 整理正文.txt').read_bytes()
 assert b==b''.join((d/f'分章/{j:03}.txt').read_bytes()for j in range(1,6))
 assert info['S0928']['分类']=='G' and sha(b)==info['S0928']['存本SHA256']
 print('S0928 五件与专栏原发、两处北朝同题异署回帖通过')
if __name__=='__main__':
 if not __debug__:raise SystemExit('请启用断言')
 main(*map(Path,sys.argv[1:]))
