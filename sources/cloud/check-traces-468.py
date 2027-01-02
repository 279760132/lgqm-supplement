"""python3 check-traces-468.py 公库 私库 原库 北朝库 资料库"""
from pathlib import Path
import sys,hashlib,csv,json,re,subprocess,io
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def flat(s):return ''.join(s.split())
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def blob(p,rev,f):return subprocess.check_output(['git','-C',p,'show',rev+':'+f])
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def url(t,j):return f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/{t}.md#L{j}'
def run(p,v,w,n,m,d,make=False):
 c=p/'sources/cloud';root=d if make else c
 def table(f,h,rows):
  b=io.StringIO();a=csv.writer(b,lineterminator='\n');a.writerow(h.split());a.writerows(rows)
  z=b.getvalue().encode('utf-8-sig');path=root/(f+'-468.csv')
  if make:path.write_bytes(z)
  assert path.read_bytes()==z==(d/path.name).read_bytes()
 B={t:['']+blob(n,N,f'content/beichao/{t}.md').decode().splitlines()for t in (543288,571544,583818,613300,652460,753128)}
 A={t:['']+blob(m,M,f'content/9025/{t}.md').decode().splitlines()for t in (613300,652460)}
 source={r['pid']:(t,i,r) for t,i,r in json.loads((d/'posts.json').read_text())}
 links=[]
 for k,t,j,pid,word,note in [
 ('S0684',613300,154,7530478,'3697039630','目录第71，李华梅线续写'),
 ('S0684',613300,1648,8211017,'xiao19810307','主题署名，不合并账号'),
 ('S0684',543288,8072,6799895,'3697039630?pn=2','无头骑士谈船型，指第二页'),
 ('2311-02',571544,1312,6971089,'tid=543288','作者在杭州号设计讨论回链电力同人'),
 ('2311-02',543288,8688,6837061,'李华梅','电台基站与拆线说明'),
 ('2311-02',543288,8836,7181808,'3852190450','祁峰借鉴说明'),
 ('2311-02',583818,14,6688661,'单纯的元老提案','作者另说明体裁，不作续章'),
 ('2311-02',543288,8946,8208918,'没有问题','答复灰机收录，无续写'),
 ('2311-02',613300,1120,7530486,'3686462532','第552项为转帖，仍缺原帖')]:
  z,i,r=source[pid];assert z==t and word in B[t][j] and word in r['content'],(pid,j)
  if t in (543288,571544):assert r['uid']==7259
  if t==613300 and k=='S0684':assert '3697039630'in A[t][154 if j==154 else 1646]
  links.append([k,t,pid,r['post_time'],j,note,sha(r['content'].encode()),url(t,j)])
 table('branches','编号 帖号 发文号 时间 行 核对 发文SHA256 来源',links)
 assert '黑尔主义份子的梦想'in B[753128][594] and '附相关新闻'in B[753128][594]
 assert '赓少' in read(c/'editions-463.csv')[0]['署名']
 e=next(z for z in read(c/'catalog.csv')if z['编号']=='S0607')
 assert e['署名']=='gwg5201314' and '4224' in e['来源']
 for l,y in [(216,120),(902,686)]:
  assert all(x in B[652460][l]and x in A[652460][y]for x in ['再度增添的力量','南宫无敌'])
 raw=blob(w,W,'data/wikitext/再度增添的力量.txt')
 loc=next(x for x in read(c/'locations-095.csv')if x['编号']=='2192')
 assert sha(raw)==loc['旧页SHA256']
 a=['']+raw.decode().splitlines()
 assert a[244:268]==a[268:292] and len(flat(''.join(a[244:268])))==1743
 assert '终章'in a[26] and '和谐'in a[26]
 src=loc['来源'];ref=[]
 for num,j,h,t in [(1,14,364,'1334555342'),(4,16,384,'1338282292'),(5,18,118,'1341570837'),(6,20,122,'1342903581'),(7,22,120,'1344794206'),('终章',24,124,'1342623105')]:
  assert all(t in l for l in [a[j],B[613300][h],A[613300][h],source[7530478][2]['content']])
  ref.append(['2192',num,j,h,B[613300][h].split()[0],'http://tieba.baidu.com/p/'+t,src+'#L'+str(j),url(613300,h)])
 table('endlinks','编号 原章 旧页行 北朝行 目录序 原址 旧页 北朝',ref)
 docs=list((v/'library').glob('*/*/2192 */02 正文.txt'))
 assert len(docs)==2 and all(sha(z.read_bytes())==loc['原存本SHA256'] for z in docs)
 lines=[b'']+docs[0].read_bytes().splitlines(True);assert len(lines)==746
 verified=[]
 def index(i):return i+43+24*(i>=225)
 def clean(i):
  s=a[i]
  if s in ['<div style="padding-left:3em">','</div>']:return ''
  if i==774:s=s.replace(chr(39)*3,'')
  return flat(s.strip('= '))
 for x in read(c/'spans-095.csv'):
  if x['编号']!='2192':continue
  j,h=map(int,[x['起行'],x['止行']])
  z=b''.join(lines[j:h+1])
  assert sha(z)==x['SHA256']and len(flat(z.decode()))==int(x['非空白字符'])
  for i in range(j,h+1):assert clean(index(i))==flat(lines[i].decode()),i
  verified.append(['2192',x['序号'],j,h,index(j),index(h),x['非空白字符'],sha(z),('旧268至291与244至267重复，后组不重排'if j==163 else '旧774去加粗标记'if j==697 else '按标题及正文逐行核合'),src+f'#L{index(j)}-L{index(h)}'])
 assert len(verified)==7 and sum(int(z[6])for z in verified)==25647
 table('lastchapter','编号 原章 整理起 整理止 旧页起 旧页止 非空白字符 整理SHA256 对读 旧页',verified)
 receipts=[]
 for i,f in enumerate(sorted((d/'records').glob('*.json'),key=lambda x:int(x.stem))):
  b=f.read_bytes();r=json.loads(b);q=r['response']
  assert int(f.stem)==i and q['url']==r['u'] and q['archived_snapshots']=={}
  receipts.append([r['k']if i!=6 else 'TB3686462532',i,r['u'],r['time'],q['timestamp'],'本次未返回快照',sha(b)])
 table('receipts','编号 序 地址 时间 目标日期 结果 回执SHA256',receipts)
 search=[]
 for k,query,h,links in json.loads((d/'queries.json').read_text()):
  assert len(links)==h and all(u.split('/')[-1]in ('613300.md','652460.md')for u in links)
  search.append([k,query,h,'、'.join(u.split('/')[-1] for u in links)or '无','同一目录两种排印'if h else '未命中'])
 table('search','编号 检索式 返回数 文件 备注',search)
 print('468 核七章745行、六帖目录、九处回链及说明、查档',len(receipts),'次，检索',len(search),'组')
if __name__=='__main__':
 p,v,w,n,m=map(Path,sys.argv[1:]);run(p,v,w,n,m,v/'cloud/468')
