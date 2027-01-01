"""复验操作者持有的修订28079文本节点、选本、原分件与校记。"""
from pathlib import Path
import hashlib,re,sys,json,csv,unicodedata
if not __debug__:raise SystemExit('不能跳过断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def n(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def size(t):return len(''.join(t.split()))
def digest(t):return sha(t.encode())
def parse(buf):
 from lxml import html
 s=buf.decode();p=html.fromstring(s).get_element_by_id('mw-content-text')
 assert 'wgRevisionId":28079' in s
 nodes={}
 for x in p.xpath('.//p|.//h1|.//h2|.//div[@class="thumbcaption"]'):
  i=x.sourceline;t=x.text_content().strip()
  if i<547 or not t:continue
  assert str(i) not in nodes
  nodes[str(i)]=['caption' if x.tag=='div' else 'quote' if x.xpath('ancestor::blockquote') else x.tag,t]
 links=[[x.sourceline,x.text_content().strip(),x.get('href')]for x in p.xpath('.//a[@href]')if 472<=x.sourceline<492 or x.sourceline in (687,773,774)]
 return {'修订':28079,'响应SHA256':sha(buf),'原题与权属':p.text_content().split('目录')[0].strip(),'原发及互引':links,'图位':[[x.sourceline,x.get('src')]for x in p.xpath('.//img')],'节点':nodes}
def build(d,oldroot,write=False):
 data=json.loads((d/'原页.json').read_text());a={int(i):v for i,v in data['节点'].items()}
 def save(name,b):
  f=d/name
  if write:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  assert f.read_bytes()==b,name
 assert '未完结' in data['原题与权属'] and 'opteron' in data['原题与权属']
 assert all('thread-'+str(no)+'-'in data['原发及互引'][j][2] for j,no in enumerate([3097,5875]))
 assert '原帖不再更新' in a[548][1]
 posts=[[i,u.split('20201204041242/')[-1]] for i,t,u in data['原发及互引'] if i<492]
 assert len(posts)==18
 edits=[];pieces=[];pos=[];sel=[];ann=[];idx=[]
 def sep(i,j,orig,new,why):
  assert a[i][1][j:j+len(orig)]==orig
  edits.append([i,j+1,orig,new,why])
 for i,(kind,text)in a.items():
  if i<547 or i>=820:continue
  if i in (547,548,685,686,687,798,801):
   ann.append((i,text));continue
  if i in (773,774):
   x=text.index('（经过请参见');end=text.index('）白羽'if i==773 else '）看到',x)+1
   ann.append((i,text[x:end]));text=text[:x]+text[end:]
  if i==719:
   j=text.index('？说话者')+1;sep(i,j,'','”','发言转叙述处补闭引');text=text[:j]+'”'+text[j:]
  quotes=list(re.finditer('[“”]',text))
  assert len(quotes)%2==0,i
  if i!=719:
   desired='“”“‘’”' if i==728 else '“”'*(len(quotes)//2)
   for match,mark in zip(quotes,desired,strict=True):
    if match[0]!=mark:
     j=match.start();sep(i,j,match[0],mark,'引语内名词改用内引'if mark in '‘’' else '按发言及名词边界校正方向')
     text=text[:j]+mark+text[j+1:]
  assert re.fullmatch('([^“”]|“[^“”]*”)*',text),i
  if kind=='h2':
   assert int(text.split('.')[0])==len(pieces)+1
   pieces.append((text,[]))
  pieces[-1][1].append((i,text))
 assert len(pieces)==17 and len(ann)==9
 extras=[('版本题及另开帖说明',ann[:2]),('图注两处与视频提示',ann[2:5]),('两处抉择互引',ann[5:7]),('节末问答',ann[7:])]
 for label,units in [('分章',pieces),('附录',extras)]:
  for no,(title,lines)in enumerate(units,1):
   t='\n'.join(z for _,z in lines)+('\n\n'if label=='分章' and no<len(units)else'\n')
   save(label+f'/{no:03}.txt',t.encode())
   if label=='分章':sel.append(t)
   pos.append(['S0465',label,no,title,','.join(str(i)for i,z in lines),size(t),digest(t)])
 z=''.join(sel);save('02 整理正文.txt',z.encode())
 save('00 存本.txt',('\n'.join(t for i,(_,t)in a.items() if i<820)+'\n').encode())
 assert not re.search('[*＊□■�]',z)
 for title,lines in pieces+extras:
  for i,t in lines:idx.append(i)
 assert sorted(idx)==sorted([i for i in a if i<820]+[773,774])
 for i,(kind,t)in a.items():
  if i>=820:continue
  v=[q for title,ls in pieces+extras for j,q in ls if j==i]
  if i in (773,774):assert n(v[0])==n(t.replace(v[1],'')) and t.count(v[1])==1
  else:assert len(v)==1 and n(v[0])==n(t)
 before=[i for i,(kind,t)in a.items()if i>820 and kind=='h2']
 assert len(before)==20
 old=[]
 for j,(start,stop)in enumerate(zip(before,before[1:]+[9999]),1):
  key=[i for i in a if start<=i<stop]
  v=n((oldroot/f'分章/{j:03}.txt').read_text())
  app={15:[1,2],16:[3]}.get(j,[])
  ext=''.join(n((oldroot/f'附录/{num:03}.txt').read_text())for num in app)
  w=n(''.join(a[i][1]for i in key))
  assert w==v+ext,(j,len(v),len(ext),len(w))
  old.append(['2153',j,a[start][1],start,key[-1],len(v),len(ext),digest(w)])
 assert a[889][1][66:68]=='**' and a[623][1][103:106]=='拔出来'
 left,right=map(n,a[889][1].split('**'));assert left[-15:]+'拔出来'+right[:4]in n(a[623][1])
 return {'positions':'编号 类别 顺序 件名 旧页行 非空白字符 SHA256'.split(),'punctuation':'修订行 原列 原符 校后 依据'.split(),'old-parts':'编号 旧分件 题名 起行 末行 归一正文 归一附注 合并归一SHA256'.split(),'post-links':'修订行 入口'.split()},[pos,edits,old,posts]
if __name__=='__main__':
 private=Path(sys.argv[1]);d=private/'cloud/161/S0465'
 h,rs=build(d,private/'cloud/011/2153')
 for (name,fields),z in zip(h.items(),rs):
  with Path(__file__).with_name(name+'-161.csv').open(encoding='utf-8-sig')as f:assert list(csv.reader(f))==[fields]+[list(map(str,x))for x in z]
 if len(sys.argv)>2:assert parse(Path(sys.argv[2]).read_bytes())==json.loads((d/'原页.json').read_text())
 print('复验二版17节、四件附录、初版20件及校记',len(rs[1]))
def compare(d,v):
 import collections
 refs=[(f'{j:03}',n((v/f'cloud/011/2153/分章/{j:03}.txt').read_text()))for j in range(1,21)]
 ix=collections.defaultdict(set)
 for k,b in refs:
  for i in range(len(b)-14):ix[b[i:i+15]].add(k)
 out=[]
 for f in sorted((d/'分章').glob('*.txt')):
  hits=collections.defaultdict(set);s=n(f.read_text())
  for i in range(len(s)-14):
   for k in ix[s[i:i+15]]:hits[k].update(range(i,i+15))
  out.append([f.stem,len(s),len(set().union(*hits.values())),*[len(hits[k])for k,b in refs]])
 return [['二版分件','归一长度','初版命中并集',*[k for k,b in refs]],*out]
if __name__=='__main__':
 with Path(__file__).with_name('parallel-161.csv').open(encoding='utf-8-sig')as f:assert list(csv.reader(f))==[list(map(str,z))for z in compare(d,private)]
