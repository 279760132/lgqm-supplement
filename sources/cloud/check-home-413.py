"""传补遗根、私存根、原书库。可选第四参数为暂存的分书目录。"""
from pathlib import Path
import sys,unicodedata,re,hashlib,csv,subprocess
from difflib import SequenceMatcher
from urllib.parse import unquote,urlsplit
if not __debug__:raise SystemExit('请启用断言')
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def size(t):return len(''.join(t.split()))
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def make(p,v,o,d=None,save=False):
 c=p/'sources/cloud';folder=d or v/'cloud/413/2360'
 table={x['编号']:x for x in rows(c/'catalog.csv')};src=table['2360']['来源']
 ref,path=unquote(urlsplit(src).path).split('/blob/')[1].split('/',1)
 assert ref=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
 data=subprocess.check_output(['git','-C',o,'show',ref+':'+path])
 w=data.decode().splitlines()
 assert '33411'in w[7] and '9715'in w[7] and '未完结'in w[25]
 old,=(v/'library').glob('*续校/未完*/*2360*/02 正文.txt')
 b=old.read_bytes();assert sha(b)==table['2360']['存本SHA256']=='cd5b3865666ab3f80a7e9357edd3a0411920fd7e2ba3cf413fc15c3499981933'
 s=b.decode().splitlines(True)
 assert len(s)==115 and size(b.decode())==10168
 def check(name,body):
  x=folder/name
  if save and d:x.write_bytes(body)
  assert x.read_bytes()==body
 check('00 存本.txt',data);check('02 整理正文.txt',b)
 read={k:(c/f'text/{k}/manuscript.txt').read_text()for k in ('2230','2247')}
 for k,z in read.items():assert sha(z)==table[k]['存本SHA256']
 a=read['2247'].splitlines();g=read['2230'].splitlines()
 assert '五点不到'in s[58] and '七点不到'in a[58] and '正午左右'in s[60] and '十点半'in a[60]
 assert '李洋'in s[64]and '周伟森'in a[64]and '纯风力'in s[58]and '登瀛洲'in a[58]
 assert norm(s[92]).replace('龙飞','周伟森')==norm(a[92])and '港口偶遇' in a[104]
 assert all(norm(s[x])==norm(g[x-94])for x in range(96,114,2))
 assert norm(s[114]).replace('占城国','')==norm(g[20]).replace('去暹罗','')
 ch=[];variants=[];parts=[]
 for j,(i,l,x,y,k,m,n) in enumerate([(1,28,33,65,'2247',3,27),(29,56,66,98,'2247',31,55),(57,94,99,141,'2247',59,93),(95,115,142,166,'2230',3,21)],1):
  seg=''.join(s[i-1:l]);title=s[i-1].strip();parts.append(seg)
  check(f'分章/{j:03}.txt',seg.encode())
  assert title in w[x-1]
  ch.append(dict(编号='2360',顺序=j,分件名=title,起行=i,止行=l,非空白字符=size(seg),SHA256=sha(seg),来源=src+f'#L{x}-L{y}'))
  u=norm(''.join(s[i:l]));v2=norm(''.join(read[k].splitlines()[m-1:n]))
  diff=SequenceMatcher(None,u,v2,autojunk=False);hits=[q for q in diff.get_matching_blocks()if q.size>=15]
  best=max(hits,key=lambda z:z.size)
  variants.append(dict(编号='2360',选段=title,正文行=f'{i+2}–{l if l%2 else l-1}',参照=k,参照行=f'{m}–{n}',原归一字数=len(u),参照归一字数=len(v2),连续十五字以上片段数=len(hits),分块同文合计=sum(q.size for q in hits),最长=best.size,原起位=1+best.a,参照起位=1+best.b,原归一SHA256=sha(u),参照归一SHA256=sha(v2)))
 assert ''.join(parts).encode()==b and len(list((folder/'分章').glob('*.txt')))==4
 assert sum(x['原归一字数']for x in variants[:3])==7333 and variants[3]['原归一字数']==1987
 return ch,variants
if __name__=='__main__':
 for k,r in zip(['chapters','home-overlap'],make(*map(Path,sys.argv[1:]))):
  assert rows(Path(__file__).with_name(k+'-413.csv'))==[dict(zip(x,map(str,x.values())))for x in r]
 print('2360 四题分章和原件、2230前传及2247三题核合')
