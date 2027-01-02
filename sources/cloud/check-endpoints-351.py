"""第351批。传入私存根、公库根，可选加作者库。只读，不联网。"""
from pathlib import Path
import csv,sys,re,json,hashlib,io,subprocess
if not __debug__:raise SystemExit('须启用断言')
v,p=map(Path,sys.argv[1:3]);c=p/'sources/cloud'
build=__name__=='__assemble__'
folder=Path('study351') if build else c
base=folder/'raw' if build else v/'cloud/351'
def rows(f):return list(csv.DictReader((c/f).open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=folder/(name+'-351.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
cat={x['编号']:x for x in rows('catalog.csv')}
orig=rows('floor-index-265.csv')
d=v/'cloud/200/S0005'
first=d/'附录/001.txt'
assert sha(first.read_bytes())==rows('annex-200.csv')[0]['SHA256']
ls=first.read_text().splitlines()
receipt=[];checkpoints=[]
for i,(k,t,pg)in enumerate([('S0005',20853,j)for j in range(2,10)]+[('S0121-1',20261,j)for j in [2,3]]+[('S0033',21021,532654084),('S0121-1',20261,532622417),('S0121-2',20770,532625353)]):
 b=(base/f'查档/{i}.json').read_bytes()
 u='https://lgqmonline.top/'+(f'thread-{t}-{pg}-1.html' if i<10 else f'forum.php?mod=redirect&goto=findpost&ptid={t}&pid={pg}')
 a=json.loads(b);assert a['url']==u and a['archived_snapshots']=={}
 if i<10:
  old=rows('quota-pages-344.csv')[i] if i<8 else rows('receipts-348.csv')[pg-1]
  x=old.get('查档入口',old.get('地址'))
  assert x.endswith(f'&tid={t}&page={pg}')
 else:
  old=rows('lushun-positions-115.csv')[32] if i==10 else rows('newyear-series-348.csv')[i-8]
  x=old.get('原定位',old.get('来源'));assert x.endswith(str(pg))
 receipt.append([k,t,i,'页码' if i<10 else '发文号',pg,u,sha(b),'本次未返回快照',x])
emit('receipts','编号 主题号 回执号 定位方式 定位值 新查入口 回执SHA256 结果 对照入口',receipt)
for j,r in enumerate(orig,1):
 assert int(r['章次'])==j
 f=r['旧帖楼号']
 if j>1 and f:assert ls[int(r['作者更新表行'])-1].startswith(f+'楼更新')
 pg=(int(f)-1)//30+1 if f else ''
 if j==33:assert orig[j-2]['旧帖楼号']=='140' and orig[j]['旧帖楼号']=='149'
 checkpoints.append(['S0005',j,f,r['发文号'],pg,('已存' if j<=6 else '同楼列两章，需核发文' if j in [12,13] else '按相邻楼号先查第5页，楼号不定' if j==33 else '仅题头进度' if not f else '未得原文'),r['来源']])
assert len(orig)==42 and sum(bool(r[2])for r in checkpoints)==38
emit('chapter-pages','编号 章次 旧楼号 已核发文号 每页30帖推算页 核对 依据',checkpoints)
result=[]
for k,n,variant,start,end in [('S0005',200,'主线',1,6),('S0005-301',344,'番外下篇',1,1),('S0033',115,'线上版',1,57),('S0033',115,'重构版',45,64)]:
 d=v/f'cloud/{n}'/k
 if variant=='重构版':d=d/'重构版'
 ch=[r for r in rows(f'chapters-{n}.csv') if r['编号']==k] if k!='S0033' else [r for r in rows('lushun-chapters-115.csv') if r['分支']==variant]
 assert len(ch)==end-start+1
 bundle=b''
 for j,r in enumerate(ch,start):
  b=(d/f'分章/{j:03}.txt').read_bytes()
  assert sha(b)==r.get('逐件SHA256',r.get('SHA256'))
  bundle+=b
 assert bundle==(d/'02 整理正文.txt').read_bytes()
 if variant!='重构版':assert sha(bundle)==cat[k]['存本SHA256']
 result.append([k,variant,start,end,len(ch),len(''.join(bundle.decode().split())),sha(bundle),ch[-1]['来源']])
emit('branches','编号 分支 起件 末件 总件 非空白字符 合卷SHA256 末件来源',result)
if len(sys.argv)>3:
 rev='e85b5ff40ed8fd6ae999b881cda35a537f91e742'
 def file(f):return subprocess.check_output(['git','-C',sys.argv[3],'show',rev+':'+f])
 from urllib.parse import quote
 u='https://github.com/gao-cai-sheng/lushunkou-writing/blob/'+rev+'/'
 marks=[]
 for f,segments in [('00_项目总览/handoff_50章之后.md',[(4,'第65章《保结》起'),(158,'第65章建议标题')]),('04_设定与游戏设计/旅顺口游戏设定文档.md',[(8609,'48.7 结局文本'),(8611,'结局一：辽东霸主'),(8614,'结局二：藩镇割据'),(8617,'结局三：孤岛坚守')])]:
  b=file(f);arr=b.decode().splitlines()
  for j,term in segments:
   assert term in arr[j-1]
   marks.append(['S0033',term,j,sha(arr[j-1].encode()),sha(b),u+quote(f)+f'#L{j}'])
 emit('source-notes','编号 题注 行号 行SHA256 文件SHA256 来源',marks)
print('已核13个入口、42章定位、四组84件。')
