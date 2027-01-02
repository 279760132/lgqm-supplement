"""私存库、公开库、两份存页所在目录。原始网页只在本地复验，另存清理后的署名节点。"""
from pathlib import Path
from lxml import html
import csv,sys,io,hashlib,json
if not __debug__:raise SystemExit('请启用断言')
v,p,src=map(Path,sys.argv[1:4]);build=__name__=='__assemble__'
base=src/'raw' if build else v/'cloud/343'
cloud=p/'sources/cloud'
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def save(f,b):
 if build:
  f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 assert f.read_bytes()==b,f
def table(t,h,items):
 f=io.StringIO();w=csv.writer(f,lineterminator='\n');w.writerow(h.split());w.writerows(items)
 save((src if build else cloud)/(t+'-343.csv'),f.getvalue().encode('utf-8-sig'))
def lookup(i):return json.loads((base/f'查档/{i}.json').read_text())
prior={r['发文号']:r for r in rows(cloud/'bird-212.csv')if r['页号']=='2'}
assert len(prior)==11
work=[];seen=set()
for idx,pg,expected,digest in [(2,2,30,'e97348682d17731bbad4d6bca17c82a244fcf10bd2899e0efedac479a04275da'),(0,3,7,'f21eebba7b6e1def10e9087182368f40240d9e6af6eb5cd070548c69ab133248')]:
 page=(src/(str(idx)+'.tmp')).read_bytes()
 assert sha(page)==digest
 source=lookup(idx)['archived_snapshots']['closest']['url'].replace('http://','https://',1)
 tree=html.fromstring(page.decode());title=tree.xpath('//title/text()')[0]
 assert '6.6更新奇迹'in title and '井底之鸟'in title and f'第{pg}页'in title
 slots=tree.xpath('//*[starts-with(@id,"postmessage_")]');assert len(slots)==expected
 for i,x in enumerate(slots,1):
  pid=x.get('id')[12:]
  div=x.xpath('ancestor::div[starts-with(@id,"post_")]')[-1]
  a=div.xpath('.//div[contains(@class,"authi")]/a[contains(@class,"xw1")]')
  if not a or a[0].text_content().strip()!='玎某人':continue
  assert 'space-uid-19503.html' in a[0].get('href')and pid not in seen
  seen.add(pid)
  for q in x.xpath('.//div[@class="quote"]'):q.drop_tree()
  for z in x.iter():
   assert z.tag in ['td','br','i','font','strong','span','p','div','a']
   z.attrib.clear()
  node=html.tostring(x,encoding='utf-8',with_tail=False)
  if pg==2:
   assert sha(node)==prior[pid]['节点SHA256']
   assert node==(v/'cloud/212/S0095/原帖'/(pid+'.html')).read_bytes()
   note=prior[pid]['范围']+'，与212节点相同'
  else:
   note={'532636072':'答发射过程，解释滑翔机起飞','532636251':'答旋翼机，说明当时无续写计划'}[pid]
   assert ('起飞流程'if i==3 else '最近没有推进同人的计划')in x.text_content()
   save(base/'S0095/原帖'/(pid+'.html'),node)
  work.append(['S0095',pg,i,pid,19503,note,sha(node),digest,source+'#pid'+pid])
assert seen==set(prior)|{'532636072','532636251'}
table('replies','编号 页号 页内序 发文号 账号 性质 节点SHA256 网页SHA256 来源',work)
assert (v/'cloud/212/S0095/02 整理正文.txt').read_bytes()==(cloud/'text/S0095-01/manuscript.txt').read_bytes()
print('井底之鸟核两页37帖，11处同文，另存两则作者答复')
catalog={r['编号']:r for r in rows(cloud/'catalog.csv')}
keys='S0095 S0095 S0095 S0095 S0095 S0713 S0713 S0215 S0432 S0052 S0052 S0052 S0164 S0164 S0432 S0215 S0432 S0228 S0401 S0063 S0095'.split()
receipt=[]
for i,k in enumerate(keys):
 a=lookup(i);z=a['archived_snapshots'].get('closest');r=catalog[k]
 assert (i in [0,2,4])==bool(z)
 t=r['来源'].split('thread-')[-1].split('-')[0]
 if i==14:assert k=='S0432' and '11511' in r['复核说明'];t='11511'
 assert (('tid='+t)in a['url']or 'thread-'+t+'-'in a['url'])if k!='S0713'else '4104824004'in a['url']
 if z:assert z['available']and z['status']=='200'
 receipt.append([k,r['作品'],r['署名'],i,a['url'],sha((base/f'查档/{i}.json').read_bytes()),z['timestamp']if z else '',{0:'三页末七帖，作者两处答疑',2:'第二页30帖，11处署名节点与212同',4:'同212第二页存页，沿用原档'}.get(i,'此入口未返回快照')])
table('revisits','编号 作品 署名 回执号 查档地址 回执SHA256 存页时间 核对结果',receipt)
