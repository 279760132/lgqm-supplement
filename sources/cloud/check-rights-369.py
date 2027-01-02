"""在第369批公库检验正文、分章及本次更正。第二个参数可指定含第368批的本地仓库查验旧值。"""
from pathlib import Path
import hashlib,csv,io,sys,subprocess
if not __debug__:raise SystemExit('请启用断言')
p=Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).resolve().parents[2]
c=p/'sources/cloud'
base='3821bf6e3400c0cc8dd95b5a5cf91ccf4b6b1766'
def read(f,old=False):
 data=subprocess.check_output(['git','-C',sys.argv[2],'show',base+':'+str(f.relative_to(p))]) if old else f.read_bytes()
 rows=list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
 d={r['编号']:r for r in rows}
 assert len(rows)==len(d)
 return d
def sha(b):return hashlib.sha256(b).hexdigest()
rr=read(c/'release-status-369.csv')
q=read(p/'production/list.csv')
a=read(c/'ready.csv')
idx=read(c/'text/index.csv')
assert len(rr)==30 and not set(rr)&set(read(c/'transfer-197.csv'))
if len(sys.argv)>2:
 oq=read(p/'production/list.csv',True)
 oa=read(c/'ready.csv',True)
 for t,old,fields in [(q,oq,{'底稿依据','底稿核查日'}),(a,oa,{'复核说明'})]:
  assert list(t)==list(old) and {k for k in t if t[k]!=old[k]}==set(rr)
  assert all(t[k][f]==old[k][f] for k in rr for f in t[k]if f not in fields)
 for k,x in rr.items():
  assert sha(oq[k]['底稿依据'].encode())==x['旧依据SHA256'] and sha(oa[k]['复核说明'].encode())==x['旧说明SHA256']
for k,x in rr.items():
 d=c/'text'/k
 text=(d/'manuscript.txt').read_bytes()
 assert sha(text)==x['选本SHA256']==idx[k]['选本SHA256']==a[k]['存本SHA256']
 assert q[k]['版本指纹']==sha(text)[:12] and q[k]['可开始制作']=='是'
 assert x['本次范围']==a[k]['选用范围']==q[k]['底稿范围']
 assert x['非空白字符']==str(len(''.join(text.decode().split())))==a[k]['非空白字符']
 assert x['来源']==idx[k]['来源']==a[k]['来源']
 assert x['本批结论'] in q[k]['底稿依据'] and x['本批结论'] in a[k]['复核说明']
 seg=sorted((d/'chapters').glob('*.txt'))
 assert str(len(seg))==idx[k]['正文分件']==x['正文分件']
 assert b''.join(f.read_bytes() for f in seg)==text
 assert sha((d/'SHA256SUMS').read_bytes())==x['文件清单SHA256']
 for row in (d/'SHA256SUMS').read_text().splitlines():
  h,f=row.split('  ',1)
  assert sha((d/f).read_bytes())==h
assert sum(int(x['正文分件'])for x in rr.values())==105
assert sum(int(x['非空白字符'])for x in rr.values())==184936
print('30项选本，105件，184,936字，整稿及分章一致')
