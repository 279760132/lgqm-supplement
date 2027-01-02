"""第485批。按原书编号核对油田借文、金五六的相关发文和九次查档。参数依次为私库、公库和北朝仓库。"""
import sys,subprocess,io,csv,json,hashlib,re
from pathlib import Path
V,P,N=map(Path,sys.argv[1:4]);C=P/'sources/cloud';make='--make'in sys.argv
d=Path('cross485work') if make else C
records=(d if make else V/'cloud/485')/'records'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p,r,f):return subprocess.check_output(['git','-C',p,'show',r+':'+f])
def table(rev):
 b=git(P,rev,'sources/cloud/catalog.csv')
 return {x['编号']:x for x in csv.DictReader(io.StringIO(b.decode('utf-8-sig')))}
def save(name,fields,data):
 f=d/(name+'-485.csv')
 with io.StringIO()as out:
  w=csv.writer(out,lineterminator='\n');w.writerow(fields.split());w.writerows(data);b=out.getvalue().encode('utf-8-sig')
 if make:f.write_bytes(b)
 else:assert f.read_bytes()==b,name
from unicodedata import normalize
def norm(s):return re.sub(r'[\W_]+','',normalize('NFKC',s).casefold())
from difflib import SequenceMatcher
rev='5b37e78f7caf698dabb18bfcb2314e221d07ef03'
cur=table(rev)
def get(k):
 if k=='2481-02':return b'\n'.join((V/f'cloud/048/2481-02/分章/{i:03d}.txt').read_bytes()for i in [2,8,21])
 if k=='2899-初':return (V/'cloud/054/2899/附录/007.txt').read_bytes()
 b=(V/('cloud/'+{'2642':'319','2899':'054','2094':'169'}[k]+'/'+k+'/02 整理正文.txt')).read_bytes()if k in ['2642','2899','2094']else git(P,rev,'sources/cloud/text/'+k+'/manuscript.txt')
 assert sha(b)==cur[k]['存本SHA256'],k
 return b
line=get('S0405').decode().splitlines()[586];assert '感谢@李煌先森' in line
oil=[]
for k in ['S0405','S0003','S0322','S0736','2481-02','2094','2899','2899-初']:
 b=get(k);s=b.decode();a=norm(line);t=norm(s)
 x,y,n=SequenceMatcher(None,t,a,autojunk=False).find_longest_match()
 row=cur[k.split('-初')[0]]
 oil.append([k,row['作品'],row['署名'],{'2481-02':'仅分章002、008、021以换行连接','2899-初':'仅初版第五章','2899':'二版'}.get(k,'选本'),s.count('诗里亚'),s.count('李煌先森'),n,y+1,x+1,sha(b)])
save('clue-oil','编号 作品 作者 范围 诗里亚次数 李煌先森次数 与致谢行最长归一同文 致谢行归一起点 对照文归一起点 取样SHA256',oil)
kim=[]
for key,source,pos,note in [('2828','759321',[16,108,114,116],'小传叙述与作者回帖'),('2642','759581',[28,272,274],'同一作者另作'),('周围','746113',[114,120,126],'劝进闹剧、革命党人金五六和丙子胡乱')]:
 b=git(N,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/'+source+'.md')
 ls=b.decode().splitlines()
 if key=='2828':assert '金五六先生也没有起义'in ls[15]and norm(ls[15])==norm(get(key).decode().splitlines()[4])and '太理想'in ls[113]
 for p in pos:
  l=ls[p-1]
  kim.append([key,source,ls[3][6:].strip("'"),p,l.count('金五六'),l.count('金五六起义'),note,sha(l.encode()),sha(b)])
save('clue-kim','关联号或作者 北朝主题号 题名 行 金五六次数 金五六起义次数 用途 行SHA256 原档SHA256',kim)
rr=[]
for i in range(9):
 raw=(records/f'{i}.json').read_bytes();x=json.loads(raw);r=x['response'];k,num=[('S0562','2136'),('S0513','7561'),('S0398','12096')][i//3]
 assert r['archived_snapshots']=={} and x['k']==k and x['u']==r['url'] and num in x['u'] and num in cur[k]['来源']
 rr.append([k,i,x['u'],x['time'],r['timestamp'],'未返回快照',sha(raw)])
save('receipts','编号 序 地址 时间 目标日期 结果 回执SHA256',rr)
print([(x[0],x[4:7])for x in oil],len(kim),len(rr))
