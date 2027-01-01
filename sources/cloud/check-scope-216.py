"""核验相近题名和同署名原稿的最长连续同文。参数依次为补遗库、私库、待验批目录。"""
import csv,io,re,sys,hashlib,unicodedata
from difflib import SequenceMatcher
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
P,V,D=map(Path,sys.argv[1:4]);C=P/'sources/cloud'
def sha(v):return hashlib.sha256(v).hexdigest()
def norm(v):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',v.decode('utf-8-sig')).casefold())
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def idx(f):return {r['编号']:r for r in rows(f)}
cat=idx(C/'catalog.csv');jobs=idx(P/'production/list.csv')
T=C/'text';lib=V/'library/临高启明同人底稿总集'
b=(D/'S0157/02 整理正文.txt').read_bytes()
x=(T/'2803-02/manuscript.txt').read_bytes()
assert sha(x)==cat['2803-02']['存本SHA256']
t=io.StringIO();w=csv.writer(t,lineterminator='\n');w.writerow('编号 选本SHA256 对照编号 对照范围 对照SHA256 对照归一长度 本篇起位 对照起位 最长归一同文 项目音频'.split())
def add(k,v,i,a,u):
 l,r=norm(v),norm(u)
 m=SequenceMatcher(None,l,r,autojunk=False).find_longest_match()
 assert 0<m.size<15,(i,m.size)
 w.writerow([k,sha(v),i,a,sha(u),len(r),m.a+1,m.b+1,m.size,jobs[i]['已生成音频']])
 print(k,i,a,m.size)
for key in ['N0050','S0198','S0178','S0269','2311']:
 u=(T/key/'manuscript.txt').read_bytes()
 assert sha(u)==cat[key]['存本SHA256']
 if key=='N0050':assert idx(C/'ledger-119.csv')[key]['选本SHA256']==sha(u)and jobs[key]['已生成音频']=='是'
 add('S0157',b,key,'团圆篇' if key=='N0050' else '现行选本',u)
y=(V/'cloud/024/N0050/附录/001.txt').read_bytes()
assert sha(y)==idx(C/'annex-024.csv')['N0050']['SHA256']
add('S0157',b,'N0050','另存悲剧篇，未推定已制',y)
for key in ['2515','2507','2530']:
 r,=[r for r in rows(lib/'底稿索引.csv')if r['卷号']==key]
 u=(lib/r['文件']).read_bytes();assert sha(u)==r['SHA256']
 if key=='2515':
  assert jobs[key]['已生成音频']=='是' and '28P'in jobs[key]['制作范围']
  add('2803-02',x,key,'总集原稿',u)
 else:add('S0157',b,key,'总集原稿',u)
p=D/'scope-check-216.csv'
if __name__=='__assemble__':p.write_bytes(t.getvalue().encode('utf-8-sig'))
assert p.read_bytes()==t.getvalue().encode('utf-8-sig')
