"""第481批。参数为私库、公库、北朝仓库。按419至480增改正文查504题，核2795终篇入口。"""
import sys,subprocess,io,csv,json,hashlib,re
from pathlib import Path
V,P,N=map(Path,sys.argv[1:4]);C=P/'sources/cloud';make='--make'in sys.argv
d=Path('ending481') if make else C
records=(d if make else V/'cloud/481')/'records'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p,r,f):return subprocess.check_output(['git','-C',p,'show',r+':'+f])
def table(rev):
 b=git(P,rev,'sources/cloud/catalog.csv')
 return {x['编号']:x for x in csv.DictReader(io.StringIO(b.decode('utf-8-sig')))}
def save(name,fields,data):
 f=d/(name+'-481.csv')
 with io.StringIO()as out:
  w=csv.writer(out,lineterminator='\n');w.writerow(fields.split());w.writerows(data);b=out.getvalue().encode('utf-8-sig')
 if make:f.write_bytes(b)
 else:assert f.read_bytes()==b,name
from unicodedata import normalize
def norm(s):return re.sub(r'[\W_]+','',normalize('NFKC',s).casefold())
def read(key):return list(csv.DictReader((C/(key+'.csv')).open(encoding='utf-8-sig')))
cur=table('ccda775609e1224d7f2ea532d3c98d8df00ab792');before=table('bab931528982115a9001973c3ba7ed94272e3c11')
delta={k:x for k,x in cur.items() if x['存本SHA256'] and before.get(k,{}).get('存本SHA256')!=x['存本SHA256']}
leads={x['编号']:x for x in read('trace-index-420')}
assert len(delta)==27 and len(leads)==504 and set(leads)=={k for k,x in cur.items()if x['云端存档']=='仅线索'}
found=[];files=[]
for k,x in delta.items():
 loc=[C/'text'/k/'manuscript.txt']+sorted((V/'cloud').glob('*/'+k+'/02 整理正文.txt'))
 source=next(i for i in loc if i.exists()and sha(i.read_bytes())==x['存本SHA256'])
 lines=source.read_text().splitlines()
 t=norm(''.join(lines));a=len(found)
 for key,y in leads.items():
  name=norm(y['作品']);pos=0
  while True:
   j=t.find(name,pos)
   if j<0:break
   same=norm(x['署名'])==norm(y['署名'])
   assert not same
   line=''
   if len(name)>2:
    line=next(i for i,l in enumerate(lines,1)if name in norm(l))
   found.append([key,y['作品'],y['署名'],k,x['作品'],x['署名'],j+1,line])
   pos=j+1
 files.append([k,x['作品'],x['署名'],x['分类'],x['存本SHA256'],len(t),len(found)-a])
assert len(found)==510 and [(r[0],r[3],r[7])for r in found if r[7]]==[('S0103','2604-01',1441),('S0603','2869-03',291)]
save('lead-delta','存稿 作品 署名 分类 SHA256 归一字数 命中',files)
save('lead-points','线索 待取题名 待取署名 存稿 作品 署名 归一位置 三字以上所在行',found)
ref='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';path='content/beichao/613300.md'
n=git(N,ref,path).decode().splitlines()
parts=git(P,'ccda7756','sources/parts.csv').decode('utf-8-sig').splitlines()
links=[]
for j,p,i in [(1310,'3165356884',1064),(2024,'3165356884',1064),(1040,'3450813790',1065)]:
 l=n[j-1];assert p in l and p in parts[i-1] and '八大锤会战盛京城' in l
 links.append(['2795',i,j,'终篇'if j==1040 else '初帖',sha(l.encode()),'https://tieba.baidu.com/p/'+p,'https://github.com/lzjluzijie/beichao/blob/'+ref+'/'+path+'#L'+str(j)])
save('battle-links','编号 分帖表行 北朝行 范围 行SHA256 原址 汇集帖',links)
b=(V/'cloud/297/2795/02 整理正文.txt').read_bytes();lines=b.decode().splitlines()
assert sha(b)==cur['2795']['存本SHA256'] and len(lines)==1063 and '完本' in lines[-1] and lines[218][26:35]=='国**军与日**军'
matches=[[i,m.start()+1,m[0],sha(l.encode()),'制服为动词' if m[0]=='制服' else '遮字所在句' if i==219 else '同装束线索'if i in (217,995,1019)else '其他部队']for i,l in enumerate(lines,1)for m in re.finditer('钢盔|军服|战斗帽|大头鞋|制服|伪装网',l)]
save('battle-equipment','行 位置 词 行SHA256 说明',matches)
rr=[]
for i in range(8):
 raw=(records/f'{i}.json').read_bytes();x=json.loads(raw);r=x['response']
 assert not r['archived_snapshots'] and x['k']=='2795' and x['u']==r['url']
 rr.append(['2795',i,x['u'],x['time'],r['timestamp'],r.get('error',{}).get('code','未返回快照'),sha(raw)])
save('receipts','编号 序 地址 时间 目标日期 结果 回执SHA256',rr)
print(len(files),len(found),len(matches),len(rr))
