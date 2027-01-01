"""传入187批目录、私存根及存页缓存。复核原始片段、正文切分与异署。"""
from pathlib import Path
import re,sys,csv,json,hashlib,unicodedata
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def build(root,V,archive,write=False):
 def save(file,b):
  f=root/file
  if write:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  assert f.read_bytes()==b
 def table(file,cols,rows):
  f=root/file
  if write:
   with f.open('w',encoding='utf-8-sig',newline='')as stream:csv.writer(stream,lineterminator='\n').writerows([cols.split()]+rows)
  with f.open(encoding='utf-8-sig')as stream:assert list(csv.reader(stream))==[cols.split()]+[list(map(str,v))for v in rows]
 sources=[];parts=[]
 for i,r,who,start,end,link in [
 (517,8455,'Hrdley',438,530,'http://lkong.cn/thread/432930'),
 (518,8465,'汉家天子使',438,658,'http://lkong.cn/thread/457516'),
 (1147,19842,'periodista',459,484,'https://zhuanlan.zhihu.com/p/40698524'),
 (1130,19666,'队长别开枪是我',434,462,'https://zhuanlan.zhihu.com/p/33986871')]:
  raw=(archive/f'idx{i}.tmp').read_bytes();meta=(archive/f'idx{i}.json').read_bytes()
  url=json.loads(meta)['archived_snapshots']['closest']['url'].replace('http://','https://',1)
  z=raw.decode();p=html.fromstring(z).get_element_by_id('mw-content-text')
  assert f'"wgRevisionId":{r},' in z and any(e.get('href').endswith(link)for e in p.xpath('.//a[@href]'))
  assert any(who in e.text_content() for e in p.xpath('.//td'))and any(e.text_content().strip()=='完结'for e in p.xpath('.//td'))
  frag=b''.join(raw.splitlines(keepends=True)[start-1:end])
  save(f'对照/灰机{r}.html',frag);save(f'对照/灰机{r}.json',meta)
  sources.append([i,r,who,link,url,sha(raw),start,end,sha(frag)])
  el=[(e.sourceline,e.text_content().strip())for e in p.xpath('.//p|.//h2|.//center') if norm(e.text_content())]
  def match(k,b,num,first,last,count,ann=False):
   sel=[(j,t)for j,t in el if first<=j<=last and j!=647]
   assert sel and len(dict(sel))==len(sel)
   x=norm(''.join(t for _,t in sel));d='附录'if ann else '分章'
   a=(V/'cloud'/b/k/d/f'{num:03d}.txt').read_bytes()
   y=norm(a.decode())
   if k=='2434':
    assert y[:25]==norm('上皇帝陛下琼州髦事折作者yanhansong002')
    y=y[25:]
   assert x==y and len(y)==count,(k,num,len(x),len(y),x==y)
   parts.append([k,d,num,r,sel[0][0],sel[-1][0],len(sel),count,sha(x.encode()),sha(a)])
  if i==517:
   assert '黑岛人' in dict(el)[515]
   for j,n in enumerate((43,39,37,31,184)):match('F19','019',j+1,468+j*7,474+j*7 if j<4 else 506,n)
   match('F20','019',1,517,530,284)
  if i==518:
   assert dict(el)[647]=='该这么写'
   match('S0829','074',1,465,559,1367)
   match('S0829','074',1,560,570,92,True)
   match('2434','056',4,572,639,1071)
   match('S0829','074',2,640,658,280,True)
  if i==1147:match('2745','022',1,471,483,728)
  if i==1130:match('2746','013/开工',1,454,462,911)
 table('pair-sources-187.csv','目录序号 修订 页首账号 原帖 快照 响应SHA256 起行 止行 片段SHA256',sources)
 table('pair-187.csv','编号 部分 顺序 修订 起行 止行 节点 归一字符 归一SHA256 现存分件SHA256',parts)
 print('187已对',len(sources),'页',len(parts),'件')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
