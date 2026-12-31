"""091 骑兵两稿定位、祭文旁证。仅核对本地档案。"""
import csv,hashlib,re,subprocess,sys
from pathlib import Path
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
O='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
A,B='2619','2837'
titles={A:'玻璃剑',B:'银色骷髅头——骠骑兵的荣耀','2086':'中元大祭众生相','2475':'明末对琼山大祭的文字记录'}
def read(repo,rev,path):
 return subprocess.check_output(['git','-C',repo,'show',rev+':'+path]).decode().splitlines()
def raw(ls):return ('\n'.join(ls)+'\n').encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def norm(s):return ''.join(c for c in s if c.isalnum()).casefold()
def track(w):
 a,b=w[A],w[B]
 assert len(a)==1595 and len(b)==72
 pos=[i for i in range(36,1569)if i!=534 and not 991<=i<=1069 and a[i-1].strip()]
 assert len(pos)==726
 mapping={A:dict(enumerate(pos)),B:{}}
 mapping[A]={2*i+1:v for i,v in enumerate(pos)}
 mapping[B]={1:27,**{i:i+26 for i in range(3,24,2)},25:52}
 d=mapping[A]
 assert [d[i] for i in [725,941,955,1157,1161,1173,1175,1177,1419]]==[762,978,1070,1272,1276,1288,1290,1292,1536]
 assert a[1287][78:97]==a[1289][:19] and a[1287][98:202]==a[1289][20:124]
 assert '大氅' in a[1289] and all('大氅' in a[i-1]for i in [475,1170,1294])
 assert '100%' in a[1291] and 'thumb' not in a[1291] and 'thumb' in a[533]
 assert '3544534851' in a[10] and '3864135044' in b[10] and '未完结' in b[15]
 assert '谢绝催更' in b[51] and b[48].endswith('，') and '更新完' in a[1535]
 assert a[1372].count('“')-a[1372].count('”')==a[1376].count('”')-a[1376].count('“')==1
 result=[]
 def emit(k,seq,i,j,x,y,loc,target,note):
  z=w[k][i-1:j]
  result.append([k,seq,i,j,x,y,loc,target,sha(raw(z)),note])
 for k in [A,B]:
  d=mapping[k]
  for i,j in ([(1,939),(941,941),(943,953),(955,1171),(1173,1173),(1175,1175),(1177,1177),(1179,1417),(1419,1419),(1421,1451)] if k==A else [(1,1),(3,23),(25,25)]):
   n=i
   while n<=j:
    e=n
    while e+2<=j and d[e+2]==d[e]+2 and d[e+2] not in (762,978,1272,1276,1373,1377) and d[e] not in (762,978,1272,1276,1373,1377):e+=2
    if k==A:
     def offset(x):return x-2*(x>941)-4*(x>1177)-2*(x>1419)
     dest=f'{offset(n)}–{offset(e)}'
     label={941:'附录6',1177:'附录1',1419:'附录2'}.get(n,'选本')
     desc={725:'开引后残字，仍缺',941:'作者征询',1157:'明记缺段',1161:'残收，勿补',1173:'仅取前78字，双行另见附录3',1175:'全行接前，双行另见附录3',1177:'图二缩放参数，存占位',1419:'作者更新说明',1257:'跨节发言起',1261:'跨节发言止'}.get(n,'沿用028，含既有标点校订')
     if n in (1173,1175):dest='1171'
    else:
     label={1:'附录1',25:'附录2'}.get(n,'选本')
     dest='1–21'
     desc={1:'镇楼图说',25:'作者声明'}.get(n,'首尾残段')
    emit(k,label,d[n],d[e],n,e,'正文' if label=='选本' else '附录',dest if label=='选本'else '1',desc)
    n=e+2
 emit(A,'附录4',1571,1590,'','','附录','1–21','承接028附录001')
 emit(A,'附录5',534,534,'','','附录','1','补入图一原图说，不含图')
 return mapping,result
def check_private(p,w,mp):
 old={A:(p/'028'/A/'02 整理正文.txt').read_bytes(),B:next((p.parent/'library').glob('*续校/未完或缺文/2837 */02*txt')).read_bytes()}
 assert sha(old[A])=='fd3ee0ef2d36910354bbc76a25b57184e5b8b4133f63c56697fd2d78cd6091e4'
 assert sha(old[B])=='029555bb0abbf6ac0d39a349826de56ed0932fb66b2e7afbd69c536767914059'
 for k in [A,B]:
  lines=old[k].decode().splitlines()
  assert list(mp[k])==[i for i,v in enumerate(lines,1) if v]
  for i,j in mp[k].items():
   if (k,i) not in [(A,1177),(B,1)]:assert norm(lines[i-1])==norm(w[k][j-1])
  if k==A:
   seq=[lines[1172][:78]+lines[1174] if i==1173 else s for i,s in enumerate(lines,1) if i not in (941,942,1174,1175,1176,1177,1419,1420)]
   side=[raw([lines[1176]]),raw([lines[1418]]),raw(lines[1172:1175]),(p/'028'/A/'附录/001.txt').read_bytes(),raw([w[A][533].split("'''")[1]]),raw([lines[940]])]
   assert sha(raw(seq))=='df71ccf54cc343ff573e34f9ab56206203822a5072c9721fd053ce1e7bc7251d'
  else:
   seq=lines[2:23];side=[raw(lines[:1]),raw(lines[-1:])]
   assert sha(raw(seq))=='32e5daeacc04574f2a488b085bca89d8a38ef76fd053f1d4c59084d71ac7172a'
  d=p/'091'/k
  if d.exists():
   assert raw(seq)==(d/'02 整理正文.txt').read_bytes()==b''.join(f.read_bytes()for f in sorted(d.glob('分章/*.txt')))
   assert side==[f.read_bytes()for f in sorted(d.glob('附录/*.txt'))]
   print(k,'091分件回读通过')
  else:print(k,'仅据旧稿重算，未回读091分件')
 assert (p/'022/2086/02 整理正文.txt').read_text().splitlines()[6]==w['2086'][29]
def sources(root):
 return {k:read(root,W,'data/wikitext/'+v+'.txt')for k,v in titles.items()}
def check(root,north,mirror=None,private=None):
 w=sources(root);mp,result=track(w)
 with Path(__file__).with_name('riders-091.csv').open(encoding='utf-8-sig',newline='')as f:
  assert list(csv.reader(f))[1:]==[list(map(str,r))for r in result]
 for repo,rev,fmt,spots in [(north,N,'content/beichao/{}.md',[1726,1712,1144,1146,742,744]),(mirror,M,'content/9025/{}.md',[1724,1710,928,930,526,528])]:
  if repo is None:continue
  x=read(repo,rev,fmt.format(613300));y=read(repo,rev,fmt.format(652460))
  assert '3544534851'in x[spots[0]-1] and '3864135044'in x[spots[1]-1]
  for k,j in zip(titles,spots[2:]):assert titles[k] in y[j-1]
 assert '3666941'in w['2086'][8] and '暂缺' in w['2086'][29] and '3661927'in w['2475'][8]
 for chap,j,phrase in [(107,80,'法会'),(107,150,'吴石芒'),(108,8,'慰灵'),(108,14,'刘牧州')]:
  assert phrase in read(root,O,f'content/0004/{chap:04d}.md')[j-1]
 print('原页、旁证与分段表通过',len(result),'行')
 if private:check_private(private/'cloud',w,mp)
if __name__=='__main__':
 if len(sys.argv) not in (3,4,5) or not __debug__:raise SystemExit('python3 check-riders-091.py 原书库 北朝 [同源镜像 [私存库]]')
 check(*map(Path,sys.argv[1:]))
