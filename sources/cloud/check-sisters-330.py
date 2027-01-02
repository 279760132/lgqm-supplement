"""按固定发文核三件读本，去除说明后比较归一文本。"""
import json,hashlib,difflib,unicodedata,subprocess,re,html,sys,csv,io
from pathlib import Path
if not __debug__:raise SystemExit('需开启断言')
rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
path='content/beichao/127881.md'
url='https://github.com/lzjluzijie/beichao/blob/'+rev+'/'+path
def norm(x):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',x))
def text(x):return html.unescape(re.sub('(?s)<[^>]*>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',x))).strip()
def sha(t):return hashlib.sha256(t.encode() if isinstance(t,str) else t).hexdigest()
def table(h,l):
 s=io.StringIO();csv.writer(s,lineterminator='\n').writerows([h.split(','),*l]);return s.getvalue().encode('utf-8-sig')
def build(c,n,raw):
 d=c/'text/2506'
 md=subprocess.check_output(['git','-C',n,'show',rev+':'+path]).decode().splitlines()
 loc=[i for i,s in enumerate(md,1)if '发表了：'in s]+[len(md)+1]
 posts=json.loads(raw)['posts']
 assert len(loc)==len(posts)+1==315
 b=[p.read_bytes() for p in sorted((d/'chapters').glob('*.txt'))]
 assert len(b)==3 and b''.join(b)==(d/'manuscript.txt').read_bytes()
 assert sha(b''.join(b))=='3bada719958ad5f03285eb7303501961fcf8bf05a3cc51f5d05ce576a1443050'
 s=[norm(x.decode())for x in b]
 def ref(i):return url+f'#L{loc[i-1]}-L{loc[i]-1}'
 def pid(i):return posts[i-1]['pid']
 def get(i):return norm(text(posts[i-1]['content']))
 rr=[];z={};off=[0]*3
 for i,left,right in [(1,0,0),(8,0,0),(9,0,2),(10,0,2),(14,0,0),(19,29,13),(22,0,2),(26,28,0),(29,0,0),(31,0,0),(34,0,11),(35,0,0),(208,8,0),(278,31,0),(294,8,0)]:
  j=0 if i<278 else 1 if i==278 else 2
  x=z[i]=get(i)[left:len(get(i))-right];a=off[j];off[j]+=len(x)
  assert s[j][a:off[j]]==x,i
  who='海盗'if j==0 else 'Polonaise'
  assert md[loc[i-1]-1].startswith(who+' 于')
  rr.append(['2506',j+1,who,i,pid(i),left,right,a+1,off[j],len(x),sha(x),ref(i)])
 assert off==list(map(len,s))
 dup=[]
 for i,alt,j in [(22,[98],get(98)[4:]),(26,[24],get(24)[28:]),(26,[105],get(105)[32:]),(29,[113,114],get(113)[3:]+get(114)[4:]),(31,[116,117],get(116)[5:-3]+get(117)[4:]),(34,[160],get(160)[6:]),(35,[161],get(161)[6:])]:
  assert (j==z[i])==(i!=34),(i,alt)
  dup.append(['2506',pid(i),'、'.join(str(pid(q)) for q in alt),len(z[i]),len(j),'字面异文'if i==34 else '归一同文',sha(j),' '.join(ref(q)for q in alt)])
 dif=[];a=z[34];b=get(160)[6:]
 for op,i,j,x,y in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
  if op=='equal':continue
  dif.append(['2506',pid(34),pid(160),i,j-i,a[i:j],x,y-x,b[x:y],ref(34),ref(160)])
 assert len(dif)==8 and len(a)==1122 and len(b)==1046
 notes=[]
 for i,note in [(34,'原楼称词句标点调整'),(160,'指向34楼定稿'),(161,'指向35楼定稿'),(208,'求纠错版，非全书完结声明'),(235,'海盗答复待看正篇走向'),(241,'Polonaise提出代笔'),(245,'海盗欢迎接龙'),(247,'海盗再次回应'),(278,'Polonaise调整时间线、职务'),(294,'Polonaise续写第二次')]:
  r=posts[i-1];ed=re.search(r'于 ([\d:\- ]+) 编辑',r['content'])
  notes.append(['2506',md[loc[i-1]-1].split(' 于')[0],pid(i),r['post_time'],ed[1] if ed else '',note,ref(i)])
 assert [r['pid']for r in posts[294:] if r['uid']in [6100,70782]]==[4569544,4581572,4583447,4584712,4591223]
 return {'segments':table('编号,分件,署名,备份顺序,PID,排除头注归一字数,排除尾注归一字数,件内归一首位,件内归一末位,归一字数,归一SHA256,来源',rr),
 'variants':table('编号,取用PID,对照PID,取用归一字数,对照归一字数,对照结果,对照归一SHA256,出处',dup),
 'differences':table('编号,定稿PID,对照PID,定稿前字数,定稿段长,定稿归一字,对照前字数,对照段长,对照归一字,定稿出处,对照出处',dif),
 'notes':table('编号,署名,PID,发布时间,编辑时间,说明,出处',notes)}
if __name__=='__main__':
 c,v,n=map(Path,sys.argv[1:]);raw=(v/'cloud/330/2506/原帖.json').read_bytes()
 for k,b in build(c,n,raw).items():assert (c/f'sisters-{k}-330.csv').read_bytes()==b,k
 print('2506三件15帖及7组对照、8处异文核合')
