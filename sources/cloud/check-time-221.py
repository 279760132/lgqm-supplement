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
def addon(title,b):
 n=len(ax)+1;ax.append([k,n,title,cp(b),sha(b),url]);save(d/f'附录/{n:03}.txt',b)
def change(i,j,u,v,note):
 s=lines[i-1];assert s[j-1:j-1+len(u)]==u
 lines[i-1]=s[:j-1]+v+s[j-1+len(u):]
 edits.append([k,pid,num,i,j,u,v,note,sha(s.encode()),sha(lines[i-1].encode())])
posts=[];edits=[]
rec=json.loads((S/'S0214.json').read_text())
site=rec['archived_snapshots']['closest']['url'].replace('http://web.archive.org/','https://web.archive.org/')
assert site=='https://web.archive.org/web/20250104181616/https://www.lgqmonline.top/thread-20046-1-1.html'
page=(S/'S0214.tmp').read_bytes()
for k,name,uid,order in [('S0214','黄坏菜','19286','058 059 060 073 076 087'.split()),('S0214-13','量子玫瑰','1813',['089'])]:
 d=D/k;raw=[];chapters=[];ch=[];ax=[];j0=1
 p=html.fromstring(page.decode());assert '临高启明：2040' in p.xpath('//title/text()')[0]
 tags=p.xpath('//*[starts-with(@id,"postmessage_")]')
 assert len(tags)==14
 for idx,x in enumerate(tags,1):
  pid=x.get('id')[12:]
  div=x.xpath('ancestor::div[starts-with(@id,"post_")]')[-1]
  a=div.xpath('.//div[contains(@class,"authi")]/a[contains(@class,"xw1")]')
  if not a or a[0].text_content().strip()!=name:continue
  assert 'space-uid-'+uid+'.html' in a[0].get('href')
  assert pid.startswith('532610') and pid not in {r[3]for r in posts}
  url=site+'#pid'+pid
  for q in x.xpath('.//div[@class="quote"]'):q.drop_tree()
  for z in x.iter():
   assert z.tag in ['td','br','i','font','strong','span','p','div','a'],(pid,z.tag)
   z.attrib.clear()
  node=html.tostring(x,encoding='utf-8',with_tail=False);save(d/'原帖'/(pid+'.html'),node)
  for z in x.iter():
   if z.tag in ['br','div','p']:z.tail='\n'+(z.tail or '')
  lines=[u.strip()for u in x.text_content().splitlines()if u.strip()]
  orig=('\n'.join(lines)+'\n').encode();raw.append(orig)
  stamp=lines.pop(0) if lines[0].startswith('本帖最后由 '+name+' 于 ')else''
  body=b''
  if pid[-3:] in order:
   num=order.index(pid[-3:])+1;assert len(ch)==num-1
   assert lines[0].startswith('第'+'一二三四五六'[num-1]+'章' if k=='S0214' else '（伪）第2章 旧世界2071')
   if stamp:addon('编辑时间 · '+lines[0],(stamp+'\n').encode())
   if k=='S0214':
    for n,i in [(1,18),(1,19),(3,7)]:
     if n==num:change(i,1,'”','“','直接对话起首引号反向')
    for n,i in [(1,18),(1,19),(3,6),(3,29),(4,15),(5,27)]:
     if n==num:change(i,len(lines[i-1]),'“','”','直接对话末引反向')
    if num in (2,3):
     i=17 if num==2 else 5;j=lines[i-1].index('“菌痰”')+1
     change(i,j,'“','‘','外层对话内引改为单引');change(i,j+3,'”','’','内引闭合')
    if num==6:change(9,len(lines[8]),'”','','上行机器答复已闭合，本行叙述无开引')
   for t in lines:assert re.fullmatch('(?:“(?:‘’)*”|‘’)*',''.join(re.findall('[“”‘’"*＊□■�]',t)))
   body=('\n'.join(lines)+'\n').encode();chapters.append(body);save(d/f'分章/{num:03}.txt',body)
   ch.append([k,num,lines[0],j0,j0+len(lines)-1,cp(body),sha(body),url]);j0+=len(lines)
   typ=lines[0]
  else:
   typ={'057':'作者引言及大纲','078':'技术年代说明','083':'设定说明'}[pid[-3:]];addon(typ,orig)
  posts.append([k,1,idx,pid,typ,cp(orig),sha(orig),sha(node),sha(page),sha(body)if body else '',url])
 assert len(ch)==len(order)
 save(d/'00 存本.txt',b''.join(raw));save(d/'02 整理正文.txt',b''.join(chapters))
 table(d/'目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',ch)
 table(d/'附录目录.csv','编号 顺序 分件名 非空白字符 SHA256 来源',ax)
 print(k,len(ch),len(ax),len(edits),cp(b''.join(chapters)),cp(b''.join(raw)))
assert len(posts)==10 and len(edits)==14
table(D/'time-221.csv','编号 页号 页内序 发文号 范围 原段字符 原段SHA256 节点SHA256 网页SHA256 正文SHA256 来源',posts)
table(D/'edits-221.csv','编号 发文号 章 章内行 列 旧符 新符 处理 改前段SHA256 改后段SHA256',edits)
