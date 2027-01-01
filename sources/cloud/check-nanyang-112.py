"""从原书库及北朝指定提交还原《星拳旗下的12个瞬间》第二、三章，核查私存成稿与分章。"""
from pathlib import Path
import re,csv,sys,subprocess,unicodedata,hashlib
if not __debug__:raise SystemExit('请关闭优化选项')
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def git(p,rev,path):return ['']+subprocess.check_output(['git','-C',str(p),'show',rev+':'+path]).decode().splitlines()
def clean(x):
 x=x.strip()
 if x.startswith(('<div','</div>','<hr>','{{Quote|','}}')):return ''
 return x.strip('=').replace("'''",'').strip()
def change(i,x):
 if i==395:x=x.replace('夜幕中这时','夜幕中。这时')
 if i in (439,588,664,718):
  assert x.startswith('"')
  x='“'+x[1:]
 if i in (439,459):
  for word in ['广州大世界','羔羊','炎黄']:
   x=x.replace('“'+word+'”','‘'+word+'’')
 if i in (445,459,746,754,762,770,809):
  x=re.sub(r'[＜<]{2}([^＞>]+)[＞>]{2}',r'《\1》',x)
 if i in (445,449,451,459,746,754,762,770,809):
  x=re.sub('[-－—]{3,}','——',x)
  if i==449:x=x.removesuffix('-')
 return x
info={
 '2479-02':[(347,395,766,812,'开端'),(399,437,874,912,'广州城府衙'),(439,451,918,928,'笔记与工作日志'),(455,461,934,940,'外情局评估报告')],
 '2479-03':[(468,534,1006,1122,'正午'),(538,584,1148,1188,'前往聚居点'),(588,612,1282,1304,'港口舰队'),(614,660,1310,1354,'炮击与逃亡'),(664,714,1442,1492,'苏托哈'),(718,734,1498,1514,'周进'),(738,811,1566,1580,'半月前的报道与檄文')]}
def pack(s):return ('\n\n'.join(s)+'\n').encode()
def verify(orig,north,result=None):
 a=git(orig,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/星拳旗下的12个瞬间.txt')
 b=git(north,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/639849.md')
 assert b[942].strip()=='本章完'
 assert '外＃￥残￥＃内＆＾%忍' in a[767] and '外＃￥残￥＃内＆＾%忍' in b[1566]
 edits=[]
 for k,seq in info.items():
  def same(path,data):
   if result:assert (Path(result)/k/path).read_bytes()==data,path
  old=[];new=[]
  for j,(l,r,o,e,label) in enumerate(seq,1):
   selected=[]
   for i in range(l,r+1):
    x=clean(a[i])
    if not x:continue
    y=change(i,x)
    assert norm(x)==norm(y)
    if x!=y:edits.append([k,j,i,len(new)*2+1,sha(x),sha(y)])
    old.append(x);new.append(y);selected.append(y)
   block='\n'.join(b[o:e+1])
   same(f'对照/北朝{j:03}.txt',(block+'\n').encode())
   same(f'分章/{j:03}.txt',pack(selected)+(b'\n' if j<len(seq)else b''))
   cleaned=re.sub(r'^本帖最后由 xuelindiao 于 2016-11-8 15:0[68] 编辑 ','',block)
   assert norm(''.join(selected).replace('第三章','三',1) if l==468 else ''.join(selected))==norm(cleaned),(k,l)
  if k=='2479-02':
   same('附录/001.txt',pack([clean(a[463])]))
   same('对照/完结.txt',(b[942]+'\n').encode())
  same('原件/旧页.txt',('\n'.join(a[seq[0][0]:seq[-1][1]+(3 if k=='2479-02' else 1)])+'\n').encode())
  same('00 存本.txt',pack(old))
  same('02 整理正文.txt',pack(new))
  text=pack(new).decode()
  assert sha(text)=={'2479-02':'f3b024c620dcc33415a12aa57f304c816c03935b70e6dec378d418ef2ca7a205','2479-03':'6092fad72af56d48a16967d723f0f1336e3bef9159559c869724325cfe272f12'}[k]
  stack=[]
  for c in text:
   if c in '“‘《':stack.append(c)
   if c in '”’》':assert stack.pop()==dict(zip('”’》','“‘《'))[c]
  assert not stack
  print(k,len(seq),len(new),len(''.join(text.split())),sha(text))
 return edits
if __name__=='__main__':
 changes=verify(*sys.argv[1:])
 print('两章与北朝十一件归一相合，标点变动行数',len(changes))
