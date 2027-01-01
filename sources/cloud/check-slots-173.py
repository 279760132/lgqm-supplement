"""按公开分件 SHA-256 与私存选稿逐行核对原位。传公开库、私存库。"""
from pathlib import Path
import csv,re,sys,json,hashlib,unicodedata,collections
if not __debug__:raise SystemExit('请启用断言')
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(s):return re.sub(r'[^\w＊*■□█�]+','',unicodedata.normalize('NFKC',s).casefold())
def calc(P,V):
 C=P/'sources/cloud'
 raw={r[1]:V/'library'/nm for nm,r in json.loads((V/'inventory/library.json').read_text()).items()if nm.endswith('.txt')and r[2]=='plain'}
 cat={r['编号']:r for r in rows(C/'catalog.csv')}
 keys=[r['编号'] for r in rows(C/'queue-172.csv')if 'lgqmonline.top' in cat[r['编号']]['来源']]
 assert len(keys)==23
 docs=collections.defaultdict(list);miss=[]
 for f in sorted((P/'sources').glob('collection-*-parts.csv'))+[P/'sources/continued-parts.csv',P/'sources/forum-chapters.csv']:
  if f.name=='collection-final-parts.csv':continue
  for r in rows(f):
   k=r['编号']
   if k not in keys or r['分区']!='正文':continue
   h=next(v for i,v in r.items()if 'SHA' in i and '内容'not in i)
   u=r.get('阅读地址',r.get('原帖位置'))
   if h not in raw:miss.append((k,r['顺序']));continue
   b=raw[h].read_bytes();assert sha(b)==h
   docs[k].append((f.name,r['顺序'],h,u,b.decode('utf-8-sig').splitlines()))
 assert not miss,miss[:10]
 evidence=[];summary=[]
 for k in keys:
  h=cat[k]['存本SHA256']
  if k=='S0261':
   hs=[r['校后分件SHA256']for r in rows(C/'segments-085.csv')if r['编号']==k]
   body=b'\n'.join(raw.get(z,V/'cloud/085/S0261/007 校后.txt').read_bytes()for z in hs)
  elif h in raw:body=raw[h].read_bytes()
  else:
   cand=[f.read_bytes()for f in V.glob('cloud/*/'+k+'/02*.txt')if sha(f.read_bytes())==h];assert cand,k
   body=cand[0]
  assert sha(body)==h
  lines=body.decode('utf-8-sig').splitlines()
  count=len(evidence);no=0
  old=[(f,q,h1,u,l,t,clean(t))for f,q,h1,u,ls in docs[k]for l,t in enumerate(ls,1)if t.strip()]
  for i,s in enumerate(lines,1):
   marks=list(re.finditer('[*＊■□█�]+',s))
   if k=='S0224'and i==881:marks=[None]
   if not marks:continue
   z=clean(s);found=[r for r in old if z==r[6]]
   if len(found)!=1:no+=1;continue
   f,q,h1,u,l,t,_=found[0]
   for a in marks:
    col=a.start()+1 if a else 1
    orig=next((j+1 for j,c in enumerate(t) if c==a[0][0] and clean(t[:j])==clean(s[:col-1])),0)if a else 1
    assert orig,(k,i,col)
    evidence.append([k,i,col,a[0]if a else '引句整行',sha(s.encode()),f,q,h1,l,orig,sha(t.encode()),u,'逐字同'if s==t else '去排版相同'])
  summary.append([k,cat[k]['作品'],h,len(docs[k]),len(evidence)-count,no,cat[k]['来源'].split('#')[0]])
 return summary,evidence
if __name__=='__main__':
 P,V=map(Path,sys.argv[1:])
 for n,rs in zip(['slots','places'],calc(P,V)):
  assert [list(x.values())for x in rows(P/f'sources/cloud/{n}-173.csv')]==[list(map(str,r)) for r in rs]
  print(n,len(rs))
