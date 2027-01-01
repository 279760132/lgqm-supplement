"""复验第179批末已达标书目附录的补充定位。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata,gzip
from functools import lru_cache
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parent
BASE='fb16bea44d848f5cad70710305cad32f22a7eea1'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def norm(t):
 t=html.unescape(re.sub(r'<[^>\n]{1,800}>','',t))
 return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
@lru_cache(None)
def git(p,c,path):return subprocess.check_output(['git','-C',p,'show',c+':'+path])
def check(pub,private=None,original=None,north=None,threads=None,src=None,rendered=False):
 def old(n):return rows(git(pub,BASE,'sources/cloud/'+n+'.csv'))
 catalog={r['编号']:r for r in old('ready')}
 opened={r['编号']for r in old('text/index')};scope={r['编号']for r in old('scope-179')}
 assert opened|scope==catalog.keys()and len(scope)==126 and len(opened)==760
 data=(ROOT/'annexlinks-180.csv').read_bytes()
 assert sha(data)=='5a37c2434298012cf6b5ac803fc358548bb66d8e26ad484274bb109ffecce1e5'
 a=rows(data);seen=set();ids=set();posts={};wiki=0
 for r in a:
  k,n,h,t=r['编号'],r['附录序号'],r['附录SHA256'],r['核稿批次'];e=r['核据'];u=r['复核出处']
  q,=[x for x in old('annex-'+t)if x['编号']==k and x['顺序']==n]
  assert catalog[k]['存本SHA256']==r['选本SHA256']and q['SHA256']==h
  assert q['分件名']==r['附录名'] and q['来源']==r['已列出处']
  seen.add((k,n));ids.add(k)
  if private:
   f=private/'cloud'/t/k/'附录'/('%03d.txt'%int(n));b=f.read_bytes()
   assert sha(b)==h
  if rendered:
   block=(pub/'sources/cloud/ready'/(t+'.md')).read_text().split('## '+k+'\n',1)[1].split('\n## ',1)[0]
   assert 'annexlinks-180.md'in block and '第'+r['复核行段']+'行](<'+u+'>)' in block and r['已列出处']in block
  bounds=[tuple(map(int,x.split('-')))for x in r['复核行段'].split('、')]
  if e.startswith('灰机'):
   assert k in scope;wiki+=1
   if src:
    data=(src/('idx'+e[2:]+'.tmp')).read_bytes();z=data.decode().splitlines()
    assert sha(data)==r['来源SHA256']and 'wgRevisionId":'+r['标签'][2:]in data.decode()
    assert all(1<=i<=j<=len(z)for i,j in bounds)
    if private:assert norm(b.decode())==''.join(norm(l)for i,j in bounds for l in z[i-1:j])
   continue
  if e.startswith('anchors'):
   assert any(x['类别']=='附录'and x['编号']==k and x['顺序']==n and x['原件SHA256']==h and x['固定行段']==u and x['行段SHA256']==r['来源SHA256']for x in old(e))
  if k in opened:assert '#'not in q['来源']
  m=re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([0-9a-f]{40})/(.+)#L(\d+)(?:-L(\d+))?',u)
  repo,c,p,x,y=m.groups();x,y=int(x),int(y or x)
  assert bounds==[(x,y)]
  root=original if repo=='lgqm'else north
  if root:
   z=git(root,c,unquote(p)).decode().splitlines();s='\n'.join(z[x-1:y])+'\n'
   assert 1<=x<=y<=len(z) and sha(s.encode())==r['来源SHA256']
   if private and k in scope:assert norm(b.decode())in norm(s),(k,n)
   if private and e=='增补':
    w,z0=norm(b.decode()),norm(s)
    if k=='2246':assert w==z0[:112]+z0[290:]
    elif k=='2767':
     if repo=='lgqm':assert w[:133]==z0
     else:assert w[133:]==z0[:24]+z0[189:207]+z0[372:382]+z0[547:561]
    else:assert w==z0
  if r['署名行及发文号']:
   assert k in scope and repo=='beichao'
   for pair in r['署名行及发文号'].split('|'):
    line,pid=map(int,pair.split('/'));key=(int(Path(p).stem),pid)
    if north:
     stamp=re.fullmatch(r'.+? 于 (\d+-\d+-\d+ \d+:\d+:\d+) 发表了：',z[line-1])[1]
     assert line<=y and (line>=x or not any(l.endswith(' 发表了：')for l in z[line:x-1]))
    else:stamp=''
    posts[key]=stamp
 assert len(ids)==101 and len(a)==170 and len(seen)==168 and len(posts)==51 and wiki==14
 if threads:
  done=set();digest=hashlib.sha256()
  with (gzip.open(threads,'rb')if threads.suffix=='.gz'else threads.open('rb'))as f:
   for b in f:
    digest.update(b)
    if not b.strip():continue
    tr=json.loads(b)
    for post in tr['posts']:
     key=int(tr['tid']),int(post['pid'])
     if key in posts:
      if north:assert post['post_time']==posts[key]
      done.add(key)
  assert done==posts.keys() and digest.hexdigest()==RAW
 print('第180批核合101项、168件附录、170处来源，校核51个发文号。')
if __name__=='__main__':
 a=argparse.ArgumentParser()
 for name in ['pub','--private','--original','--north','--threads','--src']:a.add_argument(name,type=Path)
 a.add_argument('--rendered',action='store_true')
 check(**vars(a.parse_args()))
