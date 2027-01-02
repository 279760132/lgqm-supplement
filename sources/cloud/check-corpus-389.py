"""核验第389批的全部存档指纹。位置参数为私存库和公开库。只在内存比较，不输出正文。"""
from pathlib import Path
from collections import defaultdict,Counter
import hashlib,sys,csv,io,unicodedata,json,re,subprocess
if not __debug__:raise SystemExit("须启用断言")
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def inventory(v,c):
 d=defaultdict(list)
 for f,r in json.loads((v/'inventory/library.json').read_text()).items():
  if f.endswith('.txt') and r[2]=='plain':d[r[1]].append(v/'library'/f)
 for p in (v/'cloud').glob('*/*/*.txt'):d[sha(p.read_bytes())].append(p)
 for p in (c/'text').glob('*/manuscript.txt'):d[sha(p.read_bytes())].insert(0,p)
 return d
def body(k,h,inv,v,c):
 if k=='S0261':
  a=[row for row in rows(c/'segments-085.csv')if row['编号']==k]
  assert len(a)==18 and [int(r['件次'])for r in a]==list(range(1,19))
  buf=b'\n'.join(inv[r['校后分件SHA256']][0].read_bytes()for r in a)
  method='第085批十八件合验'
 elif k=='2481-02':
  f,=v.glob('library/*总集/历史底稿/24xx/2481 *02 *txt')
  assert sha(f.read_bytes())=='ed378972fd00c9f78d42ccd4c4d32902efe269b80e81a51799521af458befe6a'
  skip=set(range(1,5))|set(range(223,247))|{1473,1474}
  buf=b''.join(x for i,x in enumerate(f.read_bytes().splitlines(True),1)if i not in skip)
  method='第048批原卷行界'
 else:
  assert inv[h],k
  buf=inv[h][0].read_bytes()
  method='整件核验'
 assert sha(buf)==h,k
 return buf,method
def entries(v,c,ref,chapters):
 inv=inventory(v,c)
 for k,h in ref:
  b,m=body(k,h,inv,v,c)
  yield k,'全件',h,m,b
 for r in chapters:
  k,h=r['编号'],r['SHA256']
  b,m=body(k,h,inv,v,c)
  assert len(''.join(b.decode().split()))==int(r['非空白字符'])
  yield k,r['次序'],h,'卷2013分篇核验',b
def run(v,p,d,build=False):
 c=p/'sources/cloud'
 def emit(name,header,rr):
  o=io.StringIO();w=csv.writer(o,lineterminator='\n');w.writerow(header.split());w.writerows(rr)
  buf=o.getvalue().encode('utf-8-sig');f=d/(name+'-389.csv')
  if build:f.write_bytes(buf)
  assert f.read_bytes()==buf,f
 ref=[(r['编号'],r['存本SHA256'])for r in rows(c/'catalog.csv')if r['存本SHA256']]if build else [(r['编号'],r['存本SHA256'])for r in rows(d/'corpus-389.csv')if r['范围']=='全件']
 chapters=[r for r in rows(c/'chapters.csv')if r['编号']=='S0631']
 a=[];groups=defaultdict(list)
 exclusions=[r for r in rows(c/'excluded.csv') if r['编号']=='S0631']
 assert len(exclusions)==len(chapters)==3
 title=[];extra=[];candidate=norm((c/'text/S0964/manuscript.txt').read_text())
 assert len(candidate)==246
 from difflib import SequenceMatcher
 for k,i,h,m,b in entries(v,c,ref,chapters):
  t=norm(b.decode('utf-8-sig'));z=sha(t.encode())
  if k=='S0631':
   r=chapters[int(i)-1];e=exclusions[int(i)-1];url=r['固定来源']
   ver,path=url.split('/blob/')[1].split('/',1)
   assert ver=='a5955c8580ea0aa213664d4cdf01647b434c0a67' and path.startswith('content/2013/')
   original=subprocess.check_output(['git','-C',p,'show',ver+':'+path])
   txt=norm(original.decode('utf-8-sig'));num=87+int(i)
   assert txt.endswith(t)and r['题名']in e['已核范围'] and e['证据'].endswith('p='+str(num))
   title.append([k,num,r['题名'],r['非空白字符'],h,sha(original),len(txt)-len(t),len(t),z,url,e['证据']])
  if k in ('S0261','2267','2378','S0762','S0377','2481-02','2533','S0631'):
   hit=SequenceMatcher(None,t,candidate,autojunk=False).find_longest_match()
   assert hit.size<15
   extra.append([k,i,h,len(t),hit.size])
  a.append([k,i,m,h,len(t),z]);groups[z].append((k,i,h))
 assert len(title)==3 and len(extra)==10
 emit('volume2013','编号 项目集次 题名 非空白字符 分篇SHA256 旧库页SHA256 归一前置字符 归一正文字符 归一SHA256 固定来源 项目记录',title)
 emit('crosscheck','编号 范围 存本SHA256 归一字符 与S0964最长归一同文',extra)
 emit('corpus','编号 范围 方法 存本SHA256 归一字符 归一SHA256',a)
 multi=[]
 for z,g in groups.items():
  if len(g)>1:
   for k,i,h in g:multi.append([k,i,h,z,'、'.join(t[0]for t in g if t[0]!=k)])
 emit('shared','编号 范围 存本SHA256 归一SHA256 同文编号',multi)
 print(len(ref),len(chapters),len(groups),Counter(x[2]for x in a),[x[0] for x in multi])
 base=d/'raw'if build else v/'cloud/389'
 rr=[]
 for i,(k,u,ts)in enumerate(json.loads((base/'entries.json').read_text())):
  b=(base/'查档'/f'{i}.json').read_bytes();o=json.loads(b)
  assert o['url']=='https://lgqmonline.top/'+u and o['timestamp']==ts and not o['archived_snapshots']
  rr.append([k,i,o['url'],ts,'未返回快照',sha(b)])
 emit('receipts','编号 回执号 查档地址 目标日期 结果 回执SHA256',rr)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),Path(__file__).parent)
