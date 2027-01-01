"""公开目录及可选的北朝原始字段、镜像、私存分件交叉验证。"""
import argparse,csv,gzip,hashlib,html,io,json,re,subprocess,unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).resolve().parent
PUB='b7d761734c9250058db99c729249cf4eb9786524'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def clean(s):return norm(html.unescape(re.sub('<[^>\n]{1,800}>','',s)))
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def git(p,c,f):return subprocess.check_output(['git','-C',p,'show',c+':'+f])
def section(t,k):return t.decode().split('## '+k+'\n',1)[1].split('\n## ',1)[0]
def check(pub,private=None,north=None,threads=None,rendered=False):
 @lru_cache(None)
 def old(path):return git(pub,PUB,'sources/cloud/'+path)
 @lru_cache(None)
 def source(tid):return git(north,NORTH,'content/beichao/'+tid+'.md').decode().splitlines()
 def sheet(n):return {x['编号']:x for x in rows(old(n+'.csv'))}
 scope=sheet('scope-164');ready=sheet('ready')
 assert len(scope)==123 and scope.keys()==ready.keys()-sheet('text/index').keys()
 b=(ROOT/'postmarks-170.csv').read_bytes()
 assert sha(b)=='6f1c53649fc02e1f6cab96adb47cf0640496199519bdb3c3345bd729f125f889'
 a=rows(b);hits=defaultdict(list);series=defaultdict(set)
 for r in a:
  k,n,t,p=r['编号'],r['顺序'],r['主题号'],r['固定发文号']
  q=scope[k];tag=q['核稿批次'];file='ready/'+tag+'.md';series[k].add(n)
  assert q['选本SHA256']==r['选本SHA256']==ready[k]['存本SHA256']and q['作品']==r['作品']
  assert p not in section(old(file),k)
  seg,=[x for x in rows(old('chapters-'+tag+'.csv'))if x['编号']==k and x['顺序']==n]
  assert seg['分件名']==r['分件名'] and seg['SHA256']==r['分件SHA256']
  i,x,y=map(int,(r['署名行'],r['起行'],r['止行']))
  assert i<x<=y and r['分件存档']==f'https://github.com/lzjluzijie/beichao/blob/{NORTH}/content/beichao/{t}.md#L{x}-L{y}'
  if private:
   path=private/'cloud'/tag/k
   b=(path/'分章'/('%03d.txt'%int(n))).read_bytes()
   assert sha((path/'02 整理正文.txt').read_bytes())==q['选本SHA256']and sha(b)==seg['SHA256']
   s=norm(b.decode());assert sha(s.encode())==r['归一SHA256']and len(s)==int(r['归一字数'])
  if north:
   lines=source(t)
   assert lines[i-1]==r['发文署名']+' 于 '+r['发文时间']+' 发表了：'
   assert not any(l.endswith(' 发表了：')for l in lines[i:y])
   s=''.join(clean(l)for l in lines[x-1:y]);w=int(r['归一字数'])
   assert any(sha(s[j:j+w].encode())==r['归一SHA256']for j in range(len(s)-w+1)),(k,n)
  if rendered:
   assert ('[PID '+p+'](<'+r['分件存档']+'>)')in section((pub/'sources/cloud'/file).read_bytes(),k)
  hits[t,p].append(r)
 assert len(a)==57 and len(series)==31 and sum(map(len,series.values()))==56 and len(hits)==55 and len({t for t,p in hits})==27
 assert sum(len(v)==int(scope[k]['正文分件'])for k,v in series.items())==22
 if threads:
  seen=set();h=hashlib.sha256()
  with (gzip.open(threads,'rb')if threads.suffix=='.gz'else threads.open('rb'))as f:
   for b in f:
    h.update(b)
    if not b.strip():continue
    tr=json.loads(b);t=str(tr['tid'])
    for post in tr['posts']:
     pair=t,str(post['pid'])
     if pair not in hits:continue
     seen.add(pair)
     for r in hits[pair]:
      assert post['post_time']==r['发文时间']and sha(post['content'].encode())==r['原字段SHA256']
      s=clean(post['content']);x,w=int(r['归一起点']),int(r['归一字数'])
      assert sha(s[x:x+w].encode())==r['归一SHA256']
  assert seen==hits.keys()and h.hexdigest()==RAW
 print('第170批核合31项56件、27个主题55个固定发文号，共57处定位。',*[k for k,v in [('pub',pub),('private',private),('north',north),('threads',threads),('rendered',rendered)]if v])
if __name__=='__main__':
 a=argparse.ArgumentParser()
 for name in ['pub','--private','--north','--threads']:a.add_argument(name,type=Path)
 a.add_argument('--rendered',action='store_true')
 check(**vars(a.parse_args()))
