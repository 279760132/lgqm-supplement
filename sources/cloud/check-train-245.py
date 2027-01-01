"""以北朝公开原发、两份导出和分件校核铁路短篇。"""
import csv,json,html,hashlib,sys,re,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
P,V,B,S=map(Path,sys.argv[1:5]);C=P/'sources/cloud';k='S0923'
def h(b):return hashlib.sha256(b.encode()if isinstance(b,str)else b).hexdigest()
def git(p,rev,name):return ['']+subprocess.check_output(['git','-C',p,'show',rev+':'+name]).decode().splitlines()
def compact(s):return ''.join(s.split())
def table(n,fields,rs):
 if '--export'in sys.argv:
  with open(n+'-245.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows([fields.split()]+rs)
 else:
  with (C/(n+'-245.csv')).open(encoding='utf-8-sig')as f:assert list(csv.reader(f))==[fields.split()]+[[str(x)for x in r]for r in rs]
a=git(B,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/75252.md')
b=git(S,'d739be8b7104ac65f39880cc9f0e01a2737dcb7a','content/9025/075252.md')
d=V/k
p=json.loads((d/'原发.json').read_text())
assert p['pid']==1660024 and p['uid']==11100 and p['post_time']=='2012-10-18 15:23:57'
assert a[62]==b[60]=='不食美麦闻一多 于 '+p['post_time']+' 发表了：'
assert a[64].strip()==b[62].strip() and '16:18 编辑'in a[64]
assert a[84]=='---------' and a[60]=='---------'
s=(d/'00 存本.txt').read_text()
assert s=='\n'.join(a[66:83])+'\n' and compact(s)==compact(''.join(b[64:81]))
assert compact(html.unescape(re.sub('<[^>]+>','',p['content'].split('</i>')[1])))==compact(s)
assert s.count('匴')==4 and s.count('’')==1 and '地震灾害'in a[80]
ed=[];mapping=[];frags=[]
for i in range(66,83,2):
 r=a[i];assert compact(r)==compact(b[i-2])
 u=''
 for j,ch in enumerate(r):
  note=''
  if ch in (' ','\xa0'):note='段首或段内排版空白'
  elif ch=='’':
   assert r[j-1:j+2]=='铁’路';note='同段武广铁路和郑西铁路，成灌铁路中无开引配对'
  elif ch=='匴':
   triplet=r[j-1:j+2]
   if triplet=='地匴震':note='原80行已有地震灾害，82行三处同型间字'
   else:
    assert triplet=='九匴江';note='同段三处同型间字，长江沿岸地名九江。编辑判断'
  if note:
   ed.append([k,i,j+1,'U+%04X'%ord(ch),r[max(0,j-1):j+2]if not ch.isspace()else'空白','去除此位',note,h(r)])
  else:u+=ch
 frags.append(u)
 mapping.append([k,1660024,i,i-2,i-65,len(u),h(r),h(b[i-2]),h(u)])
t='\n\n'.join(frags)+'\n'
if '--export'in sys.argv:assert t==(d/'02 整理正文.txt').read_text()==(d/'分章/001.txt').read_text()
assert len(compact(t))==1570 and len(compact(s))==1575 and h(t)=='afd2b8cf65853150ee7c3a065c3b3b42cc69f0ccee5b6d6fdf9febd73593a8c7'
assert len(set(frags))==len(frags)==9 and t.count('“')==t.count('”')==5
assert all(not re.search('[*＊�□]',l)for l in frags)
table('train','编号 发文号 北朝行 资料库行 选本行 非空白字符 北朝行SHA256 资料库行SHA256 选本行SHA256',mapping)
table('edits','编号 北朝行 列 原字符编码 原位 处理 依据 改前行SHA256',ed)
if '--export'not in sys.argv:
 for x in ('manuscript','chapters/001'):assert (C/'text'/k/(x+'.txt')).read_bytes()==t.encode()
print(len(ed),'项含空白，实质性标记5处。9段、2份导出及原发、分章核合')
from difflib import SequenceMatcher
from unicodedata import normalize
def norm(text):return re.sub(r'[\W_]+','',normalize('NFKC',text).casefold())
ref=[('2361',V.parent/'094/2361/02 整理正文.txt'),('N0097',C/'text/N0097/manuscript.txt'),('S0812',C/'text/S0812/manuscript.txt')]
if '--export'in sys.argv:ref[0]=('2361',Path(sys.argv[6])/'cloud/094/2361/02 整理正文.txt')
records=[]
for id_,q in ref:
 y=q.read_text()
 m=SequenceMatcher(None,norm(t),norm(y),autojunk=False).find_longest_match()
 records.append([k,id_,len(norm(y)),m.a+1,m.b+1,m.size,h(y)])
assert [x[5]for x in records]==[4,3,4]
table('train-project','编号 对照号 对照归一字符 本篇起位 对照起位 最长连续同文 对照SHA256',records)
