from pathlib import Path
import html,json,gzip,csv,hashlib,subprocess,re,unicodedata
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def fields(rows):return [list(r.values())for r in rows]
def same(rows,reference):assert [list(map(str,z))for z in rows]==fields(reference)
def longest(s,y):
    # 二分寻找最长连续匹配，返回归一字符偏移，不输出正文。
    def match(m):
        if not m:return 0,0
        pos={}
        for i in range(len(s)-m+1):pos.setdefault(s[i:i+m],i)
        for j in range(len(y)-m+1):
            at=pos.get(y[j:j+m])
            if at is not None:return at,j
        return None
    top=min(len(s),len(y),16)
    if top==0:return 0,0,0
    lo=0
    while match(top):
        lo=top;top*=2
    while lo+1<top:
        mid=(lo+top)//2
        if match(mid):lo=mid
        else:top=mid
    a,b=match(lo)
    return a,b,lo
def url(t,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{t}.md#L{i}-L{j}'
def extract(b):
 h=re.sub(r'(?is)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',b.decode())
 return [x.strip()for x in html.unescape(re.sub(r'<[^>]*>','',h)).splitlines()if x.strip()]
def packed(x):return ('\n\n'.join(x)+'\n').encode()
def archive(thread,id=5448):
 with gzip.open(thread)as fd:
  h=str(id).encode()
  return next(d for y in fd if h in y for d in [json.loads(y)]if d['tid']==id)
def md(p,TID=5448):
 return ['']+subprocess.check_output(['git','-C',p,'show',REV+f':content/beichao/{TID}.md']).decode().splitlines()
TID=759582
K='2440'
SRC=url(TID,22,302)
R={'001':url(TID,22,116),'002':url(TID,216,296)}
L={1:11890628,3:11890802,5:11891464,6:11893015,9:11900784,10:11900803,17:11903085,18:11903094,19:11904772,22:11911021}
TITLES=['挣扎的一生·初号班生活（一）','挣扎的一生·初号班生活（二）']
B0='937c488239600b458c6dd7af2e48b1781457e7469e1cecf1622e691cc36a6330'
W0='aeae79f1ca2803f9a68bae24c85b0ec1ae9b6fa9755c4073609e7e3095c2e118'
A0='9df0d0a19bafeec1fb50aca5a9b74be6dfa9b1d5874258a38857e577a9b7c527'
O0='f98169f7a4cf69382db355dc88d018fa23f6fe3c4bdec5e95afcd9aae236f2ba'
E0='3504fc8c4e7a5a126614e31d764279eb7068a6cb80bbf16d5fc542d86beb191a'
M={3:(26,74),6:(92,116),17:(218,260),18:(266,302)}
def parse(h):
 y=re.sub(r'(?is)<i class="pstatus".*?</i>','',h.decode())
 y=re.sub(r'</?(?:br|div|blockquote)[^>]*>','\n',y)
 return [s.strip()for s in html.unescape(re.sub(r'<[^>]*>','',y)).splitlines()if s.strip()]
def readpost(root):return {j:(root/f'{L[j]}.html').read_bytes()for j in (1,3,6,17,18,19,22)}
def texts(h):
 first=parse(h[3])+parse(h[6]);second=parse(h[17])+parse(h[18])
 assert len(first)==25 and len(second)==33 and first[0]=='初号班生活'
 assert second[-3]=='总归……是毕业了啊。'
 return [packed(first[1:]),b'\n'+packed(second[:-2])],packed(second[-2:]),packed(first+second)
def dirs(ed):
 for i,z in enumerate(ed):
  yield [K,i+1,TITLES[i],[1,48][i],[47,109][i],count(z),sha(z),R[f'{i+1:03}']]
def ann(z):return [K,1,'毕业典礼及台词附注',count(z),sha(z),url(TID,300,302)]
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
H='49281eedd2ba7a9cdf9c25666e0f1f0ed84faa23da6e47a7d0659b7fe0ec7c47'
RAW='a6c44cff76fc5fd03af6c19d0d74f84a8da87de9ba625393baa624bf6d24c762'
OPS={3:[('注意！','注意，')],31:[('卓小敏','朵朵')],35:[('卓小敏钱朵朵','钱朵朵')],57:[('这里说的是1636','这里说的社会实践是在1636'),('光复广州的事','光复广州后的事')],67:[('创下历史新高。','创下历史新高，但贩卖武器谨慎了很多。')]}
def restore040(b):
 if sha(b)==B0:return b
 assert sha(b)==H
 lines=b.decode().rstrip('\n').split('\n\n')
 assert len(lines)==55
 lines.insert(0,TITLES[0]);lines.insert(25,TITLES[1])
 for no,words in OPS.items():
  j=(no-1)//2
  for old,new in words:
   assert lines[j].count(new)==1
   lines[j]=lines[j].replace(new,old)
 z=packed(lines)+b'\n'
 assert sha(z)==B0
 return z
def revision(b):
 assert sha(b)==B0
 lines=b.decode().rstrip('\n').split('\n\n')
 for no,words in OPS.items():
  j=(no-1)//2
  for old,new in words:
   assert lines[j].count(old)==1
   lines[j]=lines[j].replace(old,new)
 ed=[packed(lines[1:25]),b'\n'+packed(lines[26:])]
 assert sha(b''.join(ed))==H
 return ed
def oldurl(i):return f'https://github.com/lzjluzijie/lgqm/blob/{BASE}/data/wikitext/挣扎的一生.txt#L{i}'
def northmap(n):
 return [(j,i)for j,(a,z)in M.items()for i in range(a,z+1)if n[i].lstrip('> ').strip()]
def pair(n,ed,annex,source):
 m=northmap(n);assert len(m)==58
 m.insert(25,(17,0))
 ws=[38,43,*range(48,93,2),96,*range(99,164,2)]
 x=['']+restore040(b''.join(ed)).decode().splitlines()+annex.decode().splitlines()
 z=['']+b''.join(ed).decode().splitlines()
 for a,((j,i),w)in enumerate(zip(m,ws,strict=True)):
  k=2*a+1
  assert x[k]==source[w].strip().strip('=')
  v=n[i].lstrip('> ').rstrip()
  if k in (1,51):
   assert v==('初号班生活' if k==1 else '')
   out='';note='北朝总题另存，两件题名仅列目录'if k==1 else'北朝无分题，依旧页及原楼起点分件'
  elif k>114:
   out='';note='旧附录原样保留';assert v==x[k]
  else:
   out=k-(2 if k<51 else 4)
   assert v==z[out] and (v!=x[k])==(k in OPS)
   note='、'.join(t+' → '+u for t,u in OPS.get(k,[]))or '一致'
   if k in [31,35]:note+='（据作者改帖与回应）'
   if k in [57,67]:note+='（第二件注内异文）'
  yield [K,('附录'if k>114 else '第一件'if k<=49 else '第二件'),k if k<115 else '附'+str(k-114),w,j,L[j],i or '',out,'注' if n[i].startswith('>')else '',count(x[k].encode()),count(v.encode())if i else '',sha(x[k].encode()),sha(v.encode()) if i else '',note,oldurl(w),url(TID,i or 216,i or 218)]
def allposts(r):
 need={759582,779150,757873,763205};tags=[str(x).encode()for x in need];out={}
 with gzip.open(r)as f:
  for y in f:
   if not any(k in y for k in tags):continue
   z=json.loads(y)
   if z['tid']in need:out[z['tid']]=z
   if out.keys()==need:break
 assert out.keys()==need
 return out
EVENTS={759582:{1:'同署早版小传，原选篇05',3:'第一件起，2018-06-27 08:22编辑',5:'作者解释注释显示问题',6:'第一件续，含文内附注',9:'读者指出人物问题',10:'作者确认修改',17:'第二件起',18:'第二件至毕业，含末两条附注',19:'预告广电集团生活',22:'补充拖拉机折算依据'},763205:{6:'同署明言两作弃写'},757873:{66:'同署确认初号班弃稿'},779150:{1:'尚羽经历考，含另一版作者简介'}}
def events(gs,ns):
 for tid,ev in EVENTS.items():
  g=gs[tid];n=ns[tid];a=[i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x]
  assert len(g['posts'])==len(a) and all(p['post_time'] in n[i] for p,i in zip(g['posts'],a))
  for j,note in ev.items():
   post=g['posts'][j-1];l=a[j-1];z=a[j]-4 if j<len(a)else 332
   if tid==759582:assert post['pid']==L[j]
   if tid!=759582 or j!=9:assert post['uid']==111754 and n[l].startswith('bart 于 ')
   yield [K,tid,j,post['pid'],post['post_time'],n[l].split(' 于 ')[0],l,z,sha(post['content'].encode()),note,url(tid,l,z)]
def check(v,p,o,d,t,r,full):
 c=p/'sources/cloud';here=Path(__file__).resolve().parent
 def evidence(key,h):return read(here/('life-'+key+'-338.csv'),h)
 lines=evidence('lines','43d411b4b22110718af0c68eef4a049fcb49f320fff346c9d69f2914a14ae743')
 posts=evidence('posts','e9d87973bc979ec9e70bfad61a4601bc4cb0256ec7c21e9b1d951d5051335495')
 versions=evidence('editions','9ab5b50a2339b526d7b4ee516f4538618192a9f905dbf466044107c608a72f07')
 def sel(f,k=K):return [r for r in read(f)if r['编号']==k]
 def one(f,k=K):
  row,=sel(f,k);return row
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  toc=sel(d/'目录.csv');annex=sel(d/'附录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  toc=sel(c/'chapters-338.csv');annex=sel(c/'annex-338.csv')
  for f in ('catalog','ready'):
   q=one(c/(f+'.csv'))
   assert q['存本SHA256']==H and q['来源']==SRC and q['署名']=='举个栗子'and q['作品']=='挣扎的一生'
  q=one(c/'text/index.csv');assert q['选本SHA256']==H and q['来源']==SRC
  prod=one(p/'production/list.csv');assert prod['版本指纹']==H[:12]and prod['作品']=='挣扎的一生'
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt','002.txt']
 ed=[(fs/f'{i:03}.txt').read_bytes()for i in (1,2)]
 assert b==b''.join(ed)and sha(b)==H and count(b)==2509 and len(norm(b.decode()))==2242
 assert [len(z.splitlines())for z in ed]==[47,62]and len(b.splitlines())==109
 orig=restore040(b);assert sha(orig)==B0 and count(orig)==2524 and revision(orig)==ed
 old=orig.splitlines(keepends=True)
 assert [sha(b''.join(x))for x in [old[:50],old[50:]]]==[q['SHA256']for q in sel(c/'chapters-040.csv')]
 assert one(c/'review-040.csv')['存本SHA256']==B0
 assert [x['存本SHA256']for x in versions]==[B0,H,W0,sel(c/'chapters-030.csv','2341')[0]['SHA256']]
 assert any(q['SHA256']==W0 and q['对照']=='前次选篇05'for q in sel(c/'witnesses-016.csv'))
 assert len(lines)==59 and sum(q['校记']=='一致'for q in lines)==50 and sum(q['原楼引注']=='注'for q in lines)==20
 assert len(posts)==13 and set(r['发文号']for r in posts if r['北朝题号']=='759582')==set(map(str,L.values()))
 same(list(dirs(ed)),toc)
 assert len(annex)==1 and annex[0]['SHA256']==A0==one(c/'annex-040.csv')['SHA256']
 assert annex[0]['来源']==url(TID,300,302)and annex[0]['非空白字符']=='93'
 x=['']+b.decode().splitlines()
 assert len(set(x[1::2]))==55 and all(z.count(a)==z.count(e)for z in x for a,e in ['（）','“”','《》'])
 assert x[1].startswith('注意，') and '操场上看到朵朵'in x[29] and x[33].startswith('钱朵朵等')and x[109]=='总归……是毕业了啊。'
 assert '尚羽社会实践'in x[95]and '550澳元'in x[91]and '但贩卖武器谨慎了很多'in x[63]
 assert not re.search('卓小敏|[□*�]|唱|歌',b.decode())
 for z in lines:
  if z['新338行']:assert sha(x[int(z['新338行'])].encode())==z['北朝行SHA256']
  if z['旧040行'].isdigit():assert sha(old[int(z['旧040行'])-1].strip(b'\n'))==z['旧行SHA256']
 y=None;att=None;h=None
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/338'/K
  h=readpost(folder)
  for j,raw in h.items():assert sha(raw)==next(q['原楼HTML_SHA256']for q in posts if q['发文号']==str(L[j]))
  selected,att,src=texts(h)
  assert selected==ed and src==(folder/'00 存本.txt').read_bytes()and sha(src)==RAW
  assert '08:22 编辑'in h[3].decode()and '20澳元'in h[22].decode()
  same([ann(att)],annex)
  olddir=v/'cloud/040/2440'
  assert orig==(olddir/'02 整理正文.txt').read_bytes()and att==(olddir/'附录/001.txt').read_bytes()
  assert b''.join((olddir/f'分章/{i:03}.txt').read_bytes()for i in [1,2])==orig
  y=(olddir/'对照/旧页.txt').read_bytes();assert sha(y)==O0
  witness=(v/'cloud/016/2440/版本/前次选篇05.txt').read_bytes()
  assert sha(witness)==W0 and count(witness)==842 and (''.join(extract(h[1]))+'\n').encode()==witness
  other=(v/'cloud/030/2341/分章/001.txt').read_bytes()
  assert sha(other)==versions[-1]['存本SHA256']and count(other)==516
  assert all(m in witness.decode()for m in ('巴达维亚','次年遭到刺杀','46岁'))
  assert all(m in other.decode()for m in ('伦敦','1670年','50岁'))
  assert longest(norm(witness.decode()),norm(other.decode()))==(203,229,46)
 if o:
  y=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/挣扎的一生.txt'])
  assert sha(y)==O0
  link=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/尚羽元老寄给萧子山关于土地改革的信.txt'])
  assert sha(link)=='78b77b2eb5a3fd83858c8649d27f5a9d50786917e2b1f6ae7aff1ce5ee457d04'
  assert b'bart'in link and '举个栗子'in link.decode()
 if y:
  page=['']+y.decode().splitlines()
  assert '举个栗子'in page[16] and '38460628'in page[17]and '38485466'in page[18]
  assert '未完结'in page[27]and '巴达维亚领事'not in y.decode()
 if t:
  ns={tid:md(t,tid)for tid in EVENTS};n=ns[TID]
  if not att:att=packed([n[j].lstrip('> ').strip()for j in (300,302)])
  if y:same(list(pair(n,ed,att,page)),lines)
  assert '卓小敏是男孩'in n[148]and '已修改'in n[162]and '20澳元'in n[332]
  assert '挣扎的一生'in ns[763205][142]and '铁定要弃'in ns[763205][142]and '弃了'in ns[757873][946]
  if v:assert ns[779150][16:31]==other.decode().strip().splitlines()
  if r:
   gs=allposts(r);same(list(events(gs,ns)),posts)
   h={j:gs[TID]['posts'][j-1]['content'].encode()for j in (1,3,6,17,18,19,22)}
   assert texts(h)[:2]==(ed,att)
   for j in M:assert parse(h[j])==[n[i].lstrip('> ').strip()for k,i in northmap(n)if k==j]
   assert '已修改'in gs[TID]['posts'][9]['content']
   assert '两个坑铁定要弃'in gs[763205]['posts'][5]['content']
 print('2440 两件2509字及040两件2524字双向复原。', '私存原件与小传已核'if v else'','灰机旧页已核'if o else'','北朝四串13帖已核'if r else'')
if __name__=='__main__':
 import argparse
 if not __debug__:raise SystemExit('须启用断言')
 p=argparse.ArgumentParser(description='私存库 补遗库 [原书库 [暂存分书目录]]，纯公库用 - .')
 for q in ['private','public']:p.add_argument(q,type=Path)
 for q in ['original','stage']:p.add_argument(q,nargs='?',type=Path)
 p.add_argument('--north',type=Path);p.add_argument('--thread',type=Path)
 p.add_argument('--all',action='store_true');a=p.parse_args()
 def path(d):return None if str(d)=='-' else d
 assert not a.all or path(a.private)
 assert not a.thread or a.north
 check(path(a.private),a.public,path(a.original),a.stage,a.north,a.thread,a.all)
