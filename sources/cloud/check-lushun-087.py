"""只读核算2636版本证据。最后两个参数可选，限本地授权存档。"""
import csv,hashlib,re,sys,subprocess
from pathlib import Path
from functools import lru_cache
from urllib.parse import unquote
from difflib import SequenceMatcher
HERE=Path(__file__).resolve().parent
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
pr='472e1ddefdb6ae73159000c8bc04ea54e4af92ca'
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return ''.join(c for c in t if c.isalnum()).casefold()
@lru_cache(None)
def read(repo,rev,name):
 return subprocess.check_output(['git','-C',repo,'show',rev+':'+name]).decode('utf-8-sig').splitlines()
def part(ls,i,j):
 assert 1<=i<=j<=len(ls)
 return '\n'.join(ls[i-1:j])+'\n'
def section(url,repos):
 match=re.fullmatch(r'https://github.com/([^/]+/[^/]+)/blob/([0-9a-f]{40})/([^#]+)#L([0-9]+)-L([0-9]+)',url)
 name,rev,path,i,j=match.groups()
 repo,expected=repos[name]
 assert rev==expected
 return part(read(repo,rev,unquote(path)),int(i),int(j))
def run(book,north,mirror,pub,*optional):
 repos={'lzjluzijie/lgqm':(book,wr),'lzjluzijie/beichao':(north,nr),'lzjluzijie/lgqm-sjk':(mirror,sr),'279760132/lgqm-supplement':(pub,pr)}
 with (HERE/'lushun-087.csv').open(encoding='utf-8-sig')as f:rows=list(csv.DictReader(f))
 for r in rows:
  if r['来源']=='官坛前言':
   if len(optional)<1:continue
   text=part(Path(optional[0]).read_text(encoding='utf-8-sig').splitlines(),*map(int,r['原行'].split('-')))
  else:text=section(r['定位'],repos)
  assert sha(text.encode())==r['行段SHA256'] and sha(norm(text).encode())==r['归一SHA256'] and str(len(norm(text)))==r['归一字数']
  if r['同源备份']:assert norm(text)==norm(section(r['同源备份'],repos))
 def page(title):return read(book,wr,'data/wikitext/'+title+'.txt')
 a,b=page('登陆旅顺'),page('海岸警备队+旅顺攻略')
 t=read(north,nr,'content/beichao/541646.md')
 assert a[35:94]==t[13:72] and a[95:116]==t[87:108] and t[73]==t[109]==a[117]
 old=norm(part(a,36,116))
 def longest(y):return SequenceMatcher(None,old,norm(y),autojunk=False).find_longest_match().size
 assert len(old)==2754 and longest(part(b,395,443))==12
 assert longest(part(b,45,51))==96
 assert [m.size for m in SequenceMatcher(None,norm(part(a,48,52)),norm(part(b,45,51)),autojunk=False).get_matching_blocks() if m.size>=15]==[18,20,23,37,96,25]
 gaps=[r for r in csv.DictReader(read(pub,pr,'sources/cloud/gaps-004.csv')) if r['编号']=='S0063']
 assert [int(r['序号'])for r in gaps if r['进度']=='存本已核']==list(range(1,5))
 assert sorted(int(r['序号'])for r in gaps if r['进度']=='未取')==sorted([72,*range(5,76)])
 assert {r['发文号']for r in gaps if r['序号']=='72'}=={'532649911','532649864'}
 if len(optional)==2:
  data=Path(optional[1]).read_bytes()
  assert sha(data)=='92ae72a2e2ca78353dc5950f3147e95941498e673c2d3b024c02846ba1b76975'
  assert len(norm(data.decode()))==13389 and longest(data.decode())==7
 print('2636两帖对齐，2553两处比对通过，S0063缺71节含第72节双定位。可选项已核',len(optional))
if __name__=='__main__':
 if not __debug__ or len(sys.argv)not in (5,6,7):sys.exit('python3 check-lushun-087.py 原书库 北朝库 同源镜像 补遗库 [S0063前言 [S0063整理正文]]')
 run(*sys.argv[1:])
