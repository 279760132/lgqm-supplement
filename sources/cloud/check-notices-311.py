"""可从原库固定提交重提取三页四份资料，按定位行校验旧版、分件和附注。"""
import re,hashlib,subprocess,csv,sys,urllib.parse
from pathlib import Path
REV="a4f7b3385a6ddd115abd1633f8e205a67c60076f"
pages={1023:'蒸包局紧急通告',503:'杜旭宇元老的理论研究',372:'澳宋宣传机器对欧洲艺术的影响'}
items={
'S0937':(1023,'言英','蒸包局紧急通告','https://zhuanlan.zhihu.com/p/31187424',[(36,50,'通告')],[]),
'S0938':(1023,'土豆炖唐僧','锦衣卫北镇抚司招人啦','',[(55,60,'招募'),(62,90,'职位'),(95,103,'职责'),(108,118,'要求'),(123,125,'待遇'),(131,135,'特别说明')],[]),
'S0939':(503,'dxy112235','杜旭宇元老的理论研究','http://tieba.baidu.com/p/4419029251',[(35,37,'人物与办公室'),(39,53,'理论研究一')],[(59,63,'作者说明')]),
'S0940':(372,'红茶提督','澳宋宣传机器对欧洲艺术的影响','http://bbs.northernbbs.cn/thread-552996-1-1.html',[(32,42,'讨论正文')],[])}
def sha(z):return hashlib.sha256(z).hexdigest()
def count(z):return len(''.join(z.decode().split()))
def raw(o,i):return subprocess.check_output(['git','-C',o,'show',REV+':data/wikitext/'+pages[i]+'.txt'])
def link(i,a,b):return 'https://github.com/lzjluzijie/lgqm/blob/'+REV+'/data/wikitext/'+urllib.parse.quote(pages[i]+'.txt')+f'#L{a}-L{b}'
def clean(x):
 s=re.sub(r'<!--.*?-->|<[^>]*>', '', x).strip().strip('=').replace("'''",'').strip()
 return s
def tables(o):
 for k,(i,author,title,origin,part,extra) in items.items():
  src=raw(o,i);l=src.decode().splitlines()
  assert author in src.decode() and title in src.decode() and (not origin or origin in src.decode())
  if k=='S0938':assert author in l[57] and '作者' in l[57]
  rec=[];body=b'';chs=[];att=[];files={}
  for group,sections in [('正文',part),('附录',extra)]:
   for j,(a,b,name)in enumerate(sections,1):
    block=l[a-1:b]
    text=[clean(x)for x in block if clean(x)]
    assert text and not any(re.search(r'[\[\]{}*■□�]',v)for v in text)
    z=(('\n'if group=='正文'and body else '')+'\n\n'.join(text)+'\n').encode()
    files[group+f'/{j:03}.txt']=z
    rec.append([k,title,author,i,group,j,name,a,b,len(text),count(z),sha(z),sha(('\n'.join(block)+'\n').encode()),sha(src),link(i,a,b),origin])
    if group=='正文':
     st=body.count(b'\n')+1;body+=z
     chs.append([k,j,name,st,body.count(b'\n'),count(z),sha(z),link(i,a,b)])
    else:att.append([k,j,name,count(z),sha(z),link(i,a,b)])
  assert body.decode().count('“')==body.decode().count('”')
  yield k,src,body,files,rec,chs,att
def read(f):
 with f.open(encoding='utf-8-sig')as h:return list(csv.reader(h))[1:]
def check(v,p,o):
 c=p/'sources/cloud';d=v/'cloud/311';refs=[];ch=[];an=[]
 for k,src,body,files,rec,chs,att in tables(o):
  f=d/k
  assert (f/'原始页.txt').read_bytes()==src
  assert (f/'02 整理正文.txt').read_bytes()==body
  assert (f/'00 存本.txt').read_bytes()==body
  for name,z in files.items():assert (f/name.replace('正文/','分章/')).read_bytes()==z
  assert read(f/'目录.csv')==[list(map(str,r))for r in chs]
  refs.extend(rec);ch.extend(chs);an.extend(att)
 for name,rs in [('notices',refs),('chapters',ch),('annex',an)]:
  assert read(c/(name+'-311.csv'))==[list(map(str,r))for r in rs]
 print('三页四项分署，十件正文及一件附注重提取一致')
if __name__=='__main__':
 if not __debug__:raise SystemExit('请启用断言')
 check(*map(Path,sys.argv[1:4]))
