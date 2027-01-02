"""python3 check-links-449.py 公库 私库 北朝"""
from pathlib import Path
import json,sys,subprocess,hashlib,re,csv,io,html
if not __debug__:raise SystemExit('需要启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(x):return ''.join(x.split())
def build(p,v,n,d,make=False):
 def table(f,h,rows):
  a=io.StringIO();w=csv.writer(a,lineterminator='\n');w.writerow(h.split());w.writerows(rows);b=a.getvalue().encode('utf-8-sig')
  path=f+'-449.csv'
  if make:(d/path).write_bytes(b)
  else:assert (p/'sources/cloud'/path).read_bytes()==(d/path).read_bytes()==b
 a=list(csv.DictReader((p/'sources/parts.csv').open(encoding='utf-8-sig')))
 out=[];req=[]
 for i,r in enumerate(a,2):
  k=r['编号'];u=r['定位']
  if k not in ('S0476','S0491','S0680'):continue
  if k!='S0680':q='https://lgqmonline.top/forum.php?mod=viewthread&tid='+u.split('-')[1]
  elif r['类型']=='出处':q=u.split('#')[0]
  else:q=''
  if q:req.append((k,q))
  out.append([k,i,r['类型'],r['序号'],r['题名'],u,len(req)-1 if q else '', '题注非正文' if k=='S0680' else '未取稿'])
 assert len(out)==16 and len(set(req))==13
 table('entry','编号 分帖表行 类型 顺序 题录 定位 查询号 结论',out)
 rr=[]
 for i,(k,u) in enumerate(req):
  b=(d/f'records/{i}.json').read_bytes();x=json.loads(b);z=x['response']
  assert k==x['k'] and u==x['u']==z['url'] and z['timestamp']=='20261231'and z['archived_snapshots']=={}
  rr.append([k,i,u,x['time'],z['timestamp'],'本次未返回快照',sha(b)])
 table('receipts','编号 查询号 查询网址 查询时间 目标日期 结果 回执SHA256',rr)
 results=json.loads((d/'queries.json').read_bytes());assert len(results)==7
 mirrors=json.loads((d/'mirrors.json').read_bytes());assert set(u for u,h in mirrors)==set(u for *_,urls in results for u in urls)
 table('search','编号 GitHub检索式 返回条数 本项目外文件数',[[k,q,num,len(urls)]for k,q,num,urls in results])
 notes=[]
 for i,(u,h) in enumerate(mirrors):
  b=(d/f'对照/{i}.md').read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h
  lines=b.decode().splitlines()
  hits=[j for j,t in enumerate(lines,1) if '元老院会议记录' in t]
  assert hits==([89,91]if i==3 else [78,79])
  for j,l in enumerate(hits,1):
   assert ('扩张方向和利用降人','珠三角手工业升级')[j-1]in lines[l-1]
   notes.append(['S0680',j,u+'#L'+str(l),h,sha(b),'第72节作者注'])
 table('references','编号 系列序号 引用位置 Git对象 文件SHA256 判断',notes)
 rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
 raw=subprocess.check_output(['git','-C',n,'show',rev+':content/beichao/43036.md']).decode().splitlines()
 th=json.loads((d/'对照/43036.json').read_bytes());assert th['tid']==43036 and th['author']==8897
 pages=[];assert '废除此两章'in raw[33];t=v/'cloud/023/2623'
 for i,(floor,l,r,title)in enumerate([(2,44,62,'人物介绍'),(31,360,398,'造枪造炮'),(75,960,1004,'发文的艺术'),(87,1146,1182,'契约纠纷'),(95,1302,1328,'吞并白沙'),(164,2496,2554,'汤梦龙露脸'),(99,1386,1452,'飞云夜谈'),(140,2048,2088,'烽火处处')]):
  y=th['posts'][floor-1];pid=y['pid'];assert y['uid']==8897
  line=min(22+2*i,34);assert f'pid={pid}&'in raw[line-1] and title in raw[line-1] and str(pid)in th['posts'][0]['content']
  a=clean(''.join(raw[l-1:r]));b=clean(html.unescape(re.sub('<[^>]*>','',y['content'])))
  assert b.endswith(a)
  if i<6:
   fn=f'{i+1:03d}.txt';c=(t/'分章'/fn).read_bytes();assert c==(p/'sources/cloud/text/2623/chapters'/fn).read_bytes() and clean(c.decode())==a
  else:
   c=(t/'附录'/f'{i-4:03d}.txt').read_bytes();assert clean(c.decode()).endswith(a)
  pages.append(['2623',title,line,floor,pid,y['uid'],y['post_time'],len(a),sha(a.encode()),sha(c),'正文' if i<6 else '作者废稿附存',f'https://github.com/lzjluzijie/beichao/blob/{rev}/content/beichao/43036.md#L{l}-L{r}'])
 table('qiong','编号 作者目录题 目录行 原楼 发文号 作者号 发文时间 去空白正文字 正文去空白SHA256 存件SHA256 去向 对照位置',pages)
 print('449 核合16个位置、13份回执、7组检索、5本10条题注、琼山6篇及2篇废稿')
if __name__=='__main__':
 p,v,n=map(Path,sys.argv[1:]);build(p,v,n,v/'cloud/449')
