"""参数为补遗、私档、只读原库、北朝仓库路径。"""
from pathlib import Path
import subprocess,sys,hashlib,csv,json
if not __debug__:raise SystemExit('需要启用断言')
p,v,o,n=map(Path,sys.argv[1:]);c=p/'sources/cloud';k='2434-06';d=v/'cloud/438'/k
def git(d,s):return subprocess.check_output(['git','-C',d,'show',s]).decode().splitlines(True)
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
l=git(n,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa:content/beichao/16956.md')
w=git(o,'a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/抗髡义士传.txt')
assert ''.join(l[665:680])==(d/'03 原帖.md').read_text()
assert ''.join(w[177:197])==(d/'04 集本.txt').read_text()
assert [x for x in w if x.startswith('==') and not x.startswith('===')][5].strip('=\n')==l[667].strip()
assert all('一代电神杨永信'in x for x in [l[329],l[665],w[180]])
assert '崇祯XX年'in l[339]
a=[l[i].strip().replace('\\*','*')for i in range(669,680,2)]
assert a==[w[i].strip()for i in [184,186,188,190,192,196]]
s='\n\n'.join(a)+'\n'
x=json.loads((d/'发文.json').read_bytes())
import html,re
assert (x['pid'],x['uid'])==(311165,11501)and [t.strip()for t in html.unescape(re.sub('<br ?/?>','\n',x['content'])).splitlines()if t.strip()]==[l[667].strip()]+a
assert s.encode()==(d/'00 存本.txt').read_bytes()
assert sha(s.encode())==rows(c/'witnesses-438.csv')[0]['SHA256']
b=s
for e in rows(c/'feng-edits-438.csv'):
 i,j=int(e['北朝行']),int(e['集本行']);u,y=e['原字'],e['读本']
 assert u in l[i-1].replace('\\','') and u in w[j-1] and b.count(u)==1
 b=b.replace(u,y)
for e in rows(c/'feng-edits-438.csv')[::-1]:
 assert b.count(e['读本'])==1
 b=b.replace(e['读本'],e['原字'])
assert b==s
t=(c/'text'/k/'manuscript.txt').read_bytes()
for e in rows(c/'feng-edits-438.csv'):s=s.replace(e['原字'],e['读本'])
assert t==s.encode()==(c/'text'/k/'chapters/001.txt').read_bytes()
assert sha(t)==rows(c/'editions-438.csv')[0]['整理SHA256']==rows(c/'chapters-438.csv')[0]['SHA256']
assert sha((c/'text/2434/manuscript.txt').read_bytes())=='e471935d2efb24296e540ed6464faed3c1a35944a6a7a13c6ec64debeda06ef1'
print('438 北朝发文、集本、六段逐字、编辑校记双向及母子选本核合')
