"""复核088末长稿与现选本覆盖。仅读给定的本地Git仓库。"""
import csv,hashlib,re,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
P='c178488b4d3cd540d4abe05175f17582ef55961e'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
C='sources/cloud/'
def sha(data):return hashlib.sha256(data).hexdigest()
def norm(text):return ''.join(s for s in text if s.isalnum()).casefold()
def cmd(repo,*args):return subprocess.check_output(['git','-C',repo,*args])
def source(north,tid):
 return cmd(north,'show',N+f':content/beichao/{tid}.md').decode('utf-8-sig').splitlines()
def section(ls,i,j):
 assert 1<=i<=j<=len(ls)
 return ('\n'.join(ls[i-1:j])+'\n').encode()
def table(pub,f):return list(csv.DictReader(cmd(pub,'show',P+':'+f).decode('utf-8-sig').splitlines()))
def keyed(pub,f):
 rows=table(pub,f)
 result={r['编号']:r for r in rows}
 assert len(result)==len(rows)
 return result
def vault(repo,ready,extra):
 # 只按编号和公示指纹匹配。目录中未选长稿及附录亦按指纹定位。
 seen=set();keep={};wanted={v['存本SHA256']:k for k,v in ready.items()}
 for p in repo.rglob('*.txt'):
  name=p.parent.name.split(' ')[0]
  if p.name=='001.txt'and p.parent.name=='附录':
   if p.parent.parent.name not in ['S0418','S0537','S0418-14']:continue
  elif p.name.startswith('03'):
   if name not in ('S0418','S0537'):continue
  elif name not in ready or not(p.name.startswith('02')or p.name=='整理正文.txt'):continue
  data=p.read_bytes();d=sha(data)
  if d in wanted and wanted[d]==name:seen.add(name)
  if d in extra:keep[d]=data
 assert seen==set(ready) and set(keep)==extra
 return keep
def run(north,pub,private=None):
 cat=keyed(pub,C+'catalog.csv');ready=keyed(pub,C+'ready.csv');prod=keyed(pub,'production/list.csv');text=keyed(pub,C+'text/index.csv')
 assert set(ready)=={k for k,r in cat.items()if r['分类']=='A'}=={k for k,r in prod.items()if r['可开始制作']=='是'}
 assert len(ready)==len({r['存本SHA256']for r in ready.values()})==776
 for k,r in ready.items():
  assert cat[k]['存本SHA256']==r['存本SHA256'] and r['存本SHA256'].startswith(prod[k]['版本指纹']) and prod[k]['版本指纹']
 assert len(text)==760 and all(r['选本SHA256']==ready[k]['存本SHA256']for k,r in text.items())
 assert set(ready)-set(text)==set(keyed(pub,C+'aliases-088.csv'))
 for k in ['S0537','S0418']:
  assert sha(cmd(pub,'show',P+':'+C+'text/'+text[k]['正文']))==ready[k]['存本SHA256']
 with (HERE/'coverage-089.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 chapter={};annex={};med={(r['编号'],r['回目']):r for r in table(pub,C+'medical-077.csv')}
 for batch in ['025','077']:
  for r in table(pub,C+'chapters-'+batch+'.csv'):chapter[r['编号'],r['分件名']]=r
  for r in table(pub,C+'annex-'+batch+'.csv'):annex[r['编号'],r['顺序']]=r
 a={k:source(north,n)for k,n in [('S0537',787986),('S0418',698606)]}
 assert '续了段' in a['S0537'][813]and 'WIKI' in a['S0537'][775]and '批准' in a['S0537'][791]
 assert 'WIKI'in a['S0418'][2809].upper()
 long={'S0418':'57360ff951a7e251e2f4239cb48f88ec56c080eceadb049f164166e4e2476e45','S0537':'34ec5a09de8ab4e015bdd197c182a0956516c0b812a870ff295e55cf72738768'}
 sel={k:ready[k]['存本SHA256']for k in ['S0418-01','S0418','S0418-14','S0537']}
 if private:
  notes={k:annex[k,'1']['SHA256']for k in ['S0418','S0418-14','S0537']}
  content=vault(private,ready,set([*long.values(),*sel.values(),*notes.values()]))
  assert content[notes['S0418']].splitlines(keepends=True)[2]==content[notes['S0418-14']]
  lines={k:content[h].decode().splitlines() for k,h in long.items()}
  books={k:content[h].decode().splitlines() for k,h in sel.items()}
 pos={k:1 for k in long};selected={k:1 for k in sel};other=0
 for row in rows:
  k=row['母稿'];q=row['现选编号'];t=row['分件']
  i,j=int(row['长稿起']),int(row['长稿止'])
  assert pos[k]==i;pos[k]=j+1
  u,v=int(row['北朝起']),int(row['北朝止'])
  data=section(a[k],u,v)
  assert sha(data)==row['北朝行段SHA256']
  if k=='S0537':
   s=norm(re.sub(r'^本帖最后由.*?编辑\s*','',data.decode()))
   assert len(s)==int(row['长稿归一字数'])and sha(s.encode())==row['长稿归一SHA256']
  else:
   r=med[q,t]
   assert [i,j,u,v]==[int(r[tag]) for tag in ['旧稿起','旧稿止','原楼起','原楼止']]
   assert r['旧稿归一SHA256']==row['长稿归一SHA256']and r['旧稿归一字数']==row['长稿归一字数']
  if private:
   s=norm(section(lines[k],i,j).decode())
   assert sha(s.encode())==row['长稿归一SHA256']and len(s)==int(row['长稿归一字数'])
  if q:
   c=chapter[q,t];x=int(c['起行']);y=int(c['止行'])
   assert str(x)==row['现选起']and str(y)==row['现选止'] and selected[q]==x and c['SHA256']==row['现选分件SHA256']
   selected[q]=y+1
   if private:assert sha(section(books[q],x,y))==c['SHA256']
  else:
   assert k=='S0537';other+=int(row['长稿归一字数'])
 assert pos=={'S0418':2554,'S0537':214}and other==15005
 assert len(rows)==28 and len([r for r in rows if r['现选编号']])==21
 if private:
  assert selected=={k:len(v)+1 for k,v in books.items()}
  assert norm(section(lines['S0537'],35,114).decode())==norm(''.join(books['S0537']))
  for key,floor in [('S0418-01',1),('S0418-14',1761)]:
   edits={int(r['原行']) for r in table(pub,C+'edits-077.csv') if r['编号']==key}
   assert {i for i,x in enumerate(books[key],1) if x!=lines['S0418'][floor+i-2]}==edits
  old=lines['S0418'][910:1759];b=books['S0418']
  assert b[770:772]==['第十三章',''] and len(old)==len(b)-2
  assert {i for i,(x,y) in enumerate(zip(old,b[:770]+b[772:]),1) if x!=y}=={509,517}
 print('088末公开书目776项，全文目录760项。两部长稿对应21件选本，《瞭望》未选15005归一字。'+('私存指纹及分件均复核。'if private else'未读取私稿。'))
if __name__=='__main__':
 if not __debug__ or len(sys.argv)not in (3,4):sys.exit('python3 check-coverage-089.py 北朝库 补遗库 [授权存档目录]')
 run(*map(Path,sys.argv[1:]))
