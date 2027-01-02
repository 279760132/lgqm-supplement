"""核对北朝715499规划和实际存稿。参数为补遗根、私存根，可追加北朝库、镜像库及北朝逐帖包。"""
from pathlib import Path
import re,json,sys,csv,hashlib,subprocess,gzip,html,io
if not __debug__:raise SystemExit('请启用断言')
p,v=map(Path,sys.argv[1:3]);c=p/'sources/cloud';make=__name__=='__assemble__'
d=Path('study424')if make else c
b=(d if make else v/'cloud/424')/'records'
def sha(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def plain(x):return ''.join(x.split())
def emit(name,keys,ls):
 f=d/(name+'-424.csv');s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(keys.split());w.writerows(ls)
 z=s.getvalue().encode('utf-8-sig')
 if make:f.write_bytes(z)
 assert z==f.read_bytes()
 print(name,len(ls))
def table(f):return list(csv.DictReader((c/f).open(encoding='utf-8-sig')))
def read(f):return (b/f).read_text().splitlines()
base='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';mirror='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def url(t,a,z):return f'https://github.com/lzjluzijie/beichao/blob/{base}/content/beichao/{t}.md#L{a}-L{z}'
murl=f'https://github.com/lzjluzijie/lgqm-sjk/blob/{mirror}/content/9025/715499.md'
n=read('715499.md');m=read('9025-715499.md')
x=json.loads((b/'715499.json').read_bytes());assert x['tid']==715499 and x['author']==108034 and len(x['posts'])==x['post_count']+1==25
ps=[a for a in x['posts'] if a['uid']==108034]
assert [a['pid']for a in ps]==[10465746,10470525,12532633,12534424,12534448,12534489,12535092]
def clean(h):return html.unescape(re.sub('<[^>]*>','',re.sub('(?si)<blockquote.*?</blockquote>','',h))).strip()
z=plain(clean(ps[1]['content']))
raw=plain(''.join(n[125:188]))
assert raw==plain(''.join(m[117:180])) and '以上为简纲' in raw and raw in z
ix=[126,128,132,136,140,144,150,154,158,164,170,176,180,184,186]
chap=table('chapters-288.csv');assert len(chap)==2
sentences=[]
for i,(a,end)in enumerate(zip(ix,ix[1:]+[188]),1):
 num,name=re.fullmatch(r'(\d+)(.+)',n[a-1]).groups();assert int(num)==i
 e=end-2;assert plain(n[a-1])==plain(m[a-9])
 part=plain(''.join(n[a-1:e]));assert part in z
 state='仅提纲，未得正文'
 if i in (1,14):
  row=chap[0 if i==1 else 1]
  assert row['分件名']==name
  f=v/'cloud/288/S0924/分章'/(row['顺序'].zfill(3)+'.txt')
  assert sha(f.read_bytes())==row['SHA256']
  state='已存第288批分件'+row['顺序']
 elif i in (10,11):state='作者考虑并入前章，未获成稿'
 elif i==15:state='未获附录系列，不用后记附注代替'
 sentences.append(['S0924',10470525,i,name,state,a,e,sha(part),url(715499,a,e),murl+f'#L{a-8}-L{e-8}'])
emit('outline','编号 发文号 简纲序 作者条目 收存情况 起行 止行 归一段SHA256 北朝 镜像',sentences)
assert '东路军' in n[233] and '白' in n[233] and all(a in n[453]for a in ['东路军','前言','后记','还没露面','战史'])
anchors=[10,112,226,360,404,418,446]
data=[]
for a,j in zip(ps,anchors):
 assert n[j-1].startswith('btiger333 于 '+a['post_time'])
 end=next(i for i in range(j,len(n))if n[i]=='---------')
 while not n[end-1]:end-=1
 data.append(['S0924',715499,a['pid'],a['post_time'],j,end,sha(a['content']),url(715499,j,end)])
for a,j,end in zip(json.loads((b/'east.json').read_text()),[1892,2232],[1900,2244]):
 assert a['uid']==108034 and '东路军' in clean(a['content'])
 data.append(['2644',779977,a['pid'],a['post_time'],j,end,sha(a['content']),url(779977,j,end)])
emit('outline-posts','编号 主题 发文号 日期 起行 止行 原始HTML指纹 来源',data)
def posts(f):
 own=[];count=0
 for ln in gzip.open(f):
  x=json.loads(ln)
  if x['tid']==715499:assert ln==(b/'715499.json').read_bytes()
  for a in x['posts']:
   if a['uid']!=108034:continue
   s=clean(a['content']);hits=re.findall('东路军|右路军|前言|后记|南澳|与光辉同在|绝地的英雄',s)
   own.append([x['tid'],a['pid'],a['post_time'],len(plain(s)),'、'.join(hits),sha(a['content'])])
 assert len(own)==223 and len(set(x[0]for x in own))==93 and {x[0]for x in own if x[4]}=={714962,715499,779977}
 emit('outline-author','主题 发文号 日期 去引用非空白字符 主题命中 原始HTML指纹',sorted(own))
if len(sys.argv)>3:
 for repo,ref,path,fn in [(sys.argv[3],base,'beichao/715499','715499.md'),(sys.argv[4],mirror,'9025/715499','9025-715499.md')]:
  assert subprocess.check_output(['git','-C',repo,'show',ref+':content/'+path+'.md'])==(b/fn).read_bytes()
 w=subprocess.check_output(['git','-C',sys.argv[3],'show',base+':content/beichao/779977.md']).decode().splitlines()
 for j in (1900,2244):assert '东路军' in w[j-1]
 posts(sys.argv[5])
else:assert len(table('outline-author-424.csv'))==223
look=json.loads((b/'search.json').read_text())
assert [len(r['links']) for r in look]==[6,2,2,0]
emit('outline-search','检索式 返回数 命中主题',[[r['query'],len(r['links']),'、'.join(sorted(set(Path(x).stem for x in r['links'])))or'未命中']for r in look])
print('715499 三份同源记录，十五项提纲，两件已存')
