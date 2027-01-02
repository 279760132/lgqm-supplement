"""依次传入私库及公库，核对缺章边界、回忆段说话人和历史查档回执。"""
import hashlib,csv,json,sys,re,io,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
V,P=map(Path,sys.argv[1:]);C=P/'sources/cloud'
build=__name__=='__assemble__'
D=Path('study378') if build else C
base=D/'raw'if build else V/'cloud/378'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-378.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
root=next((V/'library').glob('*/分书/S0164 *'))
refs=[r for r in read(P/'sources/collection-8-parts.csv') if r['编号']=='S0164']
rr=[];texts=[];pp={}
for r in refs:
 t=r['分区'];i=int(r['顺序'])
 b=next((root/('分件' if t=='正文' else '附录')).glob(f'{i:03} *.txt')).read_bytes()
 assert sha(b)==r['分件 SHA-256']
 if t=='正文':
  assert i==len(texts)+1
  texts.append(b);pp[i]=r
 rr.append(['S0164',t,i,r['发文号'],r['日期'],sha(b),r['阅读地址']])
book=b'\n'.join(texts)
assert len(texts)==31 and len(rr)==40 and book==(root/'02 校读正文.txt').read_bytes() and sha(book)=='043adb099dbd3a860e35073a6902963e24ac40862765e9deafd777ccf4de2f24'
emit('ezoparts','编号 分区 顺序 发文号 日期 SHA256 来源',rr)
rr=[]
for i,n,why in [(24,37,'货物线索'),(24,59,'掌柜处境'),(25,85,'担心私吞货物败露'),(25,91,'追问'),(25,93,'过渡'),(26,1,'回忆前日，张朝阳来访'),(26,3,'程东迎客'),(26,5,'传递消息，疑为张朝阳'),(26,7,'程东惊问'),(26,9,'主人让座'),(26,11,'张朝阳坐下回答'),(26,13,'主人倒水，疑为程东'),(26,15,'客人喝水'),(26,67,'回到讯问现场'),(26,69,'请托供述'),(28,69,'询问花钱选地')]:
 s=texts[i-1].decode().splitlines()[n-1]
 j=book.index(texts[i-1]);pos=book[:j].count(b'\n')+n
 assert s and book.decode().splitlines()[pos-1]==s
 rr.append(['S0164',pp[i]['发文号'],i,n,pos,why,sha(s.encode()),pp[i]['阅读地址']])
 if build:print(i,n,s[:28])
emit('ezoscenes','编号 发文号 分件 分行 合行 校读依据 行SHA256 来源',rr)
rr=[]
for v,ed in [('传信',[5]),('倒水',[13]),('两处',[5,13])]:
 lines=texts[25].decode().splitlines(True);note=[]
 for n in ed:
  a,b={5:('程东','张朝阳'),13:('刘疙瘩','程东')}[n]
  s=lines[n-1];note.append(f'{n}行第{s.index(a)+1}字起{a}试作{b}')
  lines[n-1]=s.replace(a,b,1)
 piece=''.join(lines).encode();trial=b'\n'.join(texts[:25]+[piece]+texts[26:])
 f=base/'试校'/(v+'.txt')
 if build:f.parent.mkdir(exist_ok=True);f.write_bytes(piece)
 assert f.read_bytes()==piece
 rr.append(['S0164','532510270',v,'，'.join(note),sha(texts[25]),sha(piece),sha(trial),'仅供对读，存本未改'])
emit('ezotrials','编号 发文号 对读 试校位置 原分件SHA256 试校分件SHA256 试合本SHA256 处理',rr)
rr=[]
for i,(k,u,d) in enumerate(json.loads((base/'entries.json').read_text())):
 b=(base/'查档'/f'{i}.json').read_bytes();o=json.loads(b)
 assert o['url']=='https://lgqmonline.top/'+u and o['timestamp']==d
 t=o['archived_snapshots'].get('closest',{}).get('timestamp','')
 if i==4:assert any(t==x['存页时间'] and o['url']==x['查档地址'] for x in read(C/'revisits-343.csv'))
 else:assert not t
 rr.append([k,i,o['url'],d,t,'343已核旧页' if t else '未返回快照',sha(b)])
emit('receipts','编号 回执号 查档地址 目标日期 快照时间 结果 回执SHA256',rr)
print('378核验通过')
