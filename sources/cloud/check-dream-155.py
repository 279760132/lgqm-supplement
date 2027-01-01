"""N0005-01 增量正文及第152批仅书目范围，离线只读复验。"""
from pathlib import Path
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from urllib.parse import quote
if not __debug__:raise SystemExit('不可关闭断言')
PR='e934098f177141057ec58b0ab20cedfe9bacd2b3'
LR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
BR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='N0005-01';TITLE='一个黑尔主义份子的梦想';WHO='赓少'
BOOK='内参-《'+TITLE+'》附相关新闻';FILE='data/wikitext/'+BOOK+'.txt'
PAGE='https://web.archive.org/web/20190814013337/http://lgqm.huijiwiki.com:80/wiki/'+quote(BOOK)
URI='https://zhuanlan.zhihu.com/p/31509393'
INDEX='https://github.com/lzjluzijie/lgqm/blob/'+LR+'/data/wikitext/'+quote(BOOK)+'.txt#L35-L102'
RESP='5230ebe4b7e76a86df85870c9175e9ee246e2ce2f833be427c732fa27eddbf7d'
NEWS='a86b54bfe9c7cbc443bed44d0d3b6e1af482971f2e21938c48e9c30266e92318'
HEAD=[440,*range(443,453),464,589]
NEWSROWS=[*range(505,511),512,513,514]
OLDNEWS=[108,110,112,114,116,118,122,124,126]
OMIT={489:(1,56),498:(99,129)}
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def norm(z):return ''.join(c for c in unicodedata.normalize('NFKC',z).casefold()if c.isalnum())
def pack(ls):return ('\n'.join(ls)+'\n').encode()
def clean(z):return html.unescape(re.sub('<[^>]*>','',z)).strip()
def get(p,ref,name):return subprocess.check_output(['git','-C',p,'show',ref+':'+name])
def table(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def arrays(b):return [list(z.values())for z in table(b)]
def asstr(a):return [list(map(str,x))for x in a]
def selected(n,z):
 if n==489:return z[57:]
 if n==498:return z[:98]
 return z
def probe(src):
 b=(src/'idx1041.tmp').read_bytes();assert sha(b)==RESP
 meta=json.loads((src/'idx1041.json').read_bytes())['archived_snapshots']['closest']
 assert meta['available']and meta['url'].replace('http://web.','https://web.')==PAGE
 s=b.decode();t=['']+s.splitlines();v=[clean(z)for z in t]
 assert re.search(r'"wgRevisionId":\s*(\d+)',s)[1]=='17982'
 assert '版权归'in v[440]and '知乎：赓少'in v[444]and URI in t[448]and v[449].startswith('完结')
 assert all(v[j].startswith('2017-11-29')for j in [450,451])
 assert '未经特别声明'in v[589]and 'CC BY-SA 3.0'in v[589]
 assert not re.search('转载|授权|许可|著作权|改编|改写|有声|禁止传播',''.join(v[453:516]))
 assert not re.search(r'gwg5201314|thread-4224-|[?&]tid=4224\b',s)
 assert [n for n,z in enumerate(t)if 460<=n<518 and '<h2>'in z]==[464,503]
 assert v[464]==TITLE and v[503]=='附 临高时报新闻一则'
 assert [n for n in range(465,503)if v[n]]==list(range(466,499))
 assert [n for n in range(504,518)if v[n]]==NEWSROWS
 assert v[489][56]==' 'and len(v[489])==97 and v[498][98]=='“'and v[498][-1]=='”'
 assert sum(len(''.join(v[n].split()))for n in range(466,499))==2523
 records=[[n,sha(t[n].encode()),selected(n,v[n])]for n in sorted(HEAD+list(range(466,499)))]
 return records,v
def compare(v):
 out=[];reserved=[]
 for i in range(33):
  n=466+i;z=v[n];q=selected(n,z)
  loc='58–97'if n==489 else '1–98'if n==498 else '全段'
  if n in OMIT:
   a,b=OMIT[n];reserved.append([K,n,38+i*2,a,b,sha(z[a-1:b].encode()),'引唱仅记位置和净串散列'])
  out.append([K,i+1,n,38+2*i,loc,i*2+1,len(''.join(q.split())),sha(z.encode()),sha(q.encode()),'新选主文'])
 for i,(n,m)in enumerate(zip(NEWSROWS,OLDNEWS)):
  z=v[n];out.append(['N0005',i+1,n,m,'全段',i*2+1,len(''.join(z.split())),sha(z.encode()),sha(z.encode()),'已制附新闻，不重收'])
 return out,reserved
def build(records):
 v={int(n):x for n,h,x in records}
 assert set(v)==set(HEAD+list(range(466,499)))and len(records)==46
 assert v[464]==TITLE and len(v[489])==40 and len(v[498])==98
 assert v[484]==v[486]and len(set(v[i]for i in range(466,499)))==32
 body=[v[n]for n in range(466,499)];ann=pack([v[n]for n in HEAD])
 assert all(x.count('“')==x.count('”')and not re.search('[*＊□�]',x)for x in body)
 raw=pack(body);full=('\n\n'.join(body)+'\n').encode()
 assert size(raw)==size(full)==2436 and len(full.splitlines())==65
 chapters=[[K,1,TITLE,1,65,size(full),sha(full),PAGE]]
 appendix=[[K,1,'题署、权属、完结栏及页脚',size(ann),sha(ann),PAGE]]
 return raw,full,ann,chapters,appendix
def calculate(priv,pool):
 result=[]
 for k in sorted(pool):
  q=pool[k];d=priv/'cloud'/q['核稿批次']/k
  b=(d/'02 整理正文.txt').read_bytes()
  pp=[p.read_bytes()for p in sorted((d/'分章').glob('*.txt'))]
  assert (sha(b),len(pp),size(b))==(q['选本SHA256'],int(q['正文分件']),int(q['非空白字符']))
  assert ''.join(b.decode().split())==''.join(''.join(z.decode('utf-8-sig')for z in pp).split())
  result.append([k,sha(b),len(pp),size(b),sha(b''.join(pp))])
 return result
def rights(priv,delta):
 added=[]
 for k in sorted(delta):
  q=delta[k];d=priv/'cloud'/q['核稿批次']/k
  ff=sorted(f for f in d.rglob('*')if f.is_file()and (f.name=='原页.json'or f.parent.name in ('原件','原发文','附录')))
  s='\n'.join(f.read_text(encoding='utf-8-sig')for f in ff)
  assert ff
  if k=='S0828':
   assert '文转载自《新生活》1635年第一期'in s
   s=s.replace('文转载自《新生活》1635年第一期','')
  if k=='S0859':
   assert s.count('未经许可，不可靠近')==2
   s=s.replace('未经许可，不可靠近','')
  s=s.replace('转载请务必注明出处','').replace('请勿转载至百度百科','')
  assert not re.search('许可|转载|授权|同意转|禁止改编|自由转|允许发布|随意转',s)
  proof=sha(pack([sha(f.read_bytes())for f in ff]))
  added.append([k,q['作品'],q['核稿批次'],q['正文分件'],q['非空白字符'],len(ff),proof,q['公开范围'],q['依据分类']])
 assert sum(r[5]for r in added)==24
 return added
ALSO=[24,745,781,790,802,806,811,870,889,950,952,953,955,960,980,987,1096]
def pages(src,pool):
 info=[]
 for idx in ALSO:
  b=(src/f'idx{idx}.tmp').read_bytes();s=b.decode()
  rev=re.search(r'"wgRevisionId":\s*(\d+)',s)[1]
  t=['']+[clean(z)for z in s.splitlines()]
  a=next(n for n,z in enumerate(t)if '版权归'in z)
  end=next(n for n,z in enumerate(t)if '本站文字内容若未经特别声明'in z)
  assert 'CC BY-SA 3.0'in t[end]
  tag=''.join(t[a+1:a+9]).split('作者ID')[-1].split('同人重要信息')[0]
  whom=sorted(k for k,q in pool.items()if len(q['署名'])>1 and norm(q['署名'])in norm(tag))
  if idx==781:
   assert not whom
   whom=['S0733-02']
  assert whom
  z=''.join(t[a+1:end]);reason='未见新增跨站授权'
  if idx==889:
   assert '文转载自《新生活》1635年第一期'in t[459]
   z=z.replace('文转载自《新生活》1635年第一期','')
   reason='459行指故事内刊物'
  if idx in (790,802):
   n=529 if idx==790 else 525
   assert '未经许可，不可靠近'in t[n]
   z=z.replace('未经许可，不可靠近','')
   reason=str(n)+'行指船舶通行'
  if idx==806:reason='486与490行限制设定引用，未及全文'
  assert not re.search('许可|转载|授权|同意转|禁止改编|自由转|允许发布|随意转',z)
  meta=json.loads((src/f'idx{idx}.json').read_bytes())['archived_snapshots']['closest']
  url=meta['url'].replace('http://web.','https://web.')
  assert url.startswith('https://web.archive.org/web/')
  info.append([idx,rev,'、'.join(whom),'选本出处'if idx==781 else'署名栏关联',a,end,reason,sha(b),url])
 return info
FULL='99fefdc88e44f37da2c2a5b24dd1da2b402c613771454ccbd5b58c2d1df0652a'
RAW='ae79774f8ef1dd7fa5f59744d7097529734b01ad1eba7d24eb02d1c154d1c65a'
ORIG='558f91ff021622ed96c92da73f7ace3a3877192d914738e1e3fb2fcdc83bf7fc'
def public_readback(pub,public):
 keys=list(public);req=pack([PR+':sources/cloud/text/'+public[k]['正文']for k in keys])
 b=subprocess.check_output(['git','-C',pub,'cat-file','--batch'],input=req)
 s=io.BytesIO(b)
 for k in keys:
  _,kind,n=s.readline().split();assert kind==b'blob'
  buf=s.read(int(n));assert s.read(1)==b'\n'and sha(buf)==public[k]['选本SHA256']and size(buf)==int(public[k]['非空白字符'])
 assert not s.read()
def check(pub,private=None,src=None,drafts=None,original=None,north=None):
 def by(p):return {q['编号']:q for q in table(get(pub,PR,p+'.csv'))}
 def old(name):return by('sources/cloud/'+name)
 def report(name):return arrays(Path(__file__).with_name(name+'-155.csv').read_bytes())
 pro=by('production/list');cat=old('catalog');ready=old('ready');public=old('text/index')
 pool=old('scope-152');prior=old('scope-144');delta={k:pool[k]for k in pool.keys()-prior.keys()}
 assert len(pool)==118 and len(ready)==878 and len(public)==760 and len(delta)==11
 assert pool.keys()==ready.keys()-public.keys() and public.keys()<=ready.keys()
 assert {k for k,q in pro.items()if q['可开始制作']=='是'}==ready.keys()
 assert all(prior[k]==pool[k]for k in prior)
 for a,pc,nc in [(pool,305,363797),(delta,32,28500)]:
  assert sum(int(q['正文分件'])for q in a.values())==pc and sum(int(q['非空白字符'])for q in a.values())==nc
 for k,q in {**pool,**public}.items():
  assert q['选本SHA256']==cat[k]['存本SHA256']==ready[k]['存本SHA256']
  assert pro[k]['版本指纹'] and q['选本SHA256'].startswith(pro[k]['版本指纹'])
 public_readback(pub,public)
 dl=report('rights-delta');pageslist=report('rights-pages')
 assert sorted(delta)==[r[0]for r in dl] and [int(r[0])for r in pageslist]==ALSO
 assert all(r[7]=='仅公开书目'and r[8]==delta[r[0]]['依据分类']for r in dl)
 assert pro['N0005']['已生成音频']=='是'and pro['N0005']['制作范围']=='音频 1/1 集'
 assert '仅卷后'in pro['N0005']['底稿范围']and public['N0005']['选本SHA256']==NEWS
 assert K not in pro and all(not (q['版本指纹']and FULL.startswith(q['版本指纹']))for q in pro.values())
 assert cat['S0607']['分类']=='E'and cat['S0607']['署名']=='gwg5201314'and 'thread-4224-'in cat['S0607']['来源']
 assert cat['N0005']['署名']==WHO and cat['S0607']['作品']==TITLE
 ann=get(pub,PR,'sources/cloud/text/N0005/manuscript.txt')
 assert sha(ann)==NEWS and len(norm(ann.decode()))==712 and size(ann)==779
 news=ann.decode().splitlines()[::2];assert len(news)==9
 pairs=report('dream-pairs');held=report('dream-reserved')
 assert len(pairs)==42 and len(held)==2
 assert [int(r[2])for r in pairs]==list(range(466,499))+NEWSROWS
 assert [int(r[3])for r in pairs]==list(range(38,103,2))+OLDNEWS
 assert [(int(r[1]),int(r[3]),int(r[4]))for r in held]==[(489,1,56),(498,99,129)]
 assert sum(int(r[6])for r in pairs[:33])==2436 and sum(int(r[6])for r in pairs[33:])==779
 assert [r[7]for r in pairs[33:]]==[sha(z.encode())for z in news]
 assert [int(r[2])for r in pairs if r[7]!=r[8]]==[489,498]
 if private:
  ch=calculate(private,pool);assert sha(pack(['|'.join(row)for row in asstr(ch)]))=='47aa67e01f4f7abdbfd3e12ecc99cc515bf0948763ca8add1fbca56c16f1552b'
  assert asstr(rights(private,delta))==dl
  assert (private/'cloud/024/N0005/02 整理正文.txt').read_bytes()==ann
  first,=(private/'library').glob('*/核对/初筛未收复查.csv')
  rec,=[q for q in table(first.read_bytes())if q['原序']=='289']
  assert rec['题名']==BOOK and rec['署名']==WHO and '集会演讲'in rec['依据']
  lines=['']+[clean(l)for l in (private/'cloud/135/directory.tmp').read_text(encoding='utf-8').splitlines()]
  assert lines[13881:13884]==['1041',BOOK,WHO]and lines[13888]=='完结'
  files=list((private/'records/audio').glob('*.*'));assert len(files)>=7
  for path in files:
   s=path.read_text(encoding='utf-8-sig')
   if path.suffix=='.json':s=json.dumps(json.loads(s),ensure_ascii=False)
   assert not re.search('一个黑尔主义[分份]子的梦想|31509393|99fefdc88e44|N0005-01',s)
 if north:
  z=get(north,BR,'content/beichao/753128.md').decode().splitlines()[593]
  assert BOOK in z and WHO not in z
 if original:
  b=get(original,LR,FILE)
  assert sha(b)=='30393fd7da40202d0a52a5d0100ccec3e2da59e13a55b3e4423674e99f57c97c'
  u=['']+b.decode().splitlines()
  assert WHO in u[16]and URI in u[17]and '完结'in u[26] and u[35]=='=='+TITLE+'=='
  assert '附 临高时报新闻一则'in u[106]
  for j,row in enumerate(pairs):
   x=u[int(row[3])].strip()
   if j>=39:assert norm(x)==norm(news[j-33])
   else:assert sha(x.encode())==row[7]
   if j<33:assert sha(selected(int(row[2]),x).encode())==row[8]
  for row in held:assert sha(u[int(row[2])].strip()[int(row[3])-1:int(row[4])].encode())==row[5]
 records=None
 if src:
  assert asstr(pages(src,pool))==pageslist
  records,v=probe(src);pp,rr=compare(v)
  assert asstr(pp)==pairs and asstr(rr)==held and [v[n]for n in NEWSROWS]==news
 if drafts:
  b=(drafts/'原件/17982.csv').read_bytes();assert sha(b)==ORIG
  stored=[[int(n),digest,z]for n,digest,z in arrays(b)]
  if records:assert records==stored
  records=stored
 if records:
  raw,full,sup,tc,ta=build(records)
  assert sha(raw)==RAW and sha(full)==FULL and size(sup)==297
  assert [sha(z.encode())for z in raw.decode().splitlines()]==[q[8]for q in pairs[:33]]
  x=norm(full.decode());y=norm(ann.decode())
  for width in [5,6]:
   terms={x[i:i+width]for i in range(len(x)-width+1)}
   assert any(y[i:i+width]in terms for i in range(len(y)-width+1))==(width==5)
  if drafts:
   for path,b in [('00 存本.txt',raw),('02 整理正文.txt',full),('分章/001.txt',full),('附录/001.txt',sup)]:assert (drafts/path).read_bytes()==b
   for path,rows in [('目录.csv',tc),('附录目录.csv',ta),('原件/引唱定位.csv',held)]:assert arrays((drafts/path).read_bytes())==asstr(rows)
 print('第152批开工差集和第155批主文增量核合，已验参数',*[k for k,val in [('pub',pub),('private',private),('src',src),('drafts',drafts),('original',original),('north',north)]if val])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('pub','--private','--src','--drafts','--original','--north'):p.add_argument(k,type=Path)
 check(**vars(p.parse_args()))
