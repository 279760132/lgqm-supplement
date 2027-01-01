"""以总目、公开书目和分章目录交叉核对行号。无网络访问。"""
import csv,re,collections,urllib.parse,sys
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
c=Path(__file__).resolve().parent
if len(sys.argv)>1:c=Path(sys.argv[1])
def items(p):
 with (c/p).open(encoding='utf-8-sig')as f:rows=list(csv.DictReader(f))
 d={x['编号']:x for x in rows}
 assert len(d)==len(rows)
 return d
cat=items('ready.csv');idx=items('text/index.csv');assert set(cat)==set(idx)
reg=re.compile(r'(https://github.com/[^)<>\s|]+?)#L(\d+)(?:-L?(\d+))?')
t=collections.Counter();rr=[['编号','作品','主入口','入口起行','入口止行','分件顺序','分件起行','分件止行','分章出处']]
for k,x in idx.items():
 page=(c/'text'/x['目录']).read_text()
 assert x['来源']==cat[k]['来源']and x['选本SHA256']==cat[k]['存本SHA256'],k
 if x['来源'] not in page:
  assert k=='2390'and 'thread-33847-1-1.html'in page and '33847.md#L4-L122'in page
 m=reg.fullmatch(x['来源'])
 if not m or not m[3]:continue
 a,b=map(int,m.groups()[1:]);key=urllib.parse.unquote(m[1])
 vals=[]
 for i,line in enumerate((q for q in page.splitlines()if q.startswith('|') and 'chapters/'in q),1):
  for g in reg.finditer(line):
   if urllib.parse.unquote(g[1])==key:vals.append((i,int(g[2]),int(g[3]or g[2]),g[0]))
 if not vals:continue
 t['可比']+=1
 assert any(s<=b and e>=a for i,s,e,url in vals),k
 if min(z[1]for z in vals)<a or max(z[2]for z in vals)>b:
  t['分列']+=1
  for i,s,e,url in vals:rr.append([k,x['作品'],x['来源'],a,b,i,s,e,url])
if '--export'in sys.argv:
 with (Path(__file__).resolve().parent/'source-spans-266.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rr)
else:
 saved=list(csv.reader((c/'source-spans-266.csv').open(encoding='utf-8-sig')))
 assert saved[0]==rr[0]
 assert [list(map(str,r))for r in rr[1:]if r[0]in {x[0]for x in saved[1:]}]==saved[1:]
print(len(cat),dict(t),len(rr)-1)
