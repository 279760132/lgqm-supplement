"""离线核对整理本、原页位置与题名。参数为私存164目录及可选的存页目录。"""
import sys,csv,json,hashlib,unicodedata,re
from pathlib import Path
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
root=Path(sys.argv[1])
def digest(b):return hashlib.sha256(b).hexdigest()
def norm(z):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',z).casefold())
def load(n):
 with (root/(n+'-164.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def emit(z):return ''.join(x+'\n'for x in z).encode()
for r in load('queries'):
 data=(root/'回执'/('idx'+r['目录序号']+'.json')).read_bytes()
 assert digest(data)==r['回执SHA256'] and json.loads(data)['url']==r['入口']
for r in load('witness'):
 k=r['编号'];d=root/k
 if len(sys.argv)>2:
  page=(Path(sys.argv[2])/('idx'+r['目录序号']+'.tmp')).read_bytes()
  assert digest(page)==r['响应SHA256'] and ('"wgRevisionId":'+r['修订']) in page.decode()
  p=html.fromstring(page.decode()).get_element_by_id('mw-content-text')
  lines=[x for x in p.xpath('.//p|.//h2') if x.text_content().strip()and (485<=x.sourceline<=606 if k=='S0911'else 437<=x.sourceline<=487)]
  assert [[x.sourceline,html.tostring(x,encoding='unicode',with_tail=False)]for x in lines]==json.loads((d/'原页分段.json').read_text())
 nodes=json.loads((d/'原页分段.json').read_text())
 a={i:html.fromstring(s).text_content().strip()for i,s in nodes}
 assert len(a)==int(r['节点数']) and emit(a.values())==(d/'00 存本.txt').read_bytes() and digest(emit(a.values()))==r['存本SHA256']
 if k=='S0911':
  for row in load('marks'):
   i=int(row['原页行']);j=int(row['首位'])-1
   assert a[i][j:].startswith(row['原符'])and digest(a[i].encode())==row['段落SHA256']
  for i,(lo,hi) in enumerate([(485,507),(507,542),(542,601)],1):
   assert emit(z for j,z in a.items()if lo<=j<hi)==(d/f'分章/{i:03}.txt').read_bytes()
  assert emit(z for j,z in a.items()if j>=601)==(d/'附录/001.txt').read_bytes()
 else:
  for row in load('stone'):assert digest(a[int(row['原行'])].encode())==row['原段SHA256']
  assert a[468]=="'" and a[474]=='！'and all(a[i][0]=='“'for i in range(469,474))
  s=a[467]+''.join(a[j][1:]for j in range(469,474))+a[474]+a[475]
  b=emit([*[a[i]for i in range(437,467)],s,*[a[i]for i in range(476,487)]])
  assert b==(d/'分章/001.txt').read_bytes() and norm(b.decode())==norm(''.join(a[i]for i in range(437,487)))
  assert emit([a[487]])==(d/'附录/001.txt').read_bytes()
 if len(sys.argv)>2 and k=='S0912':
  assert [x.sourceline for x in lines if x.xpath('./b')]==[467,469,470,471,472,473,474,475,484]
 print(k,len(a),'处原页节点和全部分件核合')
