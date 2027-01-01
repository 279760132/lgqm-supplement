"""核实早期修订、章节对应和查档结果。参数为私存根目录、原书库根目录。"""
from pathlib import Path
import csv,sys,subprocess,re,html,hashlib,urllib.parse,json
O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(b):return hashlib.sha256(b).hexdigest()
def plain(s):return ''.join(html.unescape(re.sub('<[^>]*>','',s)).split())
def norm(s):return ''.join(x for x in plain(s) if x.isalnum())
def read(f):return list(csv.reader(f.open(encoding='utf-8-sig')))
def details(v,o,root):
 h=[['编号','原章节','原页起行','原页止行','快照起行','快照止行','归一段数','归一字符','逐段归一SHA256','结论']]
 def chapter(k,n,l,u,a,z,s):
  h.append([k,n,l,u,a,z,len(s),sum(map(len,s)),sha('\n'.join(s).encode()),'按序一致'])
 def oldpage(name):
  return subprocess.check_output(['git','-C',o,'show',O+':data/wikitext/'+name+'.txt']).decode().splitlines()
 old=oldpage('玻璃剑')
 doc=(root/'2619.html').read_text()
 assert 'oldid=9852'in doc
 assert sha(doc.encode())=='bbe93e1f2a1660a41aaf2aaf180ef473ad6281c13e2f2795339524fb6d4dd216'
 src=doc.splitlines()
 ho=[i for i,x in enumerate(old,1)if x.startswith('==')]
 hp=[i for i,x in enumerate(src,1)if x.startswith('<h3>')]
 assert len(hp)==len(ho)==19
 assert all(plain(old[j-1])==plain(src[n-1])for j,n in [(762,919),(1272,1195),(1276,1200),(1288,1206),(1290,1207)])
 assert plain(src[794]) in old[533]and 'Image:' in old[1291]
 for i in range(18):
  a=[norm(old[j-1])for j in range(ho[i]+1,ho[i+1])if norm(old[j-1]) and j not in (534,1292)]
  b=[norm(src[j-1])for j in range(hp[i]+1,hp[i+1])if norm(src[j-1]) and j!=795]
  assert a==b and plain(src[hp[i]-1])==old[ho[i]-1].strip('=').strip()
  chapter('2619',i+1,ho[i],ho[i+1]-1,hp[i],hp[i+1]-1,a)
 doc=(root/'2669.html').read_text();assert 'oldid=8217'in doc
 assert sha(doc.encode())=='56e26592b1777a77d8a3e6c40a0bb3496017dbe58dc1125d42a3435a1ee7b9e5'
 src=doc.splitlines()
 assert '4108975072'in src[451]and '第四百八十节'in src[451]and '4105734368'not in doc
 old=oldpage('破城捉“贼”')
 a=[norm(s)for s in src[461:476]if norm(s)]
 assert ''.join(a)==norm((v/'cloud/097/2669/02 整理正文.txt').read_text())
 first=next(j for j,t in enumerate(old,1)if norm(t)==a[0])
 last=next(j for j,t in enumerate(old,1)if norm(t)==a[-1])
 assert a==[norm(t)for t in old[first-1:last]if norm(t)]
 chapter('2669',480,first,last,462,476,a)
 return [list(map(str,x)) for x in h]
def verify(v,o):
 c=Path(__file__).resolve().parent
 root=v/'cloud/305/回执'
 r=read(c/'earlier-access-305.csv')[1:]
 assert len(r)==len({x[0]for x in r})==12
 for k,title,u,h,at,page,ver,fp,res,part in r:
  b=(root/(k+'.json')).read_bytes();d=json.loads(b);assert sha(b)==h
  assert urllib.parse.unquote(u)=='https://lgqm.huiji.wiki/wiki/'+title and u==d['url']
  z=d['archived_snapshots'].get('closest')
  if k in ('2619','2669'):
   assert z['available'] and z['status']=='200'and at==z['url']
   assert sha((root/(k+'.html')).read_bytes())==part and len(fp)==64
   assert page.startswith('https://web.archive.org/web/')and page.endswith(u.split('/wiki/')[1])
  else:assert not z and not any([at,page,ver,fp])
 assert details(v,o,root)==read(c/'earlier-parts-305.csv')
 print('查档12处，玻璃剑18节和破城捉贼第480节核合')
if __name__=='__main__':
 if not __debug__:raise RuntimeError('需启用断言')
 verify(*map(Path,sys.argv[1:]))
