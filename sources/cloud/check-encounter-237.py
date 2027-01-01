"""核查原件、项目同题及逐行读法。补遗根目录为必传参数，原书库和原件目录可选。"""
from pathlib import Path
import argparse,csv,hashlib,subprocess
from difflib import SequenceMatcher
import re,unicodedata
if not __debug__:raise SystemExit('请启用断言')
ap=argparse.ArgumentParser()
ap.add_argument('public',type=Path)
for k in ['original','private','north','before']:ap.add_argument('--'+k,type=Path)
q=ap.parse_args()
C=q.public/'sources/cloud';D=Path(__file__).resolve().parent
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
body=(q.before if q.before else C/'text/2160-02/manuscript.txt').read_bytes()
assert sha(body)=='8ac9984dc66d44c6df9346b5df3518ea1b6f7f78b761853225044e23627dc04b'
s=body.decode();lines=['']+s.splitlines()
assert len(lines)==14 and len(''.join(s.split()))==3986 and len(norm(s))==3553
assert s.count('“')==s.count('”')==28 and not any(c in s for c in '*＊□�')
for j,x in enumerate(rows(C/'patrol-234.csv')):
 assert int(x['选本行'])==285+j*2 and x['发文号']=='12568461'and x['选本行SHA256']==sha(lines[1+2*j].encode())
for x in rows(D/'readings-237.csv'):
 i=int(x['行']);j=int(x['字位'])-1
 assert lines[i][j:j+len(x['原字'])]==x['原字'] and sha(lines[i].encode())==x['原行SHA256']
def src(p,rev,path):return subprocess.check_output(['git','-C',p,'show',rev+':'+path]).decode().splitlines()
if q.original:
 w=src(q.original,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/众侠闹临高续.txt')
 assert all(norm(lines[i])==norm(w[432+i]) for i in range(1,14,2))
if q.north:
 t=src(q.north,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/743952.md')
 assert all(''.join(lines[i].split())==''.join(t[354+i].split())for i in range(1,14,2))
if q.private:
 m=(q.private/'cloud/090/2160-01/02 整理正文.txt').read_bytes()
 assert sha(m)=='598c533053f3f93813557b8022d238c4f67d0aa6a2df439ec6f16065b427d8a7'==next(x['存本SHA256']for x in rows(C/'catalog.csv')if x['编号']=='2160-01')
 assert body==b''.join(m.splitlines(keepends=True)[284:297])
 hist=next((q.private/'library').glob('*总集'));scores=[]
 for x in rows(hist/'底稿索引.csv'):
  if x['卷号']!='2015' or not x['文件']:continue
  b=(hist/x['文件']).read_bytes();assert sha(b)==x['SHA256']
  scores.append(SequenceMatcher(None,norm(s),norm(b.decode('utf-8-sig')),autojunk=False).find_longest_match().size)
 assert len(scores)==24 and max(scores)==9
for x in rows(D/'encounter-237.csv'):
 b=(C/'text'/x['对照号']/'manuscript.txt').read_bytes()
 assert sha(b)==x['选本SHA256'] and SequenceMatcher(None,norm(s),norm(b.decode()),autojunk=False).find_longest_match().size==int(x['最长归一同文'])
if not q.before:
 assert (C/'text/2160-02/chapters/001.txt').read_bytes()==body
 for fn in ('catalog','ready','text/index'):
  z,=[x for x in rows(C/(fn+'.csv')) if x['编号']=='2160-02']
  assert z.get('存本SHA256',z.get('选本SHA256'))==sha(body)
print('巡逻段七段核合，读法逐字定位，正文3986字')
