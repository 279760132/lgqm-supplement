"""从公开基线、原库旧页及已获快照复验原发回链与仅书目范围。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote,urlsplit,quote
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).parent
PUB='6cdd11fb7f63a2589ba563005e06ab40f2cf58b2'
LR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PREFIX='https://github.com/lzjluzijie/lgqm/blob/'+LR+'/data/wikitext/'
WIKI={'S0826':[870],'S0828':[889],'S0859':[790,802],'S0896':[980],
 'S0898':[960],'S0899':[953],'S0900':[950],'S0901':[745],'S0733-02':[781],'S0905':[951],'S0906':[955],'S0908':[860],'S0910':[948]}
LIMITS={'2579-02':[21,22,23,24],'2579-07':[37,38],'2703-02':[15],'S0869':[8],'S0870':[8]}
NOTES={
 '2087':'固定发文号60562664890，另题尾差见选本校记',
 '2143':'借用说明见旧26，不能外推许可',
 '2207':'首帖选本，另署回帖分号保留',
 '2275':'原答仅涉及Wiki收录',
 '2288':'原答对象限Wiki',
 '2395-01':'选集卷首独立引文，非整帖',
 '2596':'贴吧传本，SC原作者另据旧13及36',
 '2622-02':'母帖定位，回信据旧68至90，另署下水道里的鳄鱼',
 '2634':'旁证短篇页，采用北朝545242存本',
 '2678':'两站题名对应，图件及旧作范围见选本校记',
 '2703-02':'仅另帖，第13行主帖不并入',
 '2711':'链接题278，选本为279前奏，不认定两者同文',
 '2904':'征文母帖，示范故事另见北朝原18',
 '2916-05':'母帖，选作者另复旧168至181',
 'S0796':'合集链接，分别署名，非合并授权',
 'S0863-02':'图片帖内小传，旧49至51',
 'S0864':'运营节另有引文，未确认转载范围',
 'S0866':'试题母帖，选给定资料三',
 'S0867':'只选旧36至48，旧53起另署',
 'S0868':'申请帖内个人简历',
 'S0869':'同帖分署，据北朝667372原10及64',
 'S0870':'同帖分署，据北朝667372原22及26至32',
 'S0876':'旧栏误列贴吧，按实际北朝地址登记，选钱袋和尚',
 'S0877':'旧栏误列贴吧，按实际北朝地址登记，选大反乱',
 'S0878':'连环画母帖，旧129另署回帖',
 'S0826':'灰机回链贴吧，官坛同题暂不据此等同',
 'S0828':'灰机回链知乎，官坛同题暂不据此等同',
 'S0733-02':'母页列名将何如宾和不懂装懂，接龙另署单面人03，未证原楼',
 'S0908':'同题存页，人物名不作作者署名',
 'S0910':'原题两则，实收三则',
}
def role(k,n):
 if k.startswith('2178-'):return '元老院的黑历史母帖，仅按原号选题'
 if k.startswith('2278-'):return 'SC系列母帖，未把另列起点军事组一文并入'
 if k.startswith('2479-'):return {8:'北朝母帖',11:'贴吧系列',12:'贴吧6.6更新'}[n]+'，分章采用存本，不把链接数作章数'
 if k.startswith('2579-'):return ('邯郸事件第'+str(n-20) if k.endswith('02') else '津廊案第'+str(n-36))+'篇回链，旧页合并选本'
 if k=='2667':return {11:'原题',12:'题注正式版带问号',13:'题注修改版'}[n]+'，现选旧页连续本，三链不拼接'
 if k=='S0859':return '初版仅作异文'if n==790 else'加强版为唯一主选'
 return NOTES.get(k,'页头回链，实际选读以对应目录为准')
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(s):return html.unescape(re.sub('<[^>]*>','',s)).strip()
def take(path,ref,f):return subprocess.check_output(['git','-C',path,'show',ref+':'+f])
def content(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
@lru_cache(None)
def old(pub,name):return take(pub,PUB,'sources/cloud/'+name)
def pool(pub):return {r['编号']:r for r in content(old(pub,'scope-163.csv'))}
def fix(url):
 x=url.strip().rstrip('?')
 x=re.sub(r'&(authorid|fromuid)=\d+','',x).replace('&extra=&page=','&page=')
 assert not re.search(r'authorid|fromuid|[\s"<>]|cookie|token|\bkey=',x,re.I)
 assert urlsplit(x).hostname in {'tieba.baidu.com','zhuanlan.zhihu.com','lkong.cn','bbs.northdy.com','bbs.northernbbs.cn','bbs.northernbbs.com','www.sonicbbs.cc','www.sbanzu.com'}
 return x
def field(k,q,url,typ,src,line,lab,b):
 return [k,q['作品'],q['署名'],q['核稿批次'],q['选本SHA256'],q['依据分类'],typ,str(line),src,fix(url),role(k,lab),sha(b)]
def original_links(original,books):
 out=[]
 for k,q in books.items():
  src=q['来源'].split('#')[0]
  if k=='2634':src=PREFIX+quote('登基大业.txt')
  if k=='F19' or not src.startswith(PREFIX):continue
  b=take(original,LR,'data/wikitext/'+unquote(src[len(PREFIX):]))
  t=['']+b.decode().splitlines()
  ns=LIMITS.get(k, [14]if k.startswith('2278-')else [n for n in range(1,19)if 'http'in t[n]])
  assert ns
  for n in ns:
   url,=re.findall(r'\[(https?://[^\s\]]+)',t[n])
   if k in ('2579-02','2579-07'):assert ('邯郸事件'if k.endswith('02')else '津廊案') in t[n]
   if k=='2711':assert '第二百七十八节'in t[n]
   if k=='2634':assert '545242' in t[n]
   if k=='2087':assert '60562664890' in t[n]
   out.append(field(k,q,url,'原库旧页',src+'#L'+str(n),n,n,b))
 return out
def snap(src,i):
 b=(src/f'idx{i}.tmp').read_bytes();t=['']+b.decode().splitlines()
 z=json.loads((src/f'idx{i}.json').read_bytes())['archived_snapshots']['closest']
 u=z['url'].replace('http://','https://',1);assert z['available']and z['status']=='200'and u.startswith('https://web.archive.org/web/'+z['timestamp']+'/')
 rev=re.search(r'wgRevisionId":(\d+)',b.decode())[1]
 return b,t,u,rev
def snapshots(src,books):
 out=[]
 for k,ids in WIKI.items():
  for i in ids:
   b,t,u,rev=snap(src,i)
   hits=[]
   for n in range(430,480):
    for x in re.findall('href="([^"]+)"',t[n]):
     m=re.search(r'/(https?://(?:tieba\.baidu\.com|zhuanlan\.zhihu\.com|bbs\.northdy\.com)/[^"]+)',x)
     if m:hits.append((n,m[1]))
   assert len(hits)==(3 if i==781 else 1)
   for n,x in hits:out.append(field(k,books[k],x,'序'+str(i)+'修订'+rev,u,n,i,b))
 return out
def extra(src,books):
 out=[]
 for idx,by,who,head,foot,keys in [(1004,444,'革命球',440,572,'2395-01 2667 S0896'),(1009,466,'金正恩大将满赛',463,610,'S0866'),(948,465,'ziming zhang',462,635,'S0828 S0900 S0906')]:
  b,t,u,rev=snap(src,idx);z=[clean(l)for l in t]
  assert who in z[by]and '版权归'in z[head]and 'CC BY-SA 3.0'in z[foot]and '未经特别声明'in z[foot]
  end=next(i for i,l in enumerate(z)if 'NewPP limit'in l)
  assert not re.search('转载|授权|许可|同意转|自由转|同意发布|禁止改编|允许发布|随意转|禁止传播',''.join(z[head+1:end]))
  assert sorted(k for k,q in books.items()if q['署名']==who and k!='S0910')==keys.split()
  title=z[head].split('同人作品《',1)[1].split('》版权归',1)[0]
  assert all(title!=books[k]['作品']for k in keys.split())
  out.append([idx,rev,title,who,by,head,foot,'、'.join(keys.split()),'同署异题，未见可扩展至选本的许可',sha(b),u])
 return out
@lru_cache(None)
def groups(pub,name):
 res=defaultdict(list)
 for r in content(old(pub,name+'.csv')):res[r['编号']].append(r)
 return res
def catalog(pub,books,private):
 baseline={r['编号']:r for r in content(take(pub,PUB,'production/list.csv'))if r['可开始制作']=='是'}
 ready={r['编号']:r for r in content(old(pub,'ready.csv'))}
 opened={r['编号']for r in content(old(pub,'text/index.csv'))}
 assert baseline.keys()==ready.keys()and opened<=ready.keys()and ready.keys()-opened==books.keys()
 assert (len(ready),len(opened),len(books))==(882,760,122)
 assert sum(int(q['非空白字符'])for q in books.values())==370623
 pages={};counts=[0,0]
 for k,q in books.items():
  tag=q['核稿批次'];h=q['选本SHA256']
  section=old(pub,'ready/'+tag+'.md').decode().split('## '+k+'\n',1)[1].split('\n## ',1)[0]
  assert h in section and ready[k]['存本SHA256']==h and baseline[k]['版本指纹']and h.startswith(baseline[k]['版本指纹'])
  assert '核准依据' in section and '作品来源' in section and q['公开范围']=='仅公开书目'
  pages[k]=section
  if private:
   d=private/'cloud'/tag/k
   b=(d/'02 整理正文.txt').read_bytes()
   assert sha(b)==h and len(''.join(b.decode().split()))==int(q['非空白字符'])
  for j,(name,label)in enumerate([('chapters','分章'),('annex','附录')]):
   rows=groups(pub,name+'-'+tag)[k];counts[j]+=len(rows)
   if not j:assert len(rows)==int(q['正文分件'])
   for r in rows:assert r['SHA256']in section and r['来源']in section
   if private:
    fs=sorted((d/label).glob('*.txt'))
    assert [sha(f.read_bytes())for f in fs]==[r['SHA256']for r in rows],k
    if not j:
     assert ''.join(''.join(f.read_text(encoding='utf-8-sig')for f in fs).split())==''.join(b.decode().split())
 assert counts==[315,103]
 return pages
def check(pub,private=None,src=None,original=None,rendered=False):
 books=pool(pub);pages=catalog(pub,books,private)
 prior={r['编号']:r for r in content(old(pub,'scope-156.csv'))}
 assert len(prior)==121 and books.keys()-prior.keys()=={'S0910'}and all(books[k]==r for k,r in prior.items())
 def read(name,h):
  b=(ROOT/(name+'-165.csv')).read_bytes();assert sha(b)==h
  return list(csv.reader(io.StringIO(b.decode('utf-8-sig'))))[1:]
 ls=read('byline','58ddd5ecd5c60ddeb620cc96dd469ed8b5559d25b0ec05d17eaba252b4cd34e4')
 es=read('byline-rights','0ce9b867994174c81c01c0cdd69cbbd7793a562ff26458b846ee78557fa10e44')
 assert len(ls)==93 and len(set(r[0]for r in ls))==79 and len(set(r[9]for r in ls))==81
 assert len(set((r[0],r[9])for r in ls))==93
 assert len(es)==3 and len({k for r in es for k in r[7].split('、')})==7
 for k,title,who,tag,h,why,kind,n,point,url,role_,source_hash in ls:
  q=books[k]
  assert [q[t]for t in ['作品','署名','核稿批次','选本SHA256','依据分类']]==[title,who,tag,h,why]
  assert fix(url)==url and url not in pages[k]
  assert point.startswith(PREFIX)or point.startswith('https://web.archive.org/web/')
  assert re.fullmatch('[0-9a-f]{64}',source_hash)
  if rendered:
   part=(pub/'sources/cloud/ready'/(tag+'.md')).read_text(encoding='utf-8').split('## '+k+'\n',1)[1].split('\n## ',1)[0]
   assert url in part and h in part
 if original:assert original_links(original,books)==ls[:77]
 if src:
  assert snapshots(src,books)==ls[77:]
  assert [[str(x)for x in y]for y in extra(src,books)]==es
 print('核合第163批122项仅书目、315分章和103附录。第165批补79项93条页头回链，复验3个同署页。',*[k for k,x in [('pub',pub),('private',private),('original',original),('src',src),('rendered',rendered)]if x])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for opt in ['pub','--private','--original','--src']:p.add_argument(opt,type=Path)
 p.add_argument('--rendered',action='store_true')
 check(**vars(p.parse_args()))
