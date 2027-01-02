from pathlib import Path
import html,json,gzip,csv,hashlib,subprocess,re,unicodedata
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def write(p,data):
    with p.open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(data)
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
def project(body,private,CHILD):
    import collections,bisect
    lib=private/'library/临高启明同人底稿总集'
    archive=read(lib/'底稿索引.csv')
    s=norm(body.decode());bounds=[];total=0
    for u in body.decode().splitlines():
        total+=len(norm(u));bounds.append(total)
    assert total==len(s)
    hits={s[i:i+8]for i in range(len(s)-7)}
    stats=collections.defaultdict(lambda:[0,0,0,0])
    result=[]
    for r in archive:
        k=r['卷号'];stats[k][0]+=1
        if not r['文件']:continue
        b=(lib/r['文件']).read_bytes()
        assert sha(b)==r['SHA256']
        stats[k][1]+=1
        y=norm(b.decode('utf-8-sig'))
        if not any(y[i:i+8]in hits for i in range(0,len(y)-7,8)):continue
        a,z,m=longest(s,y)
        if m<15:continue
        result.append([CHILD,k,r['原序'],r['篇名'],a,z,m,bisect.bisect_right(bounds,a)+1,bisect.bisect_right(bounds,a+m-1)+1,sha(s[a:a+m].encode()),sha(b)])
        stats[k][2]+=1;stats[k][3]=max(stats[k][3],m)
    return result,stats
def url(t,i,j):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{t}.md#L{i}-L{j}'
def extract(b):
 h=re.sub(r'(?is)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',b.decode())
 return [x.strip()for x in html.unescape(re.sub(r'<[^>]*>','',h)).splitlines()if x.strip()]
def packed(x):return ('\n\n'.join(x)+'\n').encode()
K='S0944'
BOOK='大髡国中央部委机构改革（回帖拟题）'
TARGET=url('33847',2046,2086)
H='a6caee6e03e044c43fcad6359edeb97b490d6cb13aa4212b797bb8bf6d4e3ea9'
RH='6d745b220ffce2d7af038bd1747aab1538185c73b51b45727139c8f091cd643a'
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
SAME='2306 2385 2650 2677 2718 2751-02 2763 2829 2839 2852 2854 N0054 N0074 S0785'.split()
OPEN=['2390','2390-01','2182',*SAME]
PRIOR={'2390-02':'049','2449':'022','2632':'027','N0077':'049'}
def refs(b,c,v,o):
 t=norm(b.decode());cat={r['编号']:r for r in read(c/'catalog.csv')}
 def one(k,title,author,z):
  s=norm(z.decode('utf-8-sig'));a,d,m=longest(t,s)
  return [K,k,title,author,sha(z),len(s),a,d,m,sha(t[a:a+m].encode())]
 for k in OPEN+(list(PRIOR)if v else[]):
  src=c/'text'/k/'manuscript.txt'if k in OPEN else v/'cloud'/PRIOR[k]/k/'02 整理正文.txt'
  z=src.read_bytes();r=cat[k]
  assert sha(z)==r['存本SHA256']
  if k in SAME or k in {'2449','2632','N0077'}:assert 'dby250'in r['署名']
  yield one(k,r['作品'],r['署名'],z)
 if v:
  lib=v/'library/临高启明同人底稿总集'
  r,=[r for r in read(lib/'底稿索引.csv')if r['卷号']=='2014'and r['原序']=='3']
  z=(lib/r['文件']).read_bytes()
  assert r['篇名']=='髡人'and sha(z)==r['SHA256']=='f3e27ea32e8d68e7f393c7766dedccc7469ce18ad48d024a05e364a489471072'
  yield one('2014#3',r['篇名'],r['署名'] if '署名'in r else r.get('作者',''),z)
 if o:
  z=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/弘光笔记.txt'])
  assert sha(z)=='de21e6ce3063547d4b7466355b8e901c05ae51a8c5487b5cdba5806acbc83af2'
  yield one('旧页2390','弘光笔记','tr19821201',z)
def para(b):
 remarks=['公文纪年与届次留X，叠字两次次保留','目标','原则','文主席解释四部次序','和平部','布武与和平','友爱部','保留在《决定》时、由会场中。现场欢呼','富裕部','与2182第八件连续同文15归一字','作者夹注留在段内','裁撤与当事人表态','启动与时限，闭合引语']
 for i,(s,note) in enumerate(zip(b.decode().strip().split('\n\n'),remarks,strict=True)):
  j=2062+2*i
  yield [K,716601,i+1,j,1+2*i,count(s.encode()),sha(s.encode()),note,url(33847,j,j)]
FRAME={59:'同署议论与接见设想',69:'同署历任名单',108:'同署议论与人物设想',117:'楼主前言被引，单留原位',118:'主选十三段，不含引用或编辑栏',124:'楼主回引起首，另发评论',158:'同署另题引唱，仅核原位指纹'}
def context(g,n,b):
 posts=g['posts']
 assert g['tid']==33847 and g['author']==7138 and g['post_count']==162 and len(posts)==163
 a=[i for i,s in enumerate(n)if ' 于 'in s and '发表了：'in s]
 assert len(a)==len(posts) and all(p['post_time']in n[i]for p,i in zip(posts,a))
 assert [j+1 for j,p in enumerate(posts)if p['uid']==5945]==[59,69,108,118,158]
 assert all(n[z].startswith('dby250 于 ')for z in [1156,1278,1912,2046,2756])
 assert 'pid=716265&amp;ptid=33847'in posts[117]['content'] and 'pid=716601&amp;ptid=33847'in posts[123]['content']
 assert '22:13 编辑'in n[2048] and '马督公'in n[2188]
 assert longest(norm(b.decode()),norm(n[2184]))==(0,0,47)
 for j,remark in FRAME.items():
  i=a[j-1];end=a[j]-4;x=posts[j-1];h=x['content'].encode()
  assert n[end+2].startswith('-----')
  if j==118:
   assert sha(h)==RH and packed(extract(h))==b==packed([n[i].strip()for i in range(2062,2087,2)])
  yield [K,33847,j,x['pid'],x['post_time'],n[i].split(' 于 ')[0],i,end,sha(h),remark,url(33847,i,end)]
def check(v,p,o,d,t,r,full):
 c=p/'sources/cloud';vp=Path(__file__).resolve().parent
 def evidence(key,h):return read(vp/('reform-'+key+'-318.csv'),h)
 prior=evidence('posts','00bff7f02d3f687735b49e7767879bdb7aca6f05de475a583639f1aa40544940')
 parts=evidence('lines','8f1cbbeaecaf0d3ca7f575670d37ef56c806be8b045c7088d640acc893d72b79')
 matches=evidence('project','eed1546bbf98170c5223266bdf3457e7b4cd1c5cfc9d73225968ebc273ff8177')
 def find(f):
  x,=[x for x in read(f)if x['编号']==K];return x
 prod={z['编号']:z for z in read(p/'production/list.csv')}
 for k,n in [('2390',7),('2854',3),('S0785',5),('N0054',2),('N0074',1)]:
  assert prod[k]['已生成音频']=='是'and f'{n}/{n}'in prod[k]['制作范围']
 if d:
  fs=d/'分章';b=(d/'02 整理正文.txt').read_bytes()
  meta=[find(d/'来源与校记.csv')];idx=find(d/'目录.csv')
 else:
  base=c/'text'/K;fs=base/'chapters';b=(base/'manuscript.txt').read_bytes()
  meta=[find(c/x)for x in ['catalog.csv','ready.csv']];idx=find(c/'chapters-318.csv')
  e=find(c/'text/index.csv');assert e['选本SHA256']==H and e['来源']==TARGET
  assert prod[K]['版本指纹']==H[:12]and prod[K]['作品']==BOOK
 assert all(z['署名']=='dby250'and z['作品']==BOOK and z['存本SHA256']==H and z['来源']==TARGET for z in meta)
 assert sorted(x.name for x in fs.glob('*.txt'))==['001.txt']
 assert b==(fs/'001.txt').read_bytes() and sha(b)==H and count(b)==1877
 assert [idx[x]for x in ['顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==['1',BOOK.split('（')[0],'1','25','1877',H,TARGET]
 s=norm(b.decode());u=b.decode().rstrip('\n').split('\n\n')
 assert len(u)==len(set(u))==13 and len(s)==1680 and len(b.splitlines())==25 and packed(u)==b
 assert not re.search('[*□�]|待续|未完|唱|歌',b.decode())
 assert u[0].count('X')==5 and '两次次'in u[0] and all('X'not in x for x in u[1:])
 assert all(z.count(left)==z.count(right)for z in u for left,right in ('《》','“”','（）'))
 assert [(i,j,longest(norm(x),norm(y)))for i,x in enumerate(u)for j,y in enumerate(u)if i<j and longest(norm(x),norm(y))[2]>=15]==[(1,10,(43,43,32))]
 assert s[146:178]==s[1410:1442]and '注：'in u[10]and '政务院裁撤'in u[11]and u[-1].endswith('四年完成。')
 same(list(para(b)),parts)
 assert prior[4]['原HTML_SHA256']==RH and prior[4]['来源']==TARGET and [r['发文号']for r in prior]==['678254','680208','714928','716265','716601','717631','741082']
 expected=[z for z in matches if z['对照编号']in OPEN or (v and z['对照编号']in [*PRIOR,'2014#3'])or(o and z['对照编号']=='旧页2390')]
 same(list(refs(b,c,v,o)),expected)
 assert len(matches)==23 and [(z['对照编号'],z['最长连续相同字数'])for z in matches if int(z['最长连续相同字数'])>=15]==[('2182','15')]
 shared=s[1311:1326]
 assert shared in norm((c/'text/2182/manuscript.txt').read_text().splitlines()[148])
 if o:
  y=subprocess.check_output(['git','-C',o,'show',BASE+':data/wikitext/元老院钦定课文集锦.txt']).decode().splitlines()
  assert shared in norm(y[210])
 if t:
  def md(k):return ['']+subprocess.check_output(['git','-C',t,'show',REV+':content/beichao/'+k+'.md']).decode().splitlines()
  n=md('33847');assert packed([x.strip()for x in n[2062:2087]if x.strip()])==b
  assert shared in norm(md('675445')[248])
  if r:
   if r.suffix=='.gz':
    with gzip.open(r)as f:g=next(z for x in f if b'716601'in x for z in [json.loads(x)]if str(z['tid'])=='33847')
   else:g=json.loads(r.read_bytes())
   same(list(context(g,n,b)),prior)
 if v:
  folder=d.parent/'raw'/K if d else v/'cloud/318'/K
  h=(folder/'716601.html').read_bytes()
  assert sha(h)==RH and packed(extract(h))==b==(folder/'00 存本.txt').read_bytes()
  rec=v/'records/audio'
  x,=[z for z in read(rec/'底稿对照.csv')if z['卷号']=='2014'and z['标题']=='髡人']
  assert x['SHA256']==matches[-2]['对照SHA256']
  for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
   raw=(rec/f).read_text()
   assert not any(z in raw for z in '中央部委机构改革 机构改革方案 政务院裁撤 716601 友爱部'.split()),f
  if full:
   hits,stats=project(b,v,K)
   assert [(x[1],x[2],x[4:9],x[9])for x in hits]==[('2182','1',[1311,3912,15,19,19],sha(shared.encode()))]
   assert sum(x[0]for x in stats.values())==3555 and sum(x[1]for x in stats.values())==3523
 print(K,'13段1877字，原注、文字、重句、引语核合，版本对照',len(expected),'组','私存原件已核'if v else'','北朝发文已核'if r else'','总集3523件已核'if full else'')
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
