"""从公开存页重建作者节点，按发文号、署名、账号、段号复核。参数为批目录、存页目录。"""
from pathlib import Path
import sys,csv,hashlib,json,re,io
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
D,S=map(Path,sys.argv[1:3])
build='--build' in sys.argv
def sha(b):return hashlib.sha256(b).hexdigest()
def cp(b):return len(''.join(b.decode().split()))
def save(p,b):
 if build:
  p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 assert p.read_bytes()==b,p.name
def table(p,head,ls):
 f=io.StringIO();w=csv.writer(f,lineterminator='\n');w.writerow(head.split());w.writerows(ls)
 save(p,f.getvalue().encode('utf-8-sig'))
k='S0237';d=D/k
rec=json.loads((S/(k+'.json')).read_text())
site=rec['archived_snapshots']['closest']['url'].replace('http://web.archive.org/','https://web.archive.org/')
assert site=='https://web.archive.org/web/20250423145138/https://lgqmonline.top/thread-19095-1-1.html'
page=(S/(k+'.tmp')).read_bytes();p=html.fromstring(page.decode())
assert '金城宾馆前世今生'in p.xpath('//title/text()')[0]
tags=p.xpath('//*[starts-with(@id,"postmessage_")]');assert len(tags)==6
posts=[];pics=[]
for i,x in enumerate(tags,1):
 pid=x.get('id')[12:]
 div=x.xpath('ancestor::div[starts-with(@id,"post_")]')[-1]
 a,=div.xpath('.//div[contains(@class,"authi")]/a[contains(@class,"xw1")]')
 if i>3:assert a.text_content().strip()!='洪璜楠';continue
 assert a.text_content().strip()=='洪璜楠'and 'space-uid-245.html'in a.get('href')
 assert pid==['532592663','532592664','532592671'][i-1]
 for z in x.iter():
  assert z.tag in ('td','br','div','font','img')
  if z.tag=='img':
   link=z.get('src').split('im_/')[1];assert re.fullmatch(r'https://pic[1-4].zhimg.com/80/v2-[0-9a-f]{32}_720w.webp',link)
   n=len(pics)+1;pic=(S/f'pic{n}.tmp').read_bytes()
   assert pic[:4]==b'RIFF' and pic[8:12]==b'WEBP'
   save(d/f'插图/{n:03}.webp',pic)
   pics.append([k,n,n+1 if n<6 else '',['街区地图','红砖住宅','围墙与立面','窗台与木窗','红伞阳台','照相馆门面'][n-1],len(pic),sha(pic),link])
  z.attrib.clear()
 node=html.tostring(x,encoding='utf-8',with_tail=False);save(d/'原帖'/(pid+'.html'),node)
 if i>1:assert not x.text_content().strip() and not x.xpath('.//img')
 else:
  url=site+'#pid'+pid
  for z in x.iter():
   if z.tag in ['br','div']:z.tail='\n'+(z.tail or '')
   if z.tag=='div':z.text='\n'+(z.text or '')
  lines=[y.strip() for y in x.text_content().splitlines()if y.strip()]
  assert len(lines)==9 and lines[5]=='喜庆的元老小院' and lines[6].startswith('在龟岗') and len(pics)==6
  assert all(re.fullmatch('(?:“”)*',''.join(re.findall('[“”‘’"*＊□■�]',t)))for t in lines)
  body=('\n'.join(lines)+'\n').encode()
  for name in (['00 存本.txt','02 整理正文.txt','分章/001.txt'] if build else ['00 存本.txt']):save(d/name,body)
 posts.append([k,i,pid,'主楼'if i==1 else'无文字及图位',sha(node),sha(page),site+'#pid'+pid])
table(d/'目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',[[k,1,'临高秘闻录之——金城宾馆前世今生',1,9,cp(body),sha(body),url]])
table(D/'hotel-224.csv','编号 页内序 发文号 范围 节点SHA256 网页SHA256 来源',posts)
table(D/'images-224.csv','编号 序 原图说所在行 图像内容编辑简记 原字节 SHA256 图片链接',pics)
print(k,len(lines),len(pics),cp(body),sha(body))
if not build:
 t=Path(sys.argv[3])/'text'/k
 assert body==(t/'manuscript.txt').read_bytes()==(t/'chapters/001.txt').read_bytes()
