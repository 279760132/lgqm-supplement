"""只读核验2053及同署作品的出处和公示记录。"""
from pathlib import Path
import csv,hashlib,subprocess,sys
from urllib.parse import quote
from difflib import SequenceMatcher
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
P='c178488b4d3cd540d4abe05175f17582ef55961e'
R='adbc76d107bd99062c095ca3a38c1b2ce1a473f5'
E='8ae205e538472104a5d99fe2fe2b1d148d0b425d'
C='sources/cloud/'
def get(repo,*args):return subprocess.check_output(['git','-C',repo,*args])
def lines(repo,rev,name):return get(repo,'show',rev+':'+name).decode('utf-8-sig').splitlines()
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return ''.join(x for x in t if x.isalnum()).casefold()
def evidence(book,north,pub):
 out=[]
 def add(k,label,note,repo,rev,name,i,j):
  ls=lines(repo,rev,name)
  assert 1<=i<=j<=len(ls)
  data='\n'.join(ls[i-1:j])+'\n'
  site={book:'lzjluzijie/lgqm',north:'lzjluzijie/beichao',pub:'279760132/lgqm-supplement'}[repo]
  out.append([k,label,note,sha(data.encode()),f'https://github.com/{site}/blob/{rev}/{quote(name)}#L{i}-L{j}'])
  return data
 def wiki(k,title,i,j,note):return add(k,title,note,book,W,'data/wikitext/'+title+'.txt',i,j)
 title='【明】乙亥粤海髡变纪略'
 k='2053'
 a=wiki(k,title,1,11,'旧页首行只引用版权模板，10至11行为作者和贴吧原帖，未列开放许可')
 assert 'filo2001'in a and '5037585811'in a and a.startswith('{{同人作品版权声明}}')
 b=wiki(k,title,40,40,'作者注明借用《髡人指录》内容，不能作为本站转载许可')
 assert '借用'in b
 t=add(k,'项目2014第3篇','与2053旧40有48字连续同文，局部转引',pub,E,'content/2014/0003.md',14,14)
 assert SequenceMatcher(None,norm(b),norm(t),autojunk=False).find_longest_match()==(24,70,48)
 wiki(k,title,126,127,'后段另署评论，分开核署')
 for n,i,j,label,note in [(707639,280,280,'上半年目录','整理者列本篇题署，未见授权'),(753128,344,344,'年度投票','投票记录不包含使用许可'),(587505,24,24,'另一帖转述','他人注明转自贴吧回帖，并非作者授权答复'),(613300,1550,1550,'S0712','同署另一帖目录'),(613300,1624,1624,'陆军设定','同署另一帖目录')]:
  add(k if n in (707639,753128)else'',label,note,north,N,f'content/beichao/{n}.md',i,j)
 for idx,x in [('2096','临高发生226兵变'),('2389','弘光元年后，被髠贼编练过的锦衣卫'),('2617','王教谕之死'),('2347','崇祯髡艘闻见录+（恶搞）D日警戒哨Cos照')]:
  a=wiki(idx,x,1,11,'同署异作，版权模板相同，未见适用于2053的公开许可')
  assert 'filo2001'in a and a.startswith('{{同人作品版权声明}}')
 for k,t,i,j in [('2207','刘氏财团的黑历史',73,73),('','崇祯讨髡诏',52,52),('','1636版银元流通券票样',190,193)]:
  assert 'filo2001' in wiki(k,t,i,j,'同署的回帖或局部分署，不扩大为整篇署名和授权')
 for k,f in [('2617','release-033.csv'),('2347','release-additions-037.csv')]:
  ls=lines(pub,P,C+f)
  i=next(i for i,s in enumerate(ls,1) if s.startswith(k+','))
  a=add(k,'初次核权','当时只公示书目，原表明确为旧页待核',pub,P,C+f,i,i)
  assert '旧页待核'in a and '仅公开书目'in a
  name=C+'text/index.csv'
  i=next(i for i,s in enumerate(lines(pub,R,name),1)if s.startswith(k+','))
  row=add(k,'076集中发布','后有同指纹公开文本，不证明作者对其他作品作出许可',pub,R,name,i,i)
  h=sha(get(pub,'show',R+':'+C+'text/'+k+'/manuscript.txt'))
  assert h in row and h in a
 return out
if __name__=='__main__':
 if len(sys.argv)!=4 or not __debug__:sys.exit('python3 check-filo-089.py 原书库 北朝库 补遗库')
 a=evidence(*sys.argv[1:])
 with Path(__file__).with_name('filo-089.csv').open(encoding='utf-8-sig')as f:assert list(csv.reader(f))[1:]==a
 print('2053与同署、转引和公示记录复核通过',len(a))
