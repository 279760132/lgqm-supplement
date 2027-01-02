"""将两稿回退至013、026选本，并核北朝原帖同一整行。"""
from pathlib import Path
import csv,hashlib,sys,subprocess,io,gzip,json,re
if not __debug__:raise SystemExit('请启用断言')
rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(x):return hashlib.sha256(x).hexdigest()
def read(d):return list(csv.DictReader(io.StringIO(d.read_text(encoding='utf-8-sig'))))
def size(b):return len(''.join(b.decode().split()))
def prior(v,k):return v/('cloud/013/开工/2079/整理正文.txt' if k=='2079'else 'cloud/026/2820/02 整理正文.txt')
def restore(v,north,k,raw=None):
 b=prior(v,k).read_bytes();texts=b.decode().splitlines(True)
 rows=[];t='590362' if k=='2079'else '602242'
 lines=subprocess.check_output(['git','-C',north,'show',rev+':content/beichao/'+t+'.md']).decode().splitlines()
 for i,j,pid,u in ([(283,1102,6935160,93410),(457,2382,7036125,93410)]if k=='2079' else [(59,72,7228655,99212)]):
  age=' 2016年4月16日 (六) 22:20 (CST)' if i==457 else ''
  old='无法不甜（讨论）'+age;new='~~~~' if age else '~~~';a=texts[i-1]
  assert a.count(old)==1
  y=a.replace(old,new);assert y.rstrip('\n')==lines[j-1]
  if raw:
   x=next(w for w in raw[t] if w['pid']==pid)
   assert x['uid']==u and lines[j-1] in x['content']
  rows.append([k,str(i),str(a.index(old)+1),old,new,t,str(pid),str(u),str(j),sha(a.encode()),sha(y.encode()),f'https://github.com/lzjluzijie/beichao/blob/{rev}/content/beichao/{t}.md#L{j}'])
  texts[i-1]=y
 if k=='2079':
  assert '2015-6-6 13:48 编辑'in lines[2363]and '13:38:33'in lines[2685]
  assert lines[2383]==texts[458].strip()and lines[2687].replace('上帆船走水路去','')==lines[2383]
  if raw:
   post=raw[t][174];assert post['pid']==7036125 and '13:48 编辑'in post['content']
   assert raw[t][194]['pid']==7037269 and lines[2687]in raw[t][194]['content']
 return rows,''.join(texts).encode()
def verify(c,v,north,raw):
 delta=read(c/'signs-316.csv')
 assert len(delta)==3
 rawmap={}
 if raw:
  for row in gzip.open(raw):
   if b'7036125'in row or b'7228655'in row:
    ob=json.loads(row);t=str(ob['tid'])
    if t in ['590362','602242']:rawmap[t]=ob['posts']
  assert len(rawmap)==2
 for k in ['2079','2820']:
  a=prior(v,k).read_bytes();rs,b=restore(v,north,k,rawmap)
  assert rs==[list(q.values())for q in delta if q['编号']==k]
  row,=[z for z in read(c/'editions-316.csv')if z['编号']==k]
  assert sha(a)==row['基线SHA256'] and sha(b)==row['整理SHA256']
  assert b==(c/'text'/k/'manuscript.txt').read_bytes() and b==b''.join(x.read_bytes()for x in sorted((c/'text'/k/'chapters').glob('*.txt')))
  assert '无法不甜（讨论）'not in b.decode()
  print(k,size(a),size(b),len(rs),'整行及分件核合')
if __name__=='__main__':
 verify(Path(__file__).resolve().parent,Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]if len(sys.argv)>3 else None)
