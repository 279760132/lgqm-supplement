"""对照狂热祭司作品。参数依次为私存根、189目录。"""
import csv,sys,hashlib,unicodedata,re
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
def h(b):return hashlib.sha256(b).hexdigest()
def n(b):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',b.decode('utf-8-sig')).casefold())
def build(v,root,write=False):
 p=v/'library/临高启明同人底稿总集'
 a=(v/'cloud/188/2536/02 整理正文.txt').read_bytes();x=n(a)
 data=[['选本','参照编号','参照作品','原序','署名','选本SHA256','历史稿SHA256','选本起点','历史稿起点','最长连续归一字数']]
 for r in csv.DictReader((p/'底稿索引.csv').open(encoding='utf-8-sig')):
  if r['作者']!='狂热祭司'or r['卷号']=='2536':continue
  b=(p/r['文件']).read_bytes();assert h(b)==r['SHA256']
  y=n(b);m=SequenceMatcher(None,x,y,autojunk=False).find_longest_match()
  assert m.size<15 and not any(x[i:i+m.size+1]in y for i in range(len(x)-m.size))
  data.append(['2536',r['卷号'],r['作品'],r['原序'],r['作者'],h(a),h(b),str(m.a),str(m.b),str(m.size)])
 assert len(data)==16 and sum(r[1]=='2010' for r in data)==10 and max(int(r[-1])for r in data[1:])==6
 f=root/'author-189.csv'
 if write:
  with f.open('w',encoding='utf-8-sig',newline='')as stream:csv.writer(stream,lineterminator='\n').writerows(data)
 with f.open(encoding='utf-8-sig')as stream:assert list(csv.reader(stream))==data
 print('同署对读',len(data)-1)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
