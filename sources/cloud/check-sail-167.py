"""离线核两份旧存稿、存页及全部分件。传本批根目录、私库根目录，第三参可给历史页目录。"""
from pathlib import Path
import csv,io,hashlib,json,re,sys,unicodedata
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def size(s):return len(''.join(s.split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def source(k,t):
 from lxml import html
 p=html.fromstring(t).get_element_by_id('mw-content-text')
 if k=='2772':
  nodes=[x for x in p.xpath('.//p|.//h2|.//h3|.//li|.//div')if x.text_content().strip() and (x.sourceline in [329,331] or x.sourceline>=355 and x.tag!='div')]
 else:
  nodes=[x for x in p.xpath('.//p|.//h2') if (x.sourceline==476 or x.sourceline>=508)and x.text_content().strip()]
 assert len(nodes)==len({x.sourceline for x in nodes})
 result=[]
 for x in nodes:
  i=x.sourceline;s=x.text_content().strip()
  result.append([i,x.tag,sha(s.encode()),size(s),None if k=='2772'and i in (1053,1054,1055,1057,1058,1059)else s])
 return result
def join(ls):return ''.join(x+'\n' for x in ls).encode()
def produce(k,old,items):
 raw={i:t for i,tag,h,num,t in items if t is not None}
 assert all(sha(t.encode())==h and size(t)==num for i,tag,h,num,t in items if t is not None)
 lines=old.decode('utf-8-sig').splitlines()
 edits=[];parts=[];ann=[]
 def edit(data,i,j,u,v,note):
  s=data[i];assert s[j:j+len(u)]==u
  data[i]=s[:j]+v+s[j+len(u):]
  edits.append([k,i,j+1,u,v,note,sha(s.encode()),sha(data[i].encode())])
 if k=='2772':
  assert len(items)==678 and len(raw)==672
  a=''.join(norm(t)for i,tag,_,_,t in items if i<720 and tag!='h3'and i!=377)
  b=''.join(norm(x)for i,x in enumerate(lines,1)if i not in [43,45,137,201,255,295,371,461,523,577,579,581])
  assert a==b and len(a)==22475
  assert [(i,t.index('*')+1)for i,t in raw.items()if '*'in t]==[(536,53),(710,53),(748,53),(878,122)]
  for i,j in [(1081,11),(1084,28)]:edit(raw,i,j-1,'“','”','同段专名结束，后接句号或方位词')
  for i in (536,710,748):edit(raw,i,52,'*','','注号，说明移附录')
  removals=set()
  for title,ids in [('齐冬岛注',[566]),('农历月注',[718]),('须德海与荷兰农业三段注',[755,756,757]),('埃姆登及改编说明',[1129])]:
   ann.append((title,ids,join(raw[i]for i in ids)));removals.update(ids)
  ann.append(('旧稿气压计题记',[579,581],join(lines[i-1]for i in (579,581))))
  starts=[329,377,430,467,523,568,618,654,682,720,760,803,869,992,1130]
  assert [i for i,t,_,_,_ in items if t=='h3']==[378]+starts[2:-1]
  for j,(lo,hi)in enumerate(zip(starts,starts[1:])):
   ids=[i for i in raw if lo<=i<hi and i not in removals]
   title=raw[355] if not j else raw[378] if j==1 else raw[lo]
   parts.append((title,ids,join(raw[i]for i in ids)))
 else:
  assert len(lines)==2687 and len(items)==1343 and norm(''.join(raw.values()))==norm(old.decode('utf-8-sig'))
  d={i:t for i,t in enumerate(lines,1)if t.strip()}
  assert list(raw.values())[:-2]==list(d.values())[:-3] and raw[1873]==d[2687]
  assert [raw[i]for i,t,_,_,_ in items if t=='h2']==list(map(str,range(1,25)))
  ann.append(('题前说明',[1],join([d[1]])))
  edit(d,169,13,'“','”','问句尾反向引号，保留问号位置')
  for i in (689,1213,1569):edit(d,i,len(d[i]),'','”','后段已换叙述或发言，补闭引')
  for i in (1543,1987):edit(d,i,len(d[i])-1,'”','','对白后为叙述，去多余闭引')
  edit(d,2035,0,'”','“','独立发言的首引方向')
  edit(d,2499,0,'','“','续段发言有闭引，补首引')
  edit(d,2137,len(d[2137]),'',d[2139][:1],'单引内断词，此字自下一行移入，合并两行')
  d[2137]+=d.pop(2139)[1:]
  starts=[i for i,x in d.items()if x.isdigit()]
  assert [d[i]for i in starts]==list(map(str,range(1,25)))
  for lo,hi in zip(starts,starts[1:]+[2688]):
   ids=[i for i in d if lo<=i<hi]
   parts.append((d[lo],ids,join(d[i]for i in ids)))
  assert norm(b''.join(x[2] for x in parts).decode())==norm(''.join(lines[1:]))
 return parts,ann,edits
def rows(p):
 with p.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def verify(batch,v,src=None):
 hist=v/'library/临高启明同人底稿总集'
 edits=[]
 for r in rows(batch/'witness-167.csv'):
  k=r['编号'];d=batch/k
  h,=[q for q in rows(hist/'底稿索引.csv')if q['卷号']==k]
  old=(hist/h['文件']).read_bytes()
  assert sha(old)==h['SHA256']==r['旧稿SHA256']
  items=json.loads((d/'旧页节点.json').read_text())
  if src:
   b=(src/('idx'+r['目录序号']+'.tmp')).read_bytes()
   assert sha(b)==r['响应SHA256']and source(k,b.decode())==items
  pp,aa,ee=produce(k,old,items);edits.extend(ee)
  assert (d/'00 存本.txt').read_bytes()==(old if k=='2508' else join(x[4]for x in items if x[4]is not None))
  for label,parts in [('分章',pp),('附录',aa)]:
   for n,(_,_,b)in enumerate(parts,1):assert (d/label/f'{n:03}.txt').read_bytes()==b
  s=b''.join(x[2]for x in pp)
  assert s==(d/'02 整理正文.txt').read_bytes()
  print(k,len(items),len(pp),len(aa),size(s.decode()))
 assert [list(x.values())for x in rows(batch/'edits-167.csv')]==[list(map(str,x))for x in edits]
if __name__=='__main__':verify(*map(Path,sys.argv[1:]))
