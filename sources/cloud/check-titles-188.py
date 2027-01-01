"""按本批分件与公开选本检验两对近题。位置从零起算。"""
from pathlib import Path
from difflib import SequenceMatcher
import csv,sys,re,unicodedata,hashlib
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(b):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',b.decode('utf-8-sig')).casefold())
def check(batch,c,save=False):
 rows=[['编号','参照编号','选本SHA256','参照SHA256','选本起点','参照起点','最长连续归一字数','依据']]
 for k,j,why in [('2486','2323','与宅党在行动前四段同题，署名不同'),('2536','2836','同署狂热祭司，副题含铜人阵')]:
  a=(batch/k/'02 整理正文.txt').read_bytes();b=(c/'text'/j/'manuscript.txt').read_bytes()
  x,y=norm(a),norm(b)
  r=SequenceMatcher(None,x,y,autojunk=False).find_longest_match()
  assert r.size<15 and not any(x[i:i+r.size+1]in y for i in range(len(x)-r.size))
  rows.append([k,j,sha(a),sha(b),str(r.a),str(r.b),str(r.size),why])
 path=batch/'titles-188.csv'
 if save:
  with path.open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
 with path.open(encoding='utf-8-sig')as f:assert list(csv.reader(f))==rows
 print('两对近题最长同文',rows[1][-2],rows[2][-2])
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
