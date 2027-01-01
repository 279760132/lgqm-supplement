"""核对第197批授权范围、整稿和分件。可选参数为原归档根目录。"""
from pathlib import Path
import csv,hashlib,sys,re
if not __debug__:raise SystemExit('校验须启用断言')
c=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def load(f):
 with (c/f).open(encoding='utf-8-sig')as g:return list(csv.DictReader(g))
def by(f):
 seq=load(f);m={r['编号']:r for r in seq};assert len(m)==len(seq);return m
def check(root=None):
 prior=by('scope-194.csv');release=by('transfer-197.csv');idx=by('text/index.csv')
 assert set(prior)==set(release) and len(prior)==134 and not by('scope-197.csv')
 # 第201批只改三份阅读目录。核新目录后，按原字节逆推第197批清单。
 assert sha((c/'reading-201.csv').read_bytes())=='a50794b1f2f6a41e6355eab4bc12dc7fca51b077df5594bbe941c9dce5dc260e'
 updates=by('reading-201.csv')
 assert set(updates)=={'2053','2278-02','2281'}
 count=chars=0
 for k,x in release.items():
  assert re.fullmatch('[A-Za-z0-9_-]+',k)
  for f in ['作品','署名','选本SHA256','正文分件','非空白字符']:assert prior[k][f]==x[f]==idx[k][f],(k,f)
  assert prior[k]['来源']==x['来源'] and x['书目来源']==idx[k]['来源']
  tag=x['核稿批次'];assert tag==prior[k]['核稿批次']
  folder=c/'text'/k;txt=(folder/'manuscript.txt').read_bytes()
  sums=(folder/'SHA256SUMS').read_bytes()
  if k in updates:
   u=updates[k]
   now=(folder/'README.md').read_bytes()
   assert sha(sums)==u['新清单SHA256'] and sha(now)==u['新目录SHA256']
   prev=now.replace((u['补入说明']+'\n\n').encode(),b'',1)
   if k=='2053':prev=prev.replace(b'#L38-L58',b'#L40-L58',1)
   assert sha(prev)==u['旧目录SHA256']
   sums=sums.replace((sha(now)+'  README.md').encode(),(sha(prev)+'  README.md').encode(),1)
   assert sha(sums)==u['旧清单SHA256']
  assert sha(txt)==x['选本SHA256'] and sha(sums)==x['分章校验清单SHA256']
  assert x['目录']=='text/'+k+'/README.md' and x['依据分类']=='项目负责人确认作者已授权转载'
  assert f'../../ready/{tag}.md#{k.lower()}' in (folder/'README.md').read_text()
  assert all(u in (folder/'README.md').read_text()for u in (x['来源'],x['书目来源']))
  ch=[r for r in load('chapters-'+tag+'.csv')if r['编号']==k]
  assert len(ch)==int(x['正文分件'])
  if root:
   d=root/'cloud'/tag/k
   assert (d/'02 整理正文.txt').read_bytes()==txt
  parts=[]
  for i,r in enumerate(ch,1):
   name=f'{i:03d}.txt';b=(folder/'chapters'/name).read_bytes()
   assert sha(b)==r['SHA256'] and int(r['顺序'])==i
   if root:assert (d/'分章'/name).read_bytes()==b
   parts.append(b)
  assert b''.join(parts)==txt
  count+=len(ch);chars+=len(''.join(txt.decode().split()))
 assert (count,chars)==(337,397610)
 print('转入134项，337件正文，397,610字，全文、分章及来源指纹通过')
if __name__=='__main__':check(Path(sys.argv[1]) if len(sys.argv)>1 else None)
