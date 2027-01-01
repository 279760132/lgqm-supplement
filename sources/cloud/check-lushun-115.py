"""第115批 S0033，离线比对底本、旧目、分章与异本。仅打印汇总。"""
import csv,hashlib,io,sys,subprocess,unicodedata,re
from pathlib import Path
from collections import Counter
from urllib.parse import quote
AUTHOR='e85b5ff40ed8fd6ae999b881cda35a537f91e742'
OLD='bc991e31c56c43112a0ede18f6d72626c65d6214'
BASE='https://github.com/gao-cai-sheng/lushunkou-writing/blob/'+AUTHOR+'/'
ON='01_正文与草稿/线上版合集.md'
RW='01_正文与草稿/草稿 重构版.md'
AG='05_考据与参考资料/农业潜力.md'
SH='05_考据与参考资料/东北地区油页岩开采条件评估.md'
HAND='00_项目总览/handoff_50章之后.md'
HASH={ON:'38e3c82a80e7fc38682239038fcca2a1d4ed82ba760440e11578ca44cb52fdac',RW:'961f755e6bd60e618c86dbda315a5f2c4d65d38e2f8adad80f7bdb7300d92f71',AG:'60e8f602ff0fa589371001d8becfd846e806bbdebbf692a8db981f9fc3316590',SH:'8d1b4cf644b7266786ad1741e56b2cb9d4f22726b605f605bf4d8997f68a2503'}
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def size(b):return len(''.join(b.decode().split()))
def pack(s):return ('\n\n'.join(s)+'\n').encode()
def table(rows):
 b=io.StringIO();csv.writer(b,lineterminator='\n').writerows(rows)
 return b.getvalue().encode()
def link(f,a,b):return BASE+quote(f)+'#L'+str(a)+'-L'+str(b)
def cn(n):
 s='零一二三四五六七八九'
 return s[n] if n<10 else (s[n//10]if n>=20 else '')+'十'+(s[n%10]if n%10 else '')
def clean(s):
 s=s.strip().lstrip('\u200b').strip()
 if re.fullmatch(r'\\?-{3,}',s):return ''
 s=re.sub(r'\[([^\]\[]+)\]\(https?://[^\) ]*\)',r'\1',s)
 s=s.removeprefix('## ').removeprefix('- ').replace('\\*','').replace('*','').strip()
 assert '://'not in s and '\\'not in s
 return s
def punct(f,i,s):
 if f==ON:
  if i==57:s=s.replace('“博格达汗”','‘博格达汗’')
  if i==61:s+='”'
  if i==256:s='“'+s.replace('山东王’','‘山东王’')
  if i==766:s=s.replace('“白萨满”。','‘白萨满’。”')
  if i in (6746,6794,6816,6834,6838,6844,6846,6848):
   ch=iter('“”'*3);s=''.join(next(ch)if c in '“”'else c for c in s)
 if '"'in s:
  assert not s.count('"')%2
  ch=iter('“”'*s.count('"'));s=''.join(next(ch)if c=='"'else c for c in s)
 return s
def quoted(text):
 stack=[]
 for c in text:
  if c in '“‘《（【':stack.append(c)
  if c in '”’》）】':assert stack and stack.pop()==dict(zip('”’》）】','“‘《（【'))[c]
 assert not stack
def derive(author,pub):
 src={f:git(author,AUTHOR,f)for f in HASH}
 assert {f:sha(b)for f,b in src.items()}==HASH
 hand=git(author,AUTHOR,HAND).decode()
 assert '第1-57章'in hand and '第45-64章'in hand and '第65章'in hand
 old=[r for r in csv.DictReader(io.StringIO(git(pub,OLD,'sources/parts.csv').decode('utf-8-sig')))if r['编号']=='S0033']
 assert [int(r['序号'])for r in old]==list(range(1,60)) and all('ptid=21021&pid='in r['定位']for r in old)
 d={f:['']+src[f].decode().splitlines()for f in src}
 assert 'gaocaisheng'in d[SH][3] and '东北亚地区农业发展能力及人口承载力'in d[AG][1]
 s=d[ON][790]
 assert len(s)==254 and s[183]=='‘'and s[200]=='’'and s[201]=='，'and s[166]=='。'
 data={'对照/引唱定位.csv':table([['线上版行','起位','止位','原片段SHA256','处理'],[790,168,183,sha(s[167:183].encode()),'引唱提示'],[790,184,201,sha(s[183:201].encode()),'仅位置'],[790,202,202,sha(s[201:202].encode()),'承接逗号']])}
 d[ON][790]=s[:167]+s[202:]
 data['原件/线上版合集（引唱仅定位）.md']=('\n'.join(d[ON][1:])+'\n').encode()
 data['原件/草稿 重构版.md']=src[RW]
 data['附录/001 农业潜力.md']=src[AG]
 data['附录/002 东北地区油页岩开采条件评估.md']=src[SH]
 data['附录/特别篇 五年规划纲要草案.md']=('\n'.join(d[ON][3495:4157])+'\n').encode()
 hist=[['编号','分支','章号','章题','原始起行','原始止行','有效字符','逐件SHA256','归一SHA256','来源']]
 edits=[['分支','章号','原行','整理行','存本段SHA256','整理段SHA256']]
 labels={};chapter={};bounds={};info=[];changes=[]
 for f,prefix,branch,first,last in ((ON,'','线上版',1,57),(RW,'重构版/','重构版',45,64)):
  t=d[f]
  heads=[i for i,s in enumerate(t)if re.match(r'^[# *]*第[一二三四五六七八九十]+章',s) and not(f==ON and 3495<=i<=4159)]
  assert len(heads)==last-first+1 and heads[0]==1
  heads.append(len(t));batch=[];baseline=[]
  for index,no in enumerate(range(first,last+1)):
   a,b=heads[index],heads[index+1]-1
   if f==ON and no==32:b=3491
   while not t[b].strip():b-=1
   title=clean(t[a])
   assert title.startswith('第'+cn(no)+'章')
   labels[f,no]=title;bounds[f,no]=(a,b)
   if f==ON:info.append([a,b,0,0,title])
   part=[]
   for i in range(a,b+1):
    x=clean(t[i])
    if not x:continue
    y=punct(f,i,x);assert norm(x)==norm(y)
    if x!=y:
     record=[branch,no,i,2*len(batch)+1,sha(x.encode()),sha(y.encode())]
     edits.append(record)
     if f==ON:changes.append(['S0033']+record[1:])
    baseline.append(x);batch.append(y);part.append(y)
   quoted(''.join(part))
   bts=pack(part)+(b'\n' if no<last else b'')
   data[prefix+'分章/'+f'{no:03}.txt']=bts
   chapter[f,no]=norm(''.join(part[1:]))
   hist.append(['S0033',branch,no,title,a,b,size(bts),sha(bts),sha(norm(bts.decode()).encode()),link(f,a,b)])
  data[prefix+'00 存本.txt']=pack(baseline)
  data[prefix+'02 整理正文.txt']=pack(batch)
  assert b''.join(data[prefix+'分章/'+f'{j:03}.txt']for j in range(first,last+1))==pack(batch)
  assert max(Counter(norm(x)for x in batch if len(norm(x))>=30).values())==1
  assert norm(''.join(batch))==norm(''.join(baseline))
 data['对照/标点.csv']=table(edits)
 data['对照/章节.csv']=table(hist)
 positions=[['编号','旧序','来源题名','原定位','线上版章号','重构版章号','核查','参考位置']]
 for no,r in enumerate(old,1):
  a=b='';u='';s=r['题名']
  if no==33:
   note='提纲未见，游戏文档不替代'
  elif no<=56:
   k=no-int(no>33);a=k if k<52 else {52:53,53:55}.get(k,'')
   b=({45:45,46:46,47:47,48:48,49:52,50:53,52:55,53:56,54:57,55:58}).get(k,'')
   if a:
    title=labels[ON,a]
    assert s.split(' ',1)[1]==title.split(' ',1)[1],(no,s,title)
    note='全题一致'if title==s else '同题移号'
    u=link(ON,*bounds[ON,a])
   else:
    note='仅重构同题，移号'if k==54 else '仅重构近题，关系待核'
    u=link(RW,*bounds[RW,b])
   if b and k!=55:assert s.split(' ',1)[1]==labels[RW,b].split(' ',1)[1]
  else:
   f,x,y,note={57:(ON,3495,4156,'规划内六章，另存'),58:(AG,1,442,'附录同题，含图片定位'),59:(SH,1,3,'附录同题，见发帖编辑署名')}[no]
   u=link(f,x,y)
  positions.append(['S0033',no,s,r['定位'],a,b,note,u])
 data['对照/官坛旧目.csv']=table(positions)
 return data,info,changes,chapter
def align(chapter):
 # 去掉题头，跨分支找长度至少十五的最长连续归一片段
 from collections import defaultdict
 gram=defaultdict(list);pairs={}
 for i in range(1,58):
  s=chapter[ON,i]
  for j in range(len(s)-14):gram[s[j:j+15]].append((i,j))
 for b in range(45,65):
  y=chapter[RW,b]
  for q in range(len(y)-14):
   for a,p in gram.get(y[q:q+15],()):
    x=chapter[ON,a]
    if q and p and x[p-1]==y[q-1]:continue
    length=15
    while p+length<len(x) and q+length<len(y) and x[p+length]==y[q+length]:length+=1
    if length>pairs.get((a,b),(0,))[0]:pairs[a,b]=(length,p+1,q+1)
 result=[['线上版章号','重构版章号','线上归一字数','重构归一字数','线上起位','重构起位','最长连续归一字数','归一全文相同']]
 for (a,b),(length,p,q)in sorted(pairs.items()):
  x=chapter[ON,a];y=chapter[RW,b]
  result.append([a,b,len(x),len(y),p,q,length,'是'if x==y else '否'])
 assert [(r[0],r[1])for r in result if r[-1]=='是']==[(45,45),(46,46),(47,47),(48,48),(49,52),(50,53)]
 return table(result)
if __name__=='__main__':
 if len(sys.argv)not in (3,4):sys.exit('用法：python3 check-lushun-115.py 作者库 补遗库 [私存S0033目录]')
 data,info,changes,chapter=derive(*sys.argv[1:3])
 assert align(chapter)==Path(__file__).with_name('lushun-overlap-115.csv').read_bytes()
 for f in ('章节','官坛旧目'):
  assert data['对照/'+f+'.csv']==Path(__file__).with_name('lushun-'+('chapters'if f=='章节'else'positions')+'-115.csv').read_bytes()
 source=Path(__file__).with_name('lushun-files-115.csv')
 rows=list(csv.DictReader(io.StringIO(source.read_text())))
 assert len(rows)==len(data) and {r["相对路径"]for r in rows}==set(data)
 for row in rows:
  p=row['相对路径'];b=data[p]
  assert sha(b)==row['SHA256'] and str(size(b))==row['非空白字符']
  if len(sys.argv)==4:assert (Path(sys.argv[3])/p).read_bytes()==b,p
 print('S0033 旧位59、线上57、重构20、附件3、文件',len(data),'线上非空白',size(data['02 整理正文.txt']),'重构非空白',size(data['重构版/02 整理正文.txt']))
