"""用现存归档和三份授权存页复验段落对应关系。"""
from pathlib import Path
from lxml import html
import sys,re,unicodedata,io
if not __debug__:raise SystemExit('请启用断言')
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
import csv,hashlib,json
p=Path(sys.argv[1])
sha=lambda b:hashlib.sha256(b).hexdigest()
with io.StringIO()as h:
 w=csv.writer(h,lineterminator='\n');w.writerow('编号 目录序号 来源行 归一长度 归一SHA256 对照范围 归一首位'.split())
 for i,k in [('1211','2745'),('1131','2746'),('1059','2463')]:
  obj=html.fromstring((Path(sys.argv[3])/('idx'+i+'.tmp')).read_text()).get_element_by_id('mw-content-text')
  ps={p.sourceline:p.text_content().strip()for p in obj.xpath('.//p|.//div[@class="thumbcaption"]|.//center')if p.sourceline>=460 and p.text_content().strip()}
  b=p/'text'/k
  src={'选本' if k=='2463'else'第二件':norm((b/('manuscript.txt'if k=='2463'else'chapters/002.txt')).read_text())}
  if k=='2463':src.update({'续稿'+str(j+7):norm((Path(sys.argv[2])/f'cloud/030/2463/附录/{j:03}.txt').read_text())for j in range(7,15)})
  if k=='2463':src.update({'附录'+str(j):norm((Path(sys.argv[2])/f'cloud/030/2463/附录/{j:03}.txt').read_text())for j in range(1,7)});src['旧页89']=norm((Path(sys.argv[2])/'cloud/030/2463/对照/旧页89.txt').read_text())
  if k=='2745':src['附言']=norm(next((Path(sys.argv[2])/'cloud/022/2745/附录').glob('*.txt')).read_text())
  import collections
  counts=collections.Counter()
  for j,t in ps.items():
   z=norm(t)
   if not z:
    assert k=='2463' and j==1339
    w.writerow([k,i,j,0,sha(z.encode()),'纯标点分隔',''])
    continue
   if k=='2463' and j==1054:
    assert z[32]=='问' and z[:32]+'忘'+z[33:] in src['选本']
   match=next(((label,body.index(z)+1)for label,body in src.items()if z in body),('未逐段全同',''))
   counts[match[0]]+=1
   w.writerow([k,i,j,len(z),sha(z.encode()),*match])
  print(k,len(ps),counts)

 assert h.getvalue()==(p/'other-156.csv').read_text(encoding='utf-8-sig')
 for item in csv.DictReader((p/'queries-156.csv').open(encoding='utf-8-sig')):
  f=Path(sys.argv[2])/'cloud/156/回执'/('idx'+item['目录序号']+'.json')
  assert sha(f.read_bytes())==item['回执SHA256']
