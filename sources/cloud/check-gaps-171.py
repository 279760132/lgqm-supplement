"""依次传公开库、私存库及可选的存页目录，只读。"""
import sys,hashlib,csv,unicodedata,re,json
from pathlib import Path
if not __debug__:raise SystemExit('不可省略断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def load(f):
 with f.open(encoding='utf-8-sig')as s:return list(csv.DictReader(s))
def calc(P,V,src=None):
 C=P/'sources/cloud';tag={'2077':'053','S0164':'021','S0432':'014','2106':'105','2619':'091'}
 cc={x['编号']:x for x in load(C/'catalog.csv')};aft=[];e=[]
 for k,t in tag.items():
  d=V/'cloud'/t/k
  b=(d/'02 整理正文.txt').read_bytes();assert sha(b)==cc[k]['存本SHA256']
  rs=[x for x in load(C/('chapters-'+t+'.csv'))if x['编号']==k]
  blocks=[]
  for i,r in enumerate(rs,1):
   piece=(d/'分章'/f'{i:03}.txt').read_bytes()
   assert sha(piece)==r['SHA256']and int(r['顺序'])==i
   assert b.splitlines()[int(r['起行'])-1:int(r['止行'])]==piece.splitlines()
   aft.append([k,i,r['分件名'],r['起行'],r['止行'],r['非空白字符'],sha(piece),r['来源']])
   blocks.append(piece)
  assert b==b''.join(blocks),k
 for r in [x for x in load(C/'annex-021.csv')if x['编号']=='S0164'and x['顺序']in ('3','4','5')]:
  b=(V/'cloud/021/S0164/附录'/('%03d.txt'%int(r['顺序']))).read_bytes()
  assert sha(b)==r['SHA256']
  if r['顺序']=='3':assert '刘疙瘩受贿'in b.decode()and '没有存稿'in b.decode()
 if src:
  from lxml import html
  page=(src/'S0063-1.tmp').read_bytes()
  doc=html.fromstring(page.decode())
  assert '第61节' in doc.xpath('//title/text()')[0]
 for k,table in [('S0063','continued-parts.csv'),('S0401','collection-13-parts.csv')]:
  d,=(V/'library').glob('*/分书/'+k+' *')
  b=(d/'02 校读正文.txt').read_bytes();assert sha(b)==cc[k]['存本SHA256']
  start=1
  for r in load(P/'sources'/table):
   if r['编号']!=k:continue
   pid=r.get('发文号',r.get('发文号或旧稿定位'));typ=r['分区'];i=int(r['顺序'])
   folder='分件'if typ=='正文'else'附录'
   f,=(d/folder).glob('%03d *'%i);piece=f.read_bytes()
   assert sha(piece)==r.get('整理后 SHA256',r.get('分件 SHA-256'))
   if k=='S0063':
    if src:
     node=doc.get_element_by_id('postmessage_'+pid)
     text=node.text_content();pos=node.sourceline
    else:
     text=(V/'cloud/171/原发'/(pid+'.txt')).read_text()
     pos=int(next(x['存页行']for x in load(C/'east-171.csv')if x['发文号']==pid))
    s=norm(piece.decode());v=norm(text)
    if typ=='待遇附表':
     assert re.findall('原表[1-8]',s)==['原表'+str(i)for i in range(1,9)]
     s=re.sub('原表[1-8]','',s)
     assert v==s
     if src:assert len(node.xpath('.//table'))==8
    assert v.count(s)==1
    e.append([k,typ,i,pid,pos,len(s),v.index(s)+1,sha(piece),sha(text.encode()),r['原帖位置']])
   if typ!='正文':continue
   stop=start+len(piece.decode('utf-8-sig').splitlines())-1
   assert norm(piece.decode())==norm('\n'.join(b.decode('utf-8-sig').splitlines()[start-1:stop])),(k,start,stop)
   aft.append([k,i,r.get('分件',r.get('分件名')),start,stop,len(''.join(piece.decode('utf-8-sig').split())),sha(piece),r.get('原帖位置',r.get('阅读地址'))])
   start=stop+2
 k='2192';items=list((V/'library').glob('*底稿*校/未完或缺文/2192 */02 正文.txt'))
 assert len(items)==2 and all(sha(p.read_bytes())==cc[k]['存本SHA256']for p in items)
 ls=items[0].read_text().splitlines();heads=[1,163,235,305,425,565,697]
 for i,(l,h)in enumerate(zip(heads,heads[1:]+[len(ls)+2]),1):
  assert ls[l-1].startswith('第'+'一二三四五六七'[i-1]+'章')
  s='\n'.join(ls[l-1:h-2])
  aft.append([k,i,ls[l-1],l,h-2,len(''.join(s.split())),sha(s.encode()),cc[k]['来源']])
 return aft,e
if __name__=='__main__':
 P,V,*args=map(Path,sys.argv[1:])
 for name,data in zip(('ranges','east'),calc(P,V,*args)):
  assert [list(x.values())for x in load(P/'sources/cloud'/(name+'-171.csv'))]==[list(map(str,r))for r in data]
  print(name,len(data))
