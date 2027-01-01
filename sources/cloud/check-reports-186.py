"""按题名、节点和分件核对两则报道、一份传单。传批目录、私存根、存页目录、北朝、旧书库。"""
from pathlib import Path
import re,sys,csv,json,hashlib,subprocess,unicodedata
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def git(p,rev,name):return ['']+subprocess.check_output(['git','-C',p,'show',rev+':'+name]).decode('utf-8-sig').splitlines()
def build(root,V,archive,N,O,write=False):
 def save(file,b):
  f=root/file
  if write:f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  assert f.read_bytes()==b
 def table(file,cols,rows):
  f=root/file
  if write:
   with f.open('w',encoding='utf-8-sig',newline='')as stream:csv.writer(stream,lineterminator='\n').writerows([cols.split()]+rows)
  with f.open(encoding='utf-8-sig')as stream:assert list(csv.reader(stream))==[cols.split()]+[list(map(str,v))for v in rows]
 def join(seq):return ('\n'.join(seq)+'\n').encode()
 def length(b):return len(''.join(b.decode().split()))
 def north(tid):return git(N,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa',f'content/beichao/{tid}.md')
 sources=[];seq=[];ed=[];deltas=[]
 for k,i,rev,who,book,first,last,ids,tid in [
 ('S0922',1232,20943,'巴拉莱卡','殖民事务部、各贸易公司、各海外站点全力保障春节物资供应',436,458,[456,457,458],56255702),
 ('F22-02',932,16331,'谢仔不卸载','心系民生，关爱百姓——广州市政府召开“菜篮子工程”推进工作座谈会',440,504,[492,493]+list(range(495,505)),715760),
 ('2110',482,8151,'汉家天子使','揭发髡贼走狗、土豪劣绅袁老元',436,466,list(range(458,467)),4162739)]:
  raw=(archive/f'idx{i}.tmp').read_bytes();meta=(archive/f'idx{i}.json').read_bytes()
  url=json.loads(meta)['archived_snapshots']['closest']['url'].replace('http://','https://',1)
  z=raw.decode();p=html.fromstring(z).get_element_by_id('mw-content-text')
  assert f'"wgRevisionId":{rev},' in z
  assert who in p.text_content()and any(e.text_content().strip()=='完结' for e in p.xpath('.//td'))
  u,=[e.get('href').split('/web/')[1][15:] for e in p.xpath('.//a[@href]') if str(tid)in e.get('href')]
  frag=b''.join(raw.splitlines(keepends=True)[first-1:last])
  save('对照/'+k+'-存页.html',frag);save('对照/'+k+'-回执.json',meta)
  sources.append([k,book,who,i,rev,u,url,sha(raw),first,last,sha(frag)])
  q={e.sourceline:e.text_content().strip()for e in p.iter() if e.tag in ['center','p','div'] and e.sourceline in ids};ls=[q[j]for j in ids]
  assert all(ls) and not any(e for e in p.xpath('.//img')if ids[0]<=e.sourceline<=ids[-1])
  seq.extend([[k,j,ln,len(''.join(t.split())),sha(t.encode())]for j,(ln,t)in enumerate(zip(ids,ls),1)])
  if i!=932:
   a=git(O,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/'+book+'.txt')
   assert [t.replace(chr(39)*3,'')for t in (a[40:45:2]if i==1232 else a[41:58:2])]==ls
  if i==482:
   from difflib import SequenceMatcher
   h=(V/'cloud/016/2110/02 整理正文.txt').read_bytes()
   assert sha(h)=='3086eec38ac06a0dd98e55459c4f2f9a2c7c304b3e2a7a249d2c915824c1ad34'
   old=['']+h.decode('utf-8-sig').splitlines();b=north(552677)
   for j,x in enumerate(ls):
    y=old[11+j*2];assert norm(b[24+j*2])==norm(y)
    for op,l,r,s,t in SequenceMatcher(None,y,x,autojunk=False).get_opcodes():
     if op!='equal':deltas.append([k,11+j*2,ids[j],l+1,r-l,s+1,t-s,sha(y.encode()),sha(x.encode())])
   assert len(deltas)==5
   save('对照/2110-传单.txt',join(ls))
   continue
  save(k+'/00 存本.txt',join(ls))
  def fix(j,pos,orig,new,why):
   t=ls[j];assert t[pos-1]==orig
   v=t[:pos-1]+new+t[pos:]
   ed.append([k,ids[j],pos,orig,new,why,sha(t.encode()),sha(v.encode())]);ls[j]=v
  if i==932:
   old=(V/'cloud/018/F22/02 整理正文.txt').read_bytes()
   assert sha(old)=='db15f0e2198f0406cb4178d8dbf5ab01521f4a9f48fcc3db05e3b976ec4237b5'
   orig=norm(''.join(ls))
   assert norm(old.decode('utf-8-sig'))==norm(north(715760)[12])
   assert norm(old.decode('utf-8-sig'))[598:]==orig and len(orig)==549
   assert ls[0]+ls[1]==book
   fix(2,60,'“','‘','引中引');fix(2,66,'”','’','引中引')
   fix(11,103,'辛','幸','据过节祝愿语及福年搭配作编辑校字，两处来源均作辛')
  else:
   assert ls[0].startswith('记者尚羽') and ls[2].startswith('本报记者评')and '@S' in ls[2]
  s=join(ls);assert not re.search('[＊*■□�]',s.decode())
  assert re.fullmatch('(?:“(?:‘’)*”|‘’)*',''.join(re.findall('[“”‘’"]',s.decode())))
  save(k+'/02 整理正文.txt',s);save(k+'/分章/001.txt',s)
  table(k+'/目录.csv','编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源',[[k,1,book,1,len(ls),length(s),sha(s),url]])
  print(k,length(s),len(norm(s.decode())))
 table('sources-186.csv','编号 作品 署名 目录序号 修订 原帖 快照 响应SHA256 起行 止行 片段SHA256',sources)
 table('nodes-186.csv','编号 序号 页行 非空白字符 原段SHA256',seq)
 table('edits-186.csv','编号 存页行 原列 原符 新符 依据 改前段SHA256 改后段SHA256',ed)
 table('pamphlet-186.csv','编号 旧卷行 传单行 旧起列 旧长度 新起列 新长度 原段SHA256 传单段SHA256',deltas)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
