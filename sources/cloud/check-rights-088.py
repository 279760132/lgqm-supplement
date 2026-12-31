"""核对087批末仅公示书目的16份选本。离线只读。"""
import csv,hashlib,subprocess,sys,unicodedata,re
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
here=Path(__file__).resolve().parent
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
br='be7f250b56fd3bb1cc9ec5c61acedae0faed59e4'
pr='41195c73cf7827709ed158cf068688ea7368b338'
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def cmd(root,*args):return subprocess.check_output(['git','-C',root,*args])
def table(path):return list(csv.DictReader(path.open(encoding='utf-8-sig')))
def baseline(pub):
 index=cmd(pub,'show',pr+':sources/cloud/text/index.csv')
 ref={r['编号']:r for r in csv.DictReader(index.decode('utf-8-sig').splitlines())}
 baseline={r['编号']:r for r in csv.DictReader(cmd(pub,'show',pr+':sources/cloud/ready.csv').decode('utf-8-sig').splitlines())}
 assert len(ref)==760 and all(baseline[k]['存本SHA256']==v['选本SHA256']for k,v in ref.items())
 target={k:v['存本SHA256']for k,v in baseline.items()if k not in ref}
 release={}
 for batch in ['077','078','079','080','081','082','083','085','086','087']:
  for r in csv.DictReader(cmd(pub,'show',pr+f':sources/cloud/release-additions-{batch}.csv').decode('utf-8-sig').splitlines()):
   k=r['编号']
   if k in target:
    assert target[k]==r['选本SHA256'] and r['公开范围']=='仅公开书目'
    release[k]=r
 assert set(target)==set(release) and len(release)==16
 return ref,release
def public_files(pub,ref):
 with subprocess.Popen(['git','-C',pub,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
  for k,r in ref.items():
   p.stdin.write((pr+':sources/cloud/text/'+r['正文']+'\n').encode());p.stdin.flush()
   _,typ,length=p.stdout.readline().split();assert typ==b'blob'
   b=p.stdout.read(int(length));assert p.stdout.read(1)==b'\n' and sha(b)==r['选本SHA256']
   yield k,b
  p.stdin.close()
  assert p.wait()==0
def compare(pub,private=None):
 ref,release=baseline(pub)
 strings={};anchors=defaultdict(list);matches=defaultdict(list)
 for k,r in release.items():
  if private:
   b=(private/'cloud'/r['核稿批次']/k/'02 整理正文.txt').read_bytes()
   assert sha(b)==r['选本SHA256']
   s=norm(b.decode());strings[k]=s
   for i in range(len(s)-14):anchors[s[i:i+15]].append((k,i))
 hashes=set()
 for j,b in public_files(pub,ref):
  hashes.add(sha(b))
  if not private:continue
  t=norm(b.decode())
  for y in range(len(t)-14):
   for k,x in anchors.get(t[y:y+15],()):
    s=strings[k]
    if x and y and s[x-1]==t[y-1]:continue
    size=15
    while x+size<len(s)and y+size<len(t)and s[x+size]==t[y+size]:size+=1
    matches[k].append((j,x+1,y+1,size))
 for k,r in release.items():
  assert r['选本SHA256'] not in hashes
  row=[k,r['作品'],r['署名'],r['选本SHA256']]
  if private:
   row.extend([str(len(strings[k])),sha(strings[k].encode()),'、'.join(sorted(set(j for j,x,y,z in matches[k]))),str(max([z for j,x,y,z in matches[k]]or [0]))])
  yield row,matches[k]
from urllib.parse import unquote
@lru_cache(None)
def lines(repo,rev,p):return cmd(repo,'show',rev+':'+p).decode('utf-8-sig').splitlines()
def segment(url,north,book,mirror):
 repos={'lzjluzijie/beichao':(north,{nr}),'lzjluzijie/lgqm':(book,{br,'a4f7b3385a6ddd115abd1633f8e205a67c60076f'}),'lzjluzijie/lgqm-sjk':(mirror,{sr})}
 a,r,f,i,j=re.fullmatch(r'https://github.com/([^/]+/[^/]+)/blob/([0-9a-f]{40})/([^#]+)#L(\d+)-L(\d+)',url).groups()
 repo,commits=repos[a];assert r in commits
 ls=lines(repo,r,unquote(f));i,j=int(i),int(j);assert 1<=i<=j<=len(ls)
 return '\n'.join(ls[i-1:j])+'\n'
def run(north,book,mirror,pub,private=None):
 rows=table(here/'rights-088.csv')
 for row in rows:
  x=segment(row['固定来源'],north,book,mirror)
  assert sha(x.encode())==row['行段SHA256']
  if row['原库旧档']:
   y=segment(row['原库旧档'],north,book,mirror);z=segment(row['同源镜像'],north,book,mirror)
   assert norm(x)==norm(y)==norm(z) and y==z and sha(y.encode())==row['旧档SHA256']
 actual=[r for r,_ in compare(pub,private)]
 expected=list(csv.reader((here/'aliases-088.csv').open(encoding='utf-8-sig')))[1:]
 assert actual==[r if private else r[:4] for r in expected]
 print(f'来源{len(rows)}段、16份选本书目及760份既有全文指纹通过。'+('含归一同文复算。'if private else'未提供授权存本，跳过私稿同文复算。'))
if __name__=='__main__':
 if not __debug__ or len(sys.argv)not in (5,6):sys.exit('python3 check-rights-088.py 北朝 原书库 同源镜像 补遗库 [许可存档目录]')
 run(*map(Path,sys.argv[1:]))
