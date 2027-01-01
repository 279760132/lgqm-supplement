"""只读核对第174批基线和第176批书目增量。"""
import argparse,csv,hashlib,html,io,json,re,subprocess
from pathlib import Path
from urllib.parse import unquote
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).resolve().parent
BASE='38cc31379ee5a075dd4c6f8a85d904cb2aa48d72'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='2178-10'
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def git(p,c,f):return subprocess.check_output(['git','-C',p,'show',c+':'+f])
def date(s):
 m=re.search(r'20\d\d-\d{1,2}-\d{1,2}',s)
 return m[0]if m else ''
def check(pub,original=None,src=None,private=None,candidate=None,published=False,rendered=False):
 def base(name):return rows(git(pub,BASE,'sources/cloud/'+name+'.csv'))
 pool={r['编号']:r for r in base('scope-172')}
 assert len(pool)==124 and K not in pool
 assert set(pool)=={r['编号']for r in base('ready')}-{r['编号']for r in base('text/index')}
 pool[K]=dict(作品='元老院的黑历史·秘密交易与国债',选本SHA256='689bbc9e32b633eea6b4d445092dea0e7207fbacc359b783bb4850aa4de2de5e',核稿批次='176',署名='1452696488')
 b=(ROOT/'mastheads-176.csv').read_bytes();assert sha(b)=='7bbca199202c998195e8a222c6fc333f78901b1ff27dabffbc6d5d962caf793d'
 a=rows(b);assert len(a)==69 and len(set(r['编号']for r in a))==68 and len(set(r['原页SHA256']for r in a))==59
 assert not {r['编号']for r in a}&{r['编号']for r in base('postmarks-170')+base('postranges-174')}
 assert {r['编号']for r in a if r['补录母帖']}=={K,'2178-11'}
 cloud=pub/'sources/cloud'
 if published:
  catalog={r['编号']:r for r in rows((cloud/'catalog.csv').read_bytes())}
  ready={r['编号']:r for r in rows((cloud/'ready.csv').read_bytes())}
  prod={r['编号']:r for r in rows((pub/'production/list.csv').read_bytes())}
 for r in a:
  k=r['编号'];q=pool[k];g=r['选本SHA256'];tag=q['核稿批次'];label=r['证据页']
  assert r['作品']==q['作品'] and q['选本SHA256']==g
  if published:
   assert catalog[k]['存本SHA256']==ready[k]['存本SHA256']==g and prod[k]['可开始制作']=='是'
   assert prod[k]['版本指纹']and g.startswith(prod[k]['版本指纹'])
  if private or (candidate and k==K):
   d=candidate if candidate and k==K else private/'cloud'/tag/k
   assert sha((d/'02 整理正文.txt').read_bytes())==g
  if rendered:
   page=(cloud/'ready'/(tag+'.md')).read_text().split('## '+k+'\n',1)[1].split('\n## ',1)[0]
   assert 'mastheads-176.md'in page and r['页址']in page and r['补录母帖']in page and (label+' 第'+r['署名行']+'行')in page
  if label=='旧页':
   if not original:continue
   prefix='https://github.com/lzjluzijie/lgqm/blob/'+OLD+'/'
   assert r['页址'].startswith(prefix)
   b=git(original,OLD,unquote(r['页址'][len(prefix):]));z=['']+b.decode().splitlines()
   assert ('版权声明'in z[1])==(r['权属行']=='1')
   if r['补录母帖']:assert r['补录母帖']in z[11] and '1452696488'in z[10]
   assert '首次发布'in z[int(r['起日行'])]or '开 始'in z[int(r['起日行'])]
  else:
   if not src:continue
   i,rev=label.split('/');b=(src/('idx'+i+'.tmp')).read_bytes();s=b.decode()
   z=['']+[html.unescape(re.sub('<[^>]*>','',l)).strip()for l in s.splitlines()]
   j=json.loads((src/('idx'+i+'.json')).read_bytes())['archived_snapshots']['closest']
   assert j['available']and j['status']=='200'and j['url'].replace('http://','https://',1)==r['页址']
   assert re.search('wgRevisionId":(\\d+)',s)[1]==rev
   assert '版权归'in z[int(r['权属行'])] and 'CC BY-SA'in z[int(r['页脚行'])]and '未经特别声明'in z[int(r['页脚行'])]
   assert '首次发布'in z[int(r['起日行'])-1]
  assert sha(b)==r['原页SHA256']
  lines=r['署名行'].split('/');names=r['署名核对'].split('/')
  if len(names)==1:names=names*len(lines)
  assert len(lines)==len(names)and all(n in z[int(i)]for n,i in zip(names,lines)),k
  assert date(z[int(r['起日行'])])==r['记载起日'] and date(z[int(r['更新行'])])==r['记载更新']
 print('第176批登记68项、69条署名和刊期证据、59个不同版本，补两项母帖入口。',*[k for k,v in locals().items()if k in ('original','src','candidate','private','published','rendered')and v])
if __name__=='__main__':
 a=argparse.ArgumentParser()
 for name in ['pub','--private','--original','--src','--candidate']:a.add_argument(name,type=Path)
 for name in ['--published','--rendered']:a.add_argument(name,action='store_true')
 check(**vars(a.parse_args()))
