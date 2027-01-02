"""417 北朝原发复核。传入私库、公库、旧书库、北朝备份、北朝原发JSONL压缩档。"""
import sys,io,csv,json,re,gzip,subprocess,hashlib,html,unicodedata,os
from pathlib import Path
from urllib.parse import unquote
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold()if c.isalnum()or c=='*')
def private(v,k):
 if k in ['2665','2294']:return next((v/'library').glob('*续校/*/'+k+' */02 正文.txt'))
 if k=='2378':return next((v/'library').glob('*补稿*/注记分离/2378 */04*txt'))
 return v/'cloud'/dict(zip(['2460-25','2776','2131'],['080','026','036']))[k]/k/'02 整理正文.txt'
def sha(s):return hashlib.sha256(s.encode()if isinstance(s,str)else s).hexdigest()
def git(r,p):return subprocess.check_output(['git','-C',r,'show',p]).decode()
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f';NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
spec={'2665':(784516,[559]),'2378':(683200,[219,269]),'2460-25':(671638,[155,405,527,555]),'2294':(781976,[115]),'2776':(777204,[51]),'2131':(109433,[])}
if not __debug__:raise SystemExit('请启用断言')
V,P,W,N,T=map(Path,sys.argv[1:]);C=P/'sources/cloud'
build=__name__=='__assemble__'
D=Path('study417') if build else C
query=D/'query' if build else V/'cloud/417/query'
def emit(name,cols,rs):
 f=D/(name+'-417.csv')
 h=io.StringIO();w=csv.writer(h,lineterminator='\n');w.writerow(cols.split());w.writerows(rs)
 b=h.getvalue().encode('utf-8-sig')
 if build:f.write_bytes(b)
 assert f.read_bytes()==b
catalog={r['编号']:r for r in read(C/'catalog.csv')}
ts={784516,683200,671638,781976,777204,107304,108125,109433,111799}
data={}
for line in gzip.open(T):
 if any(str(t).encode()in line for t in ts):
  r=json.loads(line)
  if int(r['tid'])in ts:data[int(r['tid'])]=r
assert set(data)==ts
links={};texts={};wiki={}
for k in spec:
 f=private(V,k);assert sha(f.read_bytes())==catalog[k]['存本SHA256']
 texts[k]=['']+f.read_text(encoding='utf-8-sig').splitlines()
 url=catalog[k]['来源'].split('#')[0]
 wp=unquote(url.split('/'+WR+'/')[1])
 wiki[k]=['']+git(W,WR+':'+wp).splitlines()
 for l in ([8]if k!='2131'else [10,12,14,16]):
  u=re.search(r'\[(https?://bbs\.north\S+)',wiki[k][l])[1]
  t=int(re.search(r'(?:thread-|tid=)(\d+)',u)[1]);assert t in ts
  links[t]=(k,u,url+'#L'+str(l))
assert set(links)==ts
rr=[];out=[];mapt={};seen=set()
for f in sorted(query.glob('*.json')):
 b=f.read_bytes();o=json.loads(b);u=o['url'];t=int(re.search(r'(?:thread-|tid=)(\d+)',u)[1]);k,src,ref=links[t]
 assert f.name.startswith(k) and o['archived_snapshots']=={}
 if u==src:kind='旧页原链';seen.add(t)
 elif t in (107304,109433):
  assert u==src.split('&page=')[0].replace('&extra=','')
  kind='仅保留主题号'
 else:
  p=int(re.search(r'thread-\d+-(\d+)-',u)[1])
  assert p>1 and u==src.replace('-1-',f'-{p}-')
  kind=f'按序推查第{p}页'
 if 'error'in o:
  assert t==784516 and u==src and o['error']['code']=='timeout'
  result='服务端超时'
 else:result='未返回快照'
 rr.append([k,t,f.stem,kind,ref,u,result,sha(b)])
assert seen==ts and len(rr)==17 and sum(x[-2]=='服务端超时'for x in rr)==2
emit('receipts','编号 主题 记录 查档方式 旧页出处 查档地址 结果 回执SHA256',rr)
def part(k,t,i,line,ml,wl=0,change='同文'):
 g=data[t];p=g['posts'][i-1]
 a=norm(texts[k][line]);b=a
 if change=='人数异文':b=a.replace('几十个','十多个');assert b!=a
 if change=='旧校字':b=a[:316]+'菲'+a[317:];assert a[316]=='非'
 h=norm(html.unescape(re.sub(r'<[^>]+>','',p['content'])))
 n=mapt.setdefault(t,['']+git(N,NR+f':content/beichao/{t}.md').splitlines()) if t not in mapt else mapt[t]
 by=next(j for j in range(ml,0,-1) if ' 于 '+p['post_time']+' 发表了' in n[j])
 assert b in h and b in norm(n[ml]),(t,i,line,ml,len(b))
 if wl:assert a in norm(wiki[k][wl]),(k,line,wl)
 ref=f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/{t}.md#L{by}-L{ml}'
 out.append([k,line,wl or '',t,i,p['pid'],p['uid'],n[by].split(' 于 ')[0],p['post_time'],ml,len(a),h.index(b)+1,a.count('*'),change,sha(a),sha(p['content']),ref])
for k,i,l,m,w,e in [('2665',42,559,364,706,'双星'),('2378',85,219,1178,305,'人数异文'),('2378',125,269,1860,359,'双星'),('2460-25',74,155,1822,0,'量词后疑脱'),('2460-25',84,405,2100,1909,'体积留位'),('2460-25',92,527,2270,2041,'动作留位'),('2460-25',93,555,2304,0,'旧校字'),('2294',1,115,28,202,'仅核末段范围'),('2776',1,51,64,103,'四星')]:
 part(k,spec[k][0],i,l,m,w,e)
for t,l,ms in [(107304,31,range(24,41,2)),(108125,51,[14,16,18,20,20]),(109433,63,range(24,41,2)),(111799,83,range(24,33,2))]:
 j=len(out)
 for pos,m in enumerate(ms):part('2131',t,1,l+2*pos,m)
 group=out[j:]
 assert all(x[11]+x[10]==y[11]for x,y in zip(group,group[1:]))
assert len(out)==37 and sum(x[12]for x in out)==8
emit('pages','编号 选本行 旧页行 主题 原档序 发文号 用户号 发帖署名 时间 北朝行 归一长 原字段归一起位 星数 事项 选本行归一SHA256 发文HTML字段SHA256 备份定位',out)
print('417，6份选本，37行，四篇28段连续，9主题，17份查档记录')
