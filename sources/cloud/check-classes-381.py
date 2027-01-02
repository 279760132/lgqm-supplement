"""依次传入私库及公库，复核精文组篇三十题及试校。"""
import hashlib,csv,json,sys,re,io,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
V,P=map(Path,sys.argv[1:]);C=P/'sources/cloud'
build=__name__=='__assemble__'
D=Path('study381') if build else C
base=D/'raw'if build else V/'cloud/381'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=D/(name+'-381.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
from difflib import SequenceMatcher
k='S0289'
root,=V.glob('library/*官坛九辑/分书/S0289 *')
book=V/'cloud/013'/k
refs=[x for x in read(C/'chapters-013.csv') if x['编号']==k]
orig=[];selected=[];delta=[];rows=[]
for r in refs:
 i=int(r['顺序']);pid=r['发文号或分区']
 a,=(root/'分件').glob(f'{i:03} *.txt');a=a.read_bytes()
 b=(book/f'分章/{i:03}.txt').read_bytes()
 assert sha(a)==r['原分件SHA256'] and sha(b)==r['整理SHA256'] and i==len(orig)+1
 orig.append(a);selected.append(b)
 j=int(r['起行']);c=len(delta)
 for n,(s,t) in enumerate(zip(a.decode().splitlines(),b.decode().splitlines(),strict=True),j):
  if s==t:continue
  for kind,p,q,u,v in SequenceMatcher(None,s,t,autojunk=False).get_opcodes():
   if kind=='equal':continue
   delta.append([k,i,pid,n,p+1,s[p:q],u+1,t[u:v],sha(s.encode()),sha(t.encode()),r['来源']])
   if build:print(i,n,p+1,repr(s[p:q][:12]),repr(t[u:v][:12]))
 assert n==int(r['止行'])
 rows.append([k,i,pid,r['题名'],j,n,len(delta)-c,sha(a),sha(b),r['来源']])
b=b'\n'.join(selected)
assert len(rows)==30 and b==(book/'02 整理正文.txt').read_bytes() and sha(b)=='ad0f61167e2fc9d532320b85baf14191c265f62ac73837c83ade1de91ad6eecd'
assert b'\n'.join(orig)==(root/'02 校读正文.txt').read_bytes()
emit('classes-compare','编号 分件 发文号 合行 原起位 原字 整理起位 整理字 原行SHA256 整理行SHA256 来源',delta)
emit('classes-sections','编号 顺序 发文号 分题 起行 止行 差异段数 原稿SHA256 整理SHA256 来源',rows)
assert len(delta)==17 and {r[3] for r in delta}=={int(x['存本行']) for x in read(C/'edits-013.csv')if x['编号']==k}
assert all(set(z[5]+z[7])<=set('“”‘’')for z in delta)
s=b.decode().splitlines()
support=[]
for n,word in [(335,'注意到'),(357,'抬起头'),(369,'抬起头'),(497,'开设'),(567,'开设'),(1097,'抬起了头'),(1441,'注意到'),(1559,'注意到'),(1575,'一地'),(1595,'没注意到'),(1599,'注意到'),(1601,'注意到'),(2439,'没注意到'),(209,'重新收拾')]:
 t=s[n-1];pid,=[r for r in refs if int(r['起行'])<=n<=int(r['止行'])]
 support.append([k,n,pid['发文号或分区'],word,t.index(word)+1,sha(t.encode()),pid['来源']])
emit('classes-evidence','编号 合行 发文号 用例 起位 行SHA256 来源',support)
trials=[];alts=list(s)
for n,a,q,reason in [(93,'抬起来头','抬起了头','同篇1097同搭配，亦可作抬起头，不定改'),(115,'就以没流和','就没和','按师生对比试删两字，原句也可能缺词，不定改'),(173,'开始不同的课程','开设不同的课程','上文论课程配置，开设在本篇另用于店面，不作实证'),(207,'没注意的到','没注意到','同篇1595和2439同搭配，疑衍的'),(207,'撒了一点','撒了一地','209行写蹲下收拾，数量也可能很少，保留歧义')]:
 t=s[n-1];assert t.count(a)==1
 r=refs[2 if n<129 else 3];trial=t.replace(a,q)
 trials.append([k,r['发文号或分区'],n,n-int(r['起行'])+1,t.index(a)+1,a,q,reason,sha(t.encode()),sha(trial.encode()),r['来源']])
 alts[n-1]=alts[n-1].replace(a,q)
emit('classes-trials','编号 发文号 合行 分行 起位 原字 试校 判断 原行SHA256 单处试校行SHA256 来源',trials)
checks=[]
for i in (3,4):
 r=refs[i-1];j=int(r['起行'])-1;z=int(r['止行'])
 tmp=('\n'.join(alts[j:z])+'\n').encode()
 assert ('\n'.join(s[j:z])+'\n').encode()==selected[i-1]
 f=base/'试校'/f'{i:03}.txt'
 if build:f.write_bytes(tmp)
 assert f.read_bytes()==tmp
 checks.append([k,i,r['发文号或分区'],r['题名'],sha(selected[i-1]),sha(tmp),r['来源']])
emit('classes-readings','编号 顺序 发文号 分题 现选SHA256 合并试校SHA256 来源',checks)
print('381三十题原件、十七处引号、五处疑字及两个试校件核合')
