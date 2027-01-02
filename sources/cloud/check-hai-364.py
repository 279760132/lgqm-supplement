"""只读。python3 check-hai-364.py 私存根 补遗根"""
import csv,sys,hashlib,json,re,io
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
V,P=map(Path,sys.argv[1:3]);C=P/'sources/cloud'
building=__name__=='__assemble__'
D=Path('study364')if building else C
data=D/'raw'if building else V/'cloud/364'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,h,items):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(items)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-364.csv')
 if building:f.write_bytes(b)
 assert b==f.read_bytes()
B=V/'cloud/084/2557'
orig=(B/'02 整理正文.txt').read_bytes()
parts=rows(C/'hai-chapters-084.csv')
assert len(parts)==36 and [x['原题']for x in parts[2:4]]==['第三节','第五节']
segments=[(B/'分章'/('%03d.txt'%i)).read_bytes()for i in range(1,37)]
assert b''.join(segments)==orig and [sha(b)for b in segments]==[x['含分隔SHA256']for x in parts]
t=orig.decode().splitlines(keepends=True)
w=(B/'对照/旧页.txt').read_text().splitlines()
case={int(r['全稿行']):r for r in rows(C/'hai-case-084.csv')if r['全稿行']}
hits=[]
for q,n in [('高军',2),('齐军',52),('齐家',4),('齐大柱',None),('完璧书房',1),('完璧书坊',34)]:
 assert not n or sum(s.count(q)for s in t)==n and sum(s.count(q)for s in w)==n
 for i,s in enumerate(t,1):
  if q not in s:continue
  r=next(x for x in parts if int(x['整理首行'])<=i<=int(x['整理末实行']))
  key=lambda z:re.sub(r'[\W_]+','',z)
  matches=[j for j in range(int(r['Wiki首行']),int(r['Wiki末行'])+1)if key(s)==key(w[j-1])]
  assert len(matches)==1,(i,matches)
  wi=matches[0];old=w[wi-1]
  if i in case:assert int(case[i]['Wiki行'])==wi
  assert old.count(q)==s.count(q)
  pos=[str(m.start()+1)for m in re.finditer(q,s)]
  hits.append(['2557',q,i,wi,len(pos),'、'.join(pos),sha(s.rstrip('\n').encode()),r['来源'].split('#')[0]+'#L'+str(wi)])
assert all(q in t[762]and q in t[850] for q in ('齐家','齐大柱','海瑞','先祖','效命'))
assert '百户齐军'in t[762] and '沈炼对高军'in t[842] and '高军心里'in t[850]
assert '齐军'in t[1748]and '齐大柱'in t[1748]
emit('hai-spellings','编号 写法 全稿行 旧页行 该行次数 起位一基 行SHA256不含行尾 来源',hits)
rr=[]
for kind,loc in [('姓氏',[843,851]),('书铺',[837]),('合看',[837,843,851])]:
 a=t[:];undo=[];pos=[]
 for i in loc:
  x,y=('房','坊')if i==837 else ('高','齐')
  j=a[i-1].index('完璧书房')+3 if i==837 else a[i-1].index('高军')
  assert a[i-1][j]==x
  a[i-1]=a[i-1][:j]+y+a[i-1][j+1:];pos.append('%s行%s位%s试作%s'%(i,j+1,x,y));undo.append((i-1,j,x))
 trial=sha(''.join(a).encode())
 for i,j,x in undo:a[i]=a[i][:j]+x+a[i][j+1:]
 assert ''.join(a).encode()==orig
 rr.append(['2557',kind,'、'.join(pos),sha(orig),trial,sha(''.join(a).encode())])
emit('hai-trials','编号 范围 备校位置 084选本SHA256 试读SHA256 回退SHA256',rr)
logs=[]
for i in range(12):
 b=(data/f'查档/{i}.json').read_bytes();a=json.loads(b)
 assert not a['archived_snapshots']
 logs.append(['2557',i,a['url'],'本次未返回快照',sha(b)])
assert len({r[2]for r in logs})==12 and [r[2]for r in logs[:3]]==[r['旧录链接']for r in rows(C/'hai-leads-084.csv')[6:]]
emit('receipts','编号 档号 入口 结果 回执SHA256',logs)
print('海述祖，36件，异写及同篇证据',len(hits),'行，三份备校回退，12条回执')
