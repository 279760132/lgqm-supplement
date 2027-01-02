"""python3 check-sail-462.py 公库 私库 北朝备份 [原帖合集.gz]"""
from pathlib import Path
import csv,gzip,hashlib,html,io,json,re,subprocess,sys
if not __debug__:raise SystemExit('需启用断言')
K='2311-02'
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b).hexdigest()
def flat(s):return ''.join(s.split())
def url(t,i):return f'https://github.com/lzjluzijie/beichao/blob/{REV}/content/beichao/{t}.md#L{i}'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def run(p,v,n,a,d,build=False):
 c=d if build else p/'sources/cloud';f=(d/'raw' if build else d)/K;old=v/'cloud/029/2311'
 def blob(name):return subprocess.check_output(['git','-C',n,'show',REV+':'+name])
 def doc(t):return ['']+blob(f'content/beichao/{t}.md').decode().splitlines()
 def table(name,h,rr):
  stream=io.StringIO();w=csv.writer(stream,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
  b=stream.getvalue().encode('utf-8-sig');fn=name+'-462.csv'
  if build:(d/fn).write_bytes(b)
  assert (c/fn).read_bytes()==(d/fn).read_bytes()==b
 N=doc(543288);W=['']+(f/'对照/wiki.txt').read_text().splitlines()
 assert '无头骑士'in W[6]and '543288'in W[7] and '完结'in W[19]
 assert '完'in W[448]and '待续'in W[482]and '祁峰'in W[484]
 X=json.loads((f/'对照/发文.json').read_bytes());assert len(X)==18
 if a:
  with gzip.open(a,'rt')as h:t=next(x for line in h if (x:=json.loads(line))['tid']==543288)
  assert len(t['posts'])==662 and t['author']==7259
  assert X==[t['posts'][i]for i in [236,313,520,521,548,562,567,588,603,611,618,632,634,648,650,652,655,657]]
  assert [r for r in t['posts'][649:]if r['uid']==7259]==X[-4:]
 pos=[3218,4312,7212,7238,7634,7834,7886,8186,8376,8474,8544,8686,8698,8824,8864,8904,8938,8960]
 posts=[];texts={}
 for i,x in enumerate(X):
  j=pos[i];assert x['uid']==7259 and N[j].startswith('无头骑士 于 '+x['post_time'])
  h=x['content'];texts[j]=flat(html.unescape(re.sub('<[^>]*>','',h)))
  posts.append([K,x['pid'],x['post_time'],j,['第一题，保留弃线批注','作者续写说明','新船及船模','试航','李洛由观船','问张潇','到访','问价','帆装修订','主线完','支线可追','基站及拆线说明','护送','祁峰接单，待续','作者说明','答素材','答灰机','问词条'][i],sha(h.encode()),url(543288,j)])
 table('sail-posts','编号 固定发文 发文时间 北朝署名行 位置说明 发文内容SHA256 备份',posts)
 raw=(f/'00 存本.txt').read_bytes();A=['']+raw.decode().splitlines()
 assert raw==(old/'附录/002.txt').read_bytes()and len(A)==130 and A[129]==W[482]
 assert '已弃'in N[3220] and '续写'in N[4316] and '李华梅线'in N[8554]and '待续'in N[8834]
 assert '拆出来'in W[460]and flat(W[460])in texts[8686]
 assert (f/'附录/001.txt').read_text()==W[460]+'\n' and (f/'附录/002.txt').read_text()=='\n'.join(W[482:487])+'\n'
 Y=A[:128];changes=[];locs=[]
 for i in range(1,128,2):
  j=next(z for z in [49,63,69,77,81,85,91,99,107,117,127]if i<=z)
  h={49:3218,63:7212,69:7238,77:7634,81:7834,85:7886,91:8186,99:8376,107:8686,117:8698,127:8824}[j]
  w=i+(289 if i<51 else 341 if i<101 else 349 if i<109 else 353)
  if i==49:
   assert not any(A[i]in z for z in W) and len(flat(A[i]))==489
   w=''
  elif i==97:assert '风帆配备方案'in W[w]
  else:assert A[i]in W[w]
  if i!=97:
   assert flat(A[i])in texts[h]
   loc=next(l for l in range(h+2,h+40)if flat(A[i])in flat(N[l]))
  else:loc=8382
  if i in [79,117]:
   s=list(A[i]);num=0
   for t,z in enumerate(s):
    if z not in '“”':continue
    new='“”'[num%2];num+=1
    if z!=new:
     changes.append([K,i,t+1,z,new,'按李洛由与张潇问答'if i==79 else'按李华梅与吴投问答',url(543288,loc)])
     s[t]=new
   Y[i]=''.join(s)
  assert ''.join(z for z in Y[i]if z in '“”')=='“”'*Y[i].count('“')
  locs.append([K,i,w,posts[pos.index(h)][1],loc,sha(A[i].encode()),sha(Y[i].encode()),url(543288,loc)])
 assert len(changes)==11 and len(locs)==64
 table('sail-lines','编号 分选行 旧页行 发文号 北朝行 旧段SHA256 校后段SHA256 来源',locs)
 table('sail-edits','编号 行 位 原字 校字 依据 来源',changes)
 b=('\n'.join(Y[1:])+'\n').encode()
 assert b==(f/'02 整理正文.txt').read_bytes() and len(flat(b.decode()))==27061
 assert len(set(Y[1::2]))==64 and not re.search('[*＊�□]',b.decode())
 assert b==b''.join((f/f'分章/{j:03}.txt').read_bytes()for j in range(1,5))
 for k,dr in [('chapters','分章'),('annex','附录')]:
  rows=read(c/(k+'-462.csv'))if not build else read(f/('目录.csv' if dr=='分章' else '附录目录.csv'))
  for r in rows:
   data=(f/dr/('%03d.txt'%int(r['顺序']))).read_bytes()
   assert sha(data)==r['SHA256'] and len(flat(data.decode()))==int(r['非空白字符'])
  if not build:assert rows==read(f/('目录.csv' if dr=='分章' else '附录目录.csv'))
 pics=[]
 for i,name,desc in [(7226,'boat','三桅船模，原图标有第三方水印'),(8382,'sail','前桅横帆、中桅和尾桅纵帆，旧页438有图题')]:
  path='img/'+N[i].split('@main/img/')[1].split(')')[0];b0=blob(path)
  assert b0==(f/'对照'/(name+'.jpg')).read_bytes()
  pics.append([K,i,desc,len(b0),sha(b0),url(543288,i)])
 table('sail-images','编号 北朝行 内容 字节 原图SHA256 位置',pics)
 T=doc(613300);rr=[]
 for i,(no,l)in enumerate(zip(['3852190450']*2+['3686462532','3689769077','3160172794','4214416550'],[8836,8836,1120,540,1212,1746])):
  z=(d/f'records/{i}.json').read_bytes();r=json.loads(z);u=r['u'];y=r['response']
  assert no in (N if i<2 else T)[l] and no in u and u==y['url'] and y['archived_snapshots']=={}
  rr.append([r['k'],i,u,r['time'],y['timestamp'],'未返回快照',sha(z),url(543288 if i<2 else 613300,l)])
 table('receipts','编号 序 地址 时间 目标日期 结果 回执SHA256 线索来源',rr)
 Q=json.loads((d/'github.json').read_bytes())+json.loads((d/'github2.json').read_bytes())
 assert len(Q)==10
 table('search','检索式 结果数 项目外数 外部文件',[[q,m,len(arr),'、'.join(u.split('/')[-1] for u in arr)] for q,m,arr in Q])
 assert '杭州号'in doc(571544)[4] and '祁峰'in doc(583818)[16]
 if not build:
  prod={r['编号']:r for r in read(p/'production/list.csv')};assert prod['2311']['可开始制作']=='是'
  assert prod[K]['版本指纹']==sha(b)[:12] and prod[K]['可开始制作']=='否'
  assert prod['S0684']['可开始制作']=='否'
 print('462 核11帖叙事、7帖说明与讨论、64个非空行、11处标点、4件正文与2图')
if __name__=='__main__':
 p,v,n=map(Path,sys.argv[1:4]);run(p,v,n,Path(sys.argv[4]) if len(sys.argv)>4 else None,v/'cloud/462')
