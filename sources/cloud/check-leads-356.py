"""第356批。传入私存根、公库根，北朝镜像Git根。只读，不联网。"""
from pathlib import Path
import csv,sys,re,json,hashlib,io,subprocess
if not __debug__:raise SystemExit('须启用断言')
v,p=map(Path,sys.argv[1:3]);c=p/'sources/cloud'
build=__name__=='__assemble__'
folder=Path('study356') if build else c
base=folder/'raw' if build else v/'cloud/356'
def rows(f):return list(csv.DictReader((c/f).open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=folder/(name+'-356.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
import unicodedata
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def get(repo,rev,path):return subprocess.check_output(['git','-C',str(repo),'show',rev+':'+path])
def snapshot(path):
 return {r['编号']:r for r in csv.DictReader(io.StringIO(get(p,'f571f6646d94c97f73c888e58544923a7fb139ef',path+'.csv').decode('utf-8-sig')))}
cat=snapshot('sources/cloud/catalog')
pr=snapshot('production/list')
old={r['编号']:r for r in rows('tieba-003.csv')}
entry={r['编号']:r for r in rows('search-111.csv')}
keys='S0698 S0694 S0696 S0697 S0700 S0703 S0704 S0707 S0712 S0687 S0690 S0702 S0709 S0711'.split()
nh='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
book=get(sys.argv[3],nh,'content/beichao/613300.md').decode().splitlines()
notes=get(sys.argv[3],nh,'content/beichao/459586.md').decode().splitlines()
assert '石长老'in notes[357] and len(notes[357])<25 and '雷州谌天雄'in notes[355]
refs=[];rr=[];match=[]
texts={}
for pat in ['cloud/*/*/02*.txt','cloud/013/开工/*/整理正文.txt','library/*续校/*/*/02*.txt','library/*/分书/*/02*.txt']:
 for f in v.glob(pat):
  k=f.parent.name.split()[0]
  if k in cat and sha(f.read_bytes())==cat[k]['存本SHA256']:texts[k]=norm(f.read_text())
for k,x in cat.items():
 if x['分类']!='A':continue
 f=c/f'text/{k}/manuscript.txt'
 b=f.read_bytes()
 if sha(b)!=x['存本SHA256']:b=get(p,'f571f664','sources/cloud/text/'+k+'/manuscript.txt')
 assert sha(b)==x['存本SHA256']
 texts[k]=norm(b.decode())
assert len(texts)==1588,len(texts)
assert pr['N0032']['已生成音频']=='是' and '林百户'in texts['N0032'] and '小姨子' not in texts['N0032']
assert '小米加步枪' not in texts['2594']
for i,k in enumerate(keys):
 x=cat[k];u=x['来源'];t=norm(x['作品']);num=u.split('/')[-1]
 assert x['分类']=='E' and u==old[k]['原帖']==entry[k]['检索'] and entry[k]['结果数']=='0'
 assert pr[k]['可开始制作']=='否' and not pr[k]['版本指纹']
 b=(base/f'查档/{i}.json').read_bytes();a=json.loads(b)
 assert a['url']==u+'?see_lz=1' and not a['archived_snapshots']
 lines=[n for n,z in enumerate(book,1) if '/p/'+num in z]
 urls=[old[k]['目录定位']]+([old[k]['第二处定位']]if old[k]['第二处定位']else [])
 assert lines==[int(h.split('#L')[-1])for h in urls]
 for n,url in zip(lines,urls):
  s=book[n-1];assert t in norm(s),(k,n)
  refs.append([k,x['作品'],n,num,sha(s.encode()),url])
 for z,s in sorted(texts.items()):
  if t in s or num in s:
   assert num not in s
   match.append([k,x['作品'],z,cat[z]['作品'],s.count(t),s.find(t),cat[z]['存本SHA256']])
 rr.append([k,x['作品'],x['署名'],num,'、'.join(map(str,lines)),i,a['url'],sha(b),'未返回快照',sum(q[0]==k for q in match)])
assert len(refs)==16 and len(match)==11 and {r[0] for r in match}=={'S0702','S0709'}
emit('tieba-locations','编号 题录 北朝行 帖号 目录行SHA256 来源',refs)
emit('tieba-hits','编号 查题 对应编号 对应作品 出现次数 首次归一偏移 对应稿SHA256',match)
emit('receipts','编号 题录 署名 帖号 题录行 回执号 只看楼主入口 回执SHA256 结果 同词稿件数',rr)
print(len(texts),'份，14个帖号，16处目录，11份含相同词语')
