"""用法：补遗根、存本根、lispc/lgqm 的本地库。另可传初稿目录。"""
from pathlib import Path
import csv,subprocess,sys,hashlib
if not __debug__:raise SystemExit('请启用断言')
A='c75901989aaa82d807984ab61b1b183026bb99cc'
B='8225d22b101a4000449da64185e917b68d050642'
H='ced18858d8ef3a1390ea4ebb9053b775ff23b9c4'
F='notes/10-冬夜人声（小说）.md'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def size(t):return len(''.join(t.split()))
def source(r,*a):return subprocess.check_output(['git','-C',r,*a])
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def get(p,v,r,save=None):
 c=p/'sources/cloud';f=c/'text/S0728'
 assert source(r,'rev-list',H,'--',F).decode().splitlines()==[B,A]
 assert len(source(r,'rev-list',H).splitlines())==7
 old,edit,new=[source(r,'show',h+':'+F)for h in (A,B,H)]
 assert edit==new and old!=edit
 assert (save or v/'cloud/409/S0728').joinpath('初刊.md').read_bytes()==old
 def convert(b):
  ls=b.decode().splitlines();assert len(ls)==132 and ls[-1]=='（完）'
  assert [i for i,l in enumerate(ls,1)if l.startswith('## ')]==[6,30,54,90,114]
  return [x.removeprefix('## ').replace('*','')for x in ls[5:]]
 x,y=convert(old),convert(new)
 form=lambda z:'\n'.join(z)+'\n'
 assert sha(form(x))=='6c1c32f58feb857b7e5d5025236dff5234b9a62a22d0d04e4fc5999fba6b71ab'
 assert form(y).encode()==(f/'manuscript.txt').read_bytes()==b''.join((f/f'chapters/{i:03}.txt').read_bytes()for i in range(1,6))
 assert [size(form(z)) for z in [x,y]]==[2937,2972]
 assert [i for i,(a,b)in enumerate(zip(x,y),6)if a!=b]==[16,26,118,124,130]
 assert old.splitlines()[:5]==new.splitlines()[:5]
 assert new.splitlines()[:4]==(v/'cloud/038/S0728/附录/001.txt').read_bytes().splitlines()
 where='https://github.com/lispc/lgqm/blob/'
 res=[]
 for i,note in [(16,'槽两端接线改为抽头试验，补八对金属片的限制'),(26,'柯林改为雷恩'),(118,'小符由夜班改早班'),(124,'今晚改今天，北边改西边'),(130,'琼州夜景改晨景，温暖改温润')]:
  j=i-6
  res.append(dict(编号='S0728',节次=1 if i<30 else 5,源行=i,公库行=i-5,作者仓修订=note,初稿行SHA256=sha(x[j]),修订行SHA256=sha(y[j]),初稿=where+A+'/'+F+'#L'+str(i),修订=where+B+'/'+F+'#L'+str(i)))
  x[j]=y[j]
 assert x==y
 return res,[dict(编号='S0728',版本=n,提交=h,原件SHA256=sha(b),五节SHA256=sha(form(convert(b))),五节字数=size(form(convert(b))),来源=where+h+'/'+F) for n,h,b in [('初刊',A,old),('修订',B,edit),('复核',H,new)]]
if __name__=='__main__':
 for name,rs in zip(['night','night-files'],get(*map(Path,sys.argv[1:]))):
  assert rows(Path(__file__).with_name(name+'-409.csv'))==[dict(zip(r,map(str,r.values())))for r in rs]
 print('冬夜人声初稿2937字，五处修订后五节2972字与公库逐字节一致')
