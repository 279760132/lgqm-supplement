"""第420批。补遗根、私库根。核第五辑原稿、目录、公开九件、六份回执和三个站点。"""
import csv,sys,hashlib,io,json
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
P,V=map(Path,sys.argv[1:]);C=P/'sources/cloud';K='S0484'
build=__name__=='__assemble__'
D=Path('study420')if build else C
root=D if build else V/'cloud/420'
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,h,rs):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rs)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-420.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes(),name
d=V/'cloud/018'/K;t=C/'text'/K
src=[x for x in read(P/'sources/collection-5-parts.csv')if x['编号']==K]
assert len(src)==11
ch=[x for x in read(C/'chapters-018.csv')if x['编号']==K]
a=(d/'00 存本.txt').read_bytes();b=(t/'manuscript.txt').read_bytes()
assert b==(d/'02 整理正文.txt').read_bytes()
a1=a.decode().splitlines(True);b1=b.decode().splitlines(True)
assert [i+1 for i,(x,y)in enumerate(zip(a1,b1))if x!=y]==[21]
assert a1[20].replace('：”','：“',1)==b1[20]
toc=(d/'附录/001.txt').read_text().splitlines()
plan=(d/'附录/002.txt').read_text().splitlines()
assert len(toc)==25 and '两个单章的番外篇'in plan[10]
table=[];chap=[];arch=[]
for x in src:
 i=int(x['顺序']);item=f'{i:03}.txt'
 if x['分区']=='正文':
  r=ch[i-1];u=int(r['起行']);w=int(r['止行']);l=7+i*2
  orig=''.join(a1[u-1:w]).rstrip('\n')+'\n';z=orig.encode()
  raw=(t/'chapters'/item).read_bytes()
  assert raw==(d/'分章'/item).read_bytes()==''.join(b1[u-1:w]).encode()
  assert raw.decode().splitlines()[0]==toc[l-1]==x['分件名']
  assert raw.rstrip(b'\n')==(z if i!=1 else z.decode().replace('：”','：“',1).encode()).rstrip(b'\n')
  arch.append(z);chap.append(raw)
  why=['校第21行开引、章间多一换行','章间多一换行','原字节相同'][0 if i==1 else 1 if i<8 else 2]
  title=toc[l-1]
 else:
  z=(d/'附录'/item).read_bytes();raw=b'';l='';title=x['分件名']
  why=['原目录至番外篇一','感言第11行预告两篇','番外原字节相同'][i-1]
  if i==3:
   raw=(t/'bonus/001.txt').read_bytes();assert raw==z;l=25;title=toc[-1];assert title==raw.decode().splitlines()[0]
 assert sha(z)==x['分件 SHA-256']
 table.append([K,x['分区'],i,title,x['发文号'],x['日期'],l,x['非空白字符'],sha(z),sha(raw)if raw else'',why,x['阅读地址']])
assert b''.join(chap)==b and b'\n'.join(arch)==a
assert b+b'\n'+(t/'bonus/001.txt').read_bytes()==(d/'03 含番外.txt').read_bytes()
emit('intern','编号 分区 顺序 实题 发文号 日期 作者目录行 字数 第五辑SHA256 对应公件SHA256 说明 来源',table)
rr=[]
for i in range(6):
 f=root/'query'/f'{i}.json';x=json.loads(f.read_text())
 assert '7510' in x['url'] and x['archived_snapshots']=={} and not x.get('error')
 rr.append([K,i,x['url'],'未返回快照',sha(f.read_bytes())])
assert len(set(x[2]for x in rr))==6
emit('receipts','编号 记录 查档地址 结果 回执SHA256',rr)
rr=[]
for f in sorted((root/'sites').glob('*.json')):
 x=json.loads(f.read_text());u=x['url']
 if 'lgqmonline.top'in u:
  assert x['sha256']==next(r['响应SHA256']for r in read(C/'access-395.csv')if r['地址']==u)
  assert 'User-agent: GPTBot\nDisallow: /'in x['rules']
  action='与395响应摘要相同，未取原帖'
 else:action='规则页不可用，未取正文'
 rr.append([u,x['time'],x['status'],action,x['sha256']])
assert [r[2]for r in rr]==[503,403,200]
emit('access','地址 时间 HTTP 操作 响应SHA256',rr)
print('420，第五辑十一件与公库九件已逐件核合，另有六份查档和三个站点记录')
