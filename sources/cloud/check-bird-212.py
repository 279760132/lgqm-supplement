"""从公开存页重建作者节点，按发文号、署名、账号、段号复核。参数为批目录、存页目录。"""
from pathlib import Path
import sys,csv,hashlib,json,re,io
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
D,S=map(Path,sys.argv[1:3]);k='S0095';d=D/k
build=__name__=='__assemble__'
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
raw=[];chapters=[];ch=[];ax=[];posts=[];edits=[];j0=1
for numpage in [1,2,3]:
 f=k+('-page'+str(numpage) if numpage>1 else '')
 rec=json.loads((S/(f+'.json')).read_text());c=rec['archived_snapshots'].get('closest')
 if not c:continue
 site=c['url'].replace('http://web.archive.org/','https://web.archive.org/')
 assert site=='https://web.archive.org/web/'+c['timestamp']+f'/https://lgqmonline.top/thread-20604-{numpage}-1.html'
 page=(S/(f+'.tmp')).read_bytes();p=html.fromstring(page.decode())
 assert '井底之鸟'in p.xpath('//title/text()')[0]
 tags=p.xpath('//*[starts-with(@id,"postmessage_")]')
 for idx,x in enumerate(tags,1):
  pid=x.get('id')[12:]
  div=x.xpath('ancestor::div[starts-with(@id,"post_")]')[-1]
  a=div.xpath('.//div[contains(@class,"authi")]/a[contains(@class,"xw1")]')
  if not a or a[0].text_content().strip()!='玎某人':continue
  assert 'space-uid-19503.html' in a[0].get('href')
  assert pid not in {r[3]for r in posts}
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
  stamp=lines.pop(0) if lines[0].startswith('本帖最后由 玎某人 于 ')else''
  body=b''
  order=['532619586','532619587','532619588','532619589','532619590','532620276','532620547','532621292','532621686','532622106']
  if pid in order:
   num=order.index(pid)+1;assert len(ch)==num-1 and lines[0].startswith('一二三四五六七八九十'[num-1]+'，')
   if stamp:addon('第%d章编辑时间'%num,(stamp+'\n').encode())
   if num==1:
    for j,v in [(61,'“'),(76,'”')]:change(14,j,'"',v,'原型名直引号转中文引号')
   if num==6:change(3,573,'“','”','同列口令分别闭引')
   if num in (7,8):
    for i in ([5,7,8,9] if num==7 else [2,3]):
     assert ''.join(re.findall('“|”',lines[i-1]))==('”“”“' if i==5 else '”“')
     for m in list(re.finditer('[“”]',lines[i-1])):change(i,m.start()+1,m.group(),'“'if m.group()=='”'else'”','据同段称呼、答语及提示语校正引号方向')
   for t in lines:
    assert re.fullmatch('(?:“(?:‘’)*”|‘’)*',''.join(re.findall('[“”‘’"*＊□■�]',t)))
   body=('\n'.join(lines)+'\n').encode();chapters.append(body);save(d/f'分章/{num:03}.txt',body)
   ch.append([k,num,lines[0],j0,j0+len(lines)-1,cp(body),sha(body),url]);j0+=len(lines)
   typ='第%d章'%num
  elif pid=='532619585':
   assert '纯手打无AI' in lines[-1];typ='作者自述与征集';addon(typ,orig)
  elif pid=='532622107':
   typ=lines[0];assert typ=='航空工业发展立案建议';addon(typ,orig)
  elif pid=='532624403':
   assert '暂时停更' in lines[0] and lines[1]=='澳宋航空器发展简史'
   typ='停更说明及发展简史'
   addon('停更说明',('\n'.join([stamp,lines[0]])+'\n').encode())
   addon(lines[1],('\n'.join(lines[1:])+'\n').encode())
  else:typ='作者答读者，仅存原帖节点'
  posts.append([k,numpage,idx,pid,typ,cp(orig),sha(orig),sha(node),sha(page),sha(body)if body else '',url])
assert len(ch)==10 and len(posts)==23 and len(edits)==17
save(d/'00 存本.txt',b''.join(raw));save(d/'02 整理正文.txt',b''.join(chapters))
table(d/'目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',ch)
table(d/'附录目录.csv','编号 顺序 分件名 非空白字符 SHA256 来源',ax)
table(D/'bird-212.csv','编号 页号 页内序 发文号 范围 原段字符 原段SHA256 节点SHA256 网页SHA256 正文SHA256 来源',posts)
table(D/'edits-212.csv','编号 发文号 章 章内行 列 旧符 新符 处理 改前段SHA256 改后段SHA256',edits)
print(len(posts),len(ch),len(ax),len(edits),cp(b''.join(chapters)),cp(b''.join(raw)))
