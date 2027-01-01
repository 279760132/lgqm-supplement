"""python3 check-yang-books-291.py 公库根 [私库根]"""
from pathlib import Path
import csv, hashlib, html, re, sys, unicodedata
def sha(b):return hashlib.sha256(b).hexdigest()
def read(f):
 with f.open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def check(p,v=None):
 c=p/'sources/cloud'
 rr={r['文章号']:r for r in read(c/'yang-articles-290.csv')}
 table=read(c/'yang-books-291.csv')
 assert [(x['编号'],x['文章号'])for x in table]==[('S0926','146763384'),('S0927','88363102')]
 for row in table:
  k=row['编号'];x=rr[row['文章号']];first=k=='S0926'
  assert row['原发HTML指纹']==x['原文节点SHA256'] and row['作品']==x['题名']
  assert row['署名']==x['存页署名']=='潘建龙' and row['原转载字段']==x['站内转载字段']=='need_review'
  f=c/'text'/k
  b=(f/'manuscript.txt').read_bytes()
  assert b==(f/'chapters/001.txt').read_bytes()
  s=b.decode();ls=s.splitlines()
  assert len(''.join(s.split()))==int(row['非空白字符'])==(4376 if first else 5890)
  assert len(ls)==(167 if first else 287) and ls[-1]=='（完）' and s.endswith('\n')
  for y in ls:assert ''.join(re.findall('[“”]',y))=='“”'*y.count('“')
  assert len({norm(y)for y in ls if len(norm(y))>=19})==sum(len(norm(y))>=19 for y in ls)
  assert not re.search('[□■�＊*]',s)
  h=sha(b);assert row['选本SHA256']==h
  for fn,field in [('catalog','存本SHA256'),('ready','存本SHA256'),('text/index','选本SHA256'),('chapters-291','SHA256'),('editions-291','整理SHA256')]:
   r,=[z for z in read(c/(fn+'.csv'))if z['编号']==k];assert r[field]==h
  r,=[z for z in read(p/'production/list.csv')if z['编号']==k]
  assert r['版本指纹']==h[:12] and r['可开始制作']=='是'
  old=ls[:]
  if first:
   assert '点点头，“' in old[102]
   old[102]=old[102].replace('点点头，“','点点头，”',1)
  base=('\n'.join(old)+'\n').encode()
  assert sha(base)==row['基线SHA256'] and norm(base.decode())==norm(s)
  nodes=[z for z in read(c/'yang-nodes-291.csv')if z['编号']==k]
  assert len(nodes)==(85 if first else 147)
  assert [int(z['选本行'])for z in nodes if z['选本行']]==list(range(1,len(ls)+1,2))
  for j,z in enumerate(nodes,1):
   assert int(z['节点'])==j
   if z['选本行']:
    i=int(z['选本行'])-1
    assert sha(old[i].encode())==z['原段SHA256'] and sha(ls[i].encode())==z['校后段SHA256']
  if v:
   d=v/'cloud/291'/k
   source=(d/'原发.html').read_bytes()
   assert sha(source)==row['原发HTML指纹'] and (d/'00 存本.txt').read_bytes()==base
   parts=re.findall(r'(<p(?: [^>]*)?>.*?</p>|<figure.*?</figure>)',source.decode(),re.S)
   assert ''.join(parts).encode()==source
   for z,t in zip(nodes,parts,strict=True):
    assert sha(t.encode())==z['节点SHA256']
    assert sha(html.unescape(re.sub('<[^>]*>','',t)).strip().encode())==z['原段SHA256']
   if not first:
    figs=read(c/'yang-images-291.csv')
    assert [r['节点']for r in figs]==['43','80']
    for r in figs:
     t=parts[int(r['节点'])-1]
     assert r['原图地址'] in t and sha(t.encode())==r['节点SHA256']
     assert sha((d/('image'+r['图序']+'.jpg')).read_bytes())==r['图像SHA256']
  print(k,row['作品'],row['非空白字符'],len(nodes),'通过')
if __name__=='__main__':
 if not __debug__:raise SystemExit('请启用断言')
 check(*map(Path,sys.argv[1:]))
