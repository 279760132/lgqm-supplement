"""复核704846第二页及2334四图。私存根目录、补遗根目录、原书库根目录。"""
import csv,re,json,hashlib,sys,html,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
V,P,O=map(Path,sys.argv[1:4]);root=Path(__file__).resolve().parent;build='--build'in sys.argv
def h(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def file(f,b):
 if build:f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 else:assert f.read_bytes()==b
def table(f,rs):
 if build:
  with f.open('w',encoding='utf-8-sig',newline='')as g:csv.writer(g,lineterminator='\n').writerows(rs)
 else:assert list(csv.reader(f.open(encoding='utf-8-sig')))==[list(map(str,r))for r in rs]
base=root/'archive'if build else V/'cloud/279/回执'
def receipt(name):
 f=base/name
 if build:file(f,Path('leads273',name).read_bytes())
 return json.loads(f.read_text()),h(f.read_bytes())
meta,msha=receipt('2527-recheck.json')
snap=meta['archived_snapshots']['closest']
assert snap['status']=='200' and snap['timestamp']=='20170816235141'
url=snap['url'].replace('http://web.archive.org/','https://web.archive.org/')
ls=(V/'cloud/270/2527/02 整理正文.txt').read_text().splitlines()
rr=[['编号','发文号','旧楼','原件起','止','段数','非空白字符','回执SHA256','网页SHA256','发文块SHA256','出处']]
page=Path('leads273/2527-recheck.tmp')if build else Path(sys.argv[4])if len(sys.argv)>4 else None
for pid,n,i,j in [('10159249',32,99,141),('10238480',47,143,167)]:
 f=base/f'北朝-{pid}.html'
 if page:
  b=page.read_bytes();assert h(b)=='dbe81beee071c61ee669ffab7f59b87252bad35b3a7d6c40b03bc10262388f79'
  file(f,re.search(rb'<td class="t_f" id="postmessage_'+pid.encode()+rb'">.*?</td>',b,re.S)[0])
 frag=f.read_text()
 assert set(re.findall(r'<[^>]+>',frag))<={'<td class="t_f" id="postmessage_'+pid+'">','<br/>','</td>','<div align="left">','</div>','<i class="pstatus">','</i>'}
 raw=re.sub('<i class="pstatus">.*?</i>','',frag,flags=re.S).replace('</div>','\n')
 parts=[t.strip()for t in html.unescape(re.sub('<[^>]+>','',raw)).splitlines()if t.strip()]
 assert parts==ls[i-1:j:2]
 rr.append(['2527',pid,n,i,j,len(parts),size(''.join(parts).encode()),msha,'dbe81beee071c61ee669ffab7f59b87252bad35b3a7d6c40b03bc10262388f79',h(f.read_bytes()),url+'#pid'+pid])
table(root/'follow-posts-279.csv',rr)
rr=[['编号','修订','图序','文件','存档响应','记录SHA256','原存页图址']]
from urllib.parse import unquote
entries=list(csv.DictReader((P/'sources/cloud/europe-images-273.csv').open(encoding='utf-8-sig')))
for n,rev in enumerate(['30732','8724']):
 for j,entry in enumerate(entries,1):
  r,digest=receipt(f'photo-{n}-{j}.json')
  assert r['status']=='404' and r['size']==0 and unquote(r['url']).endswith('/'+entry['文件名'])
  rr.append(['2334',rev,j,entry['文件名'],r['status'],digest,r['url']])
table(root/'follow-images-279.csv',rr)
print('梧州大战第32、47楼与35段核合。四图八次存档请求未取到原图。')
