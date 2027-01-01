"""比对2014原目录第63件与2178-11五件，参数为私存库根目录。"""
from pathlib import Path
import csv,hashlib,re,sys,unicodedata
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
def calc(V):
 def norm(b):return re.sub('[\\W_]+','',unicodedata.normalize('NFKC',b.decode('utf-8-sig')).casefold())
 def sha(b):return hashlib.sha256(b).hexdigest()
 hist=V/'library/临高启明同人底稿总集';a=[]
 for r in csv.DictReader((hist/'底稿索引.csv').open(encoding='utf-8-sig')):
  if (r['卷号'],r['原序'],r['篇名'])!=('2014','63','工兵'):continue
  b=(hist/r['文件']).read_bytes();assert sha(b)==r['SHA256']
  for p in sorted((V/'cloud/172/2178-11/分章').glob('*.txt')):
   t=p.read_bytes();n=SequenceMatcher(None,norm(t),norm(b),autojunk=False).find_longest_match().size
   a.append(['2014',63,sha(b),'2178-11',int(p.stem),sha(t),n])
 assert len(a)==10 and max(x[-1]for x in a)==2
 return a
if __name__=='__main__':
 with Path(__file__).with_name('title-173.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==[list(map(str,r))for r in calc(Path(sys.argv[1]))]
 print('2014原63两版与五件核合')
