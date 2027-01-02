"""依次传入私库及公库，核查贴吧旧入口和三部缺稿。"""
import hashlib,csv,json,sys,re,io,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
V,P=map(Path,sys.argv[1:]);C=P/'sources/cloud'
build=__name__=='__assemble__'
D=Path('study384') if build else C
base=D/'raw'if build else V/'cloud/384'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-384.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
catalog={r['编号']:r for r in read(C/'missing.csv')}
data={};loc=[]
for k,p in [('2192',next(V.glob('library/*续校/*/2192 */02*'))),('2106',next(V.glob('cloud/105/2106/02*'))),('2619',next(V.glob('cloud/091/2619/02*')))]:
 b=p.read_bytes()
 if build:print(k,sha(b))
 assert sha(b)==catalog[k]['存本SHA256']
 data[k]=b.decode().splitlines()
 if k=='2192':continue
 tag='105'if k=='2106'else '091'
 pieces=[r for r in read(C/f'chapters-{tag}.csv')if r['编号']==k]
 t=b''
 for r in pieces:
  f=p.parent/f"分章/{int(r['顺序']):03d}.txt"
  piece=f.read_bytes()
  assert sha(piece)==r['SHA256']
  t+=piece
 assert t==b
for k,labels in [('2192',{55:'物资双星',201:'引语双星',323:'出身双星',605:'权力双星',745:'第七章实收末行'}),('2106',{21:'下院墙，误删前',23:'成年返乡，误删后',95:'第二章实收末行'}),('2619',{725:'仅存开引及一字',1155:'缺段说明',1159:'首句只见后半，开头未复原'})]:
 for line,note in labels.items():
  s=data[k][line-1];assert s
  if '双星'in note:assert '**'in s
  loc.append([k,line,note,len(s),sha(s.encode()),catalog[k]['来源']])
emit('gaps','编号 选本行 断点及疑点 行长 行SHA256 来源',loc)
rr=[];ed=[]
s=data['2619'];t=list(s)
for i,a in enumerate(s,1):
 for m in re.finditer('[骠镖骤]骑兵|大吃了一凉',a):
  w=m[0];q={'镖骑兵':'骠骑兵','骤骑兵':'骠骑兵','大吃了一凉':'大吃了一惊'}.get(w)
  rr.append(['2619',i,m.start()+1,w,q or '',('成语惯用写法，仅备校'if w.endswith('凉')else '与同营同套制服称谓互校')if q else '原称谓不变',sha(a.encode()),catalog['2619']['来源']])
  if q:
   t[i-1]=t[i-1].replace(w,q);ed.append(i)
assert len(rr)==13 and ed==[1147,1159,1161,1163]
emit('hussars','编号 选本行 起位 原字 试校 依据 原行SHA256 来源',rr)
rr=[]
for r in pieces[13:15]:
 i=int(r['顺序']);l=int(r['起行'])-1;h=int(r['止行'])
 old=(p.parent/f'分章/{i:03d}.txt').read_bytes()
 assert old.decode().splitlines()==s[l:h]
 b=('\n'.join(t[l:h])+('\n'if old.endswith(b'\n')else'')).encode()
 f=base/'试校'/f'{i:03d}.txt'
 if build:f.parent.mkdir(exist_ok=True);f.write_bytes(b)
 assert f.read_bytes()==b
 rr.append(['2619',i,l+1,h,sha(old),sha(b),r['来源']])
emit('hussars-trials','编号 分件 起行 止行 原分件SHA256 对读件SHA256 来源',rr)
rr=[]
for i,(k,u,d) in enumerate(json.loads((base/'entries.json').read_text())):
 b=(base/'查档'/f'{i}.json').read_bytes();o=json.loads(b)
 assert o['url']=='https://tieba.baidu.com/p/'+u and o['timestamp']==d and not o['archived_snapshots']
 rr.append([k,i,o['url'],d,'未返回快照',sha(b)])
emit('receipts','编号 回执号 查档地址 目标日期 结果 回执SHA256',rr)
rr=[]
for k,q,hits in json.loads((base/'search.json').read_text()):
 rr.append([k,q,len(hits),'无同篇命中'if not hits else '词语分处不同段落，非本篇','GitHub默认分支，每式最多20条，排除本项目账号'])
emit('search','编号 检索式 条数 结果 范围',rr)
print('384 三部缺口和兵种异字核合')
