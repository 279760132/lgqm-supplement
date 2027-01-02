from pathlib import Path
import html,json,gzip,csv,hashlib,subprocess,re,unicodedata
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def url(t,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{t}.md#L{i}-L{j}'
def extract(b):
 h=re.sub(r'(?is)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',b.decode())
 return [x.strip()for x in html.unescape(re.sub(r'<[^>]*>','',h)).splitlines()if x.strip()]
def md(p,TID=5448):
 return ['']+subprocess.check_output(['git','-C',p,'show',REV+f':content/beichao/{TID}.md']).decode().splitlines()
from collections import Counter,defaultdict
import sys
if not __debug__:raise SystemExit('须启用断言')
p,v,repo,archive=map(Path,sys.argv[1:5])
D=Path(__file__).resolve().parent
raw=D/'raw' if (D/'raw').is_dir() else v/'cloud/377'
t=defaultdict(list);found=set()
rows=read(D/'signals-377.csv')
assert Counter(r['线索'] for r in rows)=={'S0695':7,'S0712':64,'S0903':11}
for r in rows:t[int(r['主题'])].append(r)
with gzip.open(archive)as f:
 for line in f:
  obj=json.loads(line);tid=obj['tid']
  if tid not in t:continue
  z=md(repo,tid);heads=[i for i,y in enumerate(z)if ' 于 'in y and '发表了：'in y]
  assert len(heads)==len(obj['posts'])
  for r in t[tid]:
   pos=int(r['存档楼序'])-1
   b=obj['posts'][pos];a=heads[pos];j=heads[pos+1]-4 if pos+1<len(heads)else len(z)-4
   assert r['发文号']==str(b['pid']) and int(r['署名行'])==a and int(r['末行'])==j
   assert r['发文署名']==z[a].split(' 于 ')[0] and r['出处']==url(tid,a,j)
   data=b['content'].encode();x=''.join(extract(data))
   assert sha(data)==r['原HTML_SHA256'] and len(norm(x))==int(r['去引归一长度'])
   assert all(term in x for term in r['检索词'].split('、'))
   found.add(b['pid'])
  if tid==39277:
   assert '编辑'in z[2538] and '平氏还乡'in ''.join(z[2548:2551])
   assert '改'in z[3022]
  if tid==536920:assert '勋素绩'in z[40]
  if tid==613300:assert all('2892637066'in z[i]for i in (1412,1550))
assert len(found)==len(rows)
cat={x['编号']:x for x in read(p/'sources/cloud/catalog.csv')}
items=read(D/'receipts-377.csv')
assert len(items)==4
for i,row in enumerate(items):
 b=(raw/f'查档/{i}.json').read_bytes()
 r=cat[row['编号']]
 u=r['来源']+'?see_lz=1' if i==0 else r['来源'].replace('/wiki/','/index.php?title=')
 assert sha(b)==row['回执SHA256'] and json.loads(b)['url']==u==row['查询地址'] and not json.loads(b)['archived_snapshots']
 assert r['作品']==row['作品'] and r['署名']==row['署名']
print('复核北朝',len(t),'帖',len(found),'条发文及四个查档回执')
