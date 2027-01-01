"""第160批离线核验。默认只读公库，传入本地来源后逐件复验。"""
from pathlib import Path
from urllib.parse import unquote
import argparse,csv,difflib,hashlib,html,io,json,re,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).parent
PUB='b3cc55a3c4c564ffd3a43c1a756b808a93310e2f'
BR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
LR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
JPG='172033ynfgse8829dos317.jpg'
IMAGE='237ae9c42a1f1db36c23a36d207e5d052c70e47f31085efb4c3484e2b55dbd02'
FNAME='临高漫画1-石志奇少校在登陆.jpg'
LONG='ZT人物专稿：豪情满怀的石志奇中校'; FOOD='M记马袅堡&K记博铺炸鸡'
MAIN=[454,458,461,462,463,*range(466,474)]
SIDE=[468,*range(471,478),481,*range(484,489),492,495,496,500,503,504,508,511,512,*range(515,520)]
Q=[33,39,44,46,48,*range(51,66,2)]
R=[36,*range(39,52,2),56,*range(60,69,2),72,75,77,81,84,86,90,93,95,97,99,101,103,105]
S=[7,0,1,3,5,*range(9,24,2)]
T=[*range(1,40,2)]+[0]*8
MULTI=[(445,'2701',12950,437,442,480,544,448185,'荒野大嫖客'),(491,'2372',14444,440,444,527,591,631621,'洪璜楠'),(951,'S0905',16533,436,440,477,592,28982958,'火星后继者'),(955,'S0906',16562,436,441,653,744,29399976,'ziming zhang'),(860,'S0908',14685,434,438,521,584,5090762247,'落洛的萧')]
def sha(b):return hashlib.sha256(b).hexdigest()
def hx(t):return sha(t.encode())
def get(p,ref,path):return subprocess.check_output(['git','-C',p,'show',ref+':'+path])
def lines(b):return ['']+b.decode().splitlines()
def raw(z):return ''.join(z.split())
def clean(t):return html.unescape(re.sub('<[^>]*>','',t)).strip()
def norm(t):return ''.join(c for c in unicodedata.normalize('NFKC',t).casefold()if c.isalnum())
def md(s):return raw(clean(s).replace("'''","").strip('='))
def note(w):return ('\n'.join(w[i]for i in SIDE[-7:])+'\n').encode()
def manuscript(pub,k):return get(pub,PUB,'sources/cloud/text/'+k+'/manuscript.txt')
def old(original,name):return get(original,LR,'data/wikitext/'+name+'.txt')
def archive(src):
 docs=[];private={};vs={}
 for i,k,revision,copy,by,end,foot,tid,who in MULTI:
  b=(src/f'idx{i}.tmp').read_bytes();t=lines(b);v=[clean(z)for z in t]
  rev=int(re.search(r'wgRevisionId":(\d+)',b.decode())[1]);assert rev==revision
  assert '版权归'in v[copy]and '未经特别声明'in v[foot]and 'CC BY-SA 3.0'in v[foot]
  assert who in v[by]and str(tid)in ''.join(t[copy:by+12])
  assert not re.search('许可|授权|自由转|禁止改编|转载|同意转|有声书|请勿转', ''.join(v[copy+1:end]))
  q=json.loads((src/f'idx{i}.json').read_bytes())['archived_snapshots']['closest']
  url=q['url'].replace('http://','https://',1);assert q['available']and q['status']=='200'
  assert url.startswith('https://web.archive.org/web/'+q['timestamp']+'/')
  if i==445:
   assert v[447].startswith('完结')and '已转正'in v[445]
   assert all(FNAME in unquote(t[n])for n in (441,454))
   assert [n for n in range(454,477)if v[n]]==MAIN
   indexes=[437,*range(440,451),*MAIN,544]
  if i==491:
   assert 'periodista'in v[445]and '4329011340'in t[450]and v[451].startswith('完结')
   assert [n for n in range(468,522)if v[n]]==SIDE
   indexes=[440,*range(443,455),*SIDE,591]
  if i in (445,491):
   vs[k]={n:v[n]for n in indexes}
   doc={'目录序号':i,'修订':rev,'快照':url,'原响应SHA256':sha(b),'节点':[[n,hx(t[n]),v[n]]for n in indexes]}
   private[k+'/原页摘录.json']=(json.dumps(doc,ensure_ascii=False,indent=1)+'\n').encode()
   if i==491:private[k+'/同脑洞几个.txt']=note(v)
  docs.append([k,i,rev,by,who,copy,foot,tid,'未见新增公开许可',sha(b),url])
 return private,docs,vs
def compare(vs,pub):
 a=lines(manuscript(pub,'2701'));b=lines(manuscript(pub,'2372'));d=lines(manuscript(pub,'S0240-1'))
 v,w=vs['2701'],vs['2372'];out=[]
 assert raw(v[454])[2:]==raw(a[7])[6:-1]
 assert [n for n,m in zip(MAIN,S)if m and n!=454 and raw(v[n])!=raw(a[m])]==[466,468,469,470,471,472]
 assert len(raw(''.join(v[n]for n in MAIN[1:])))==1278
 assert len(raw(''.join(w[n]for n in SIDE[-7:])))==232
 assert len(raw(''.join(w[n]for n in SIDE[-5:])))==216
 assert all(raw(w[n])==raw(b[m])for n,m in zip(SIDE[8:20],T[8:20]))
 assert raw(''.join(w[n]for n in SIDE[8:20]))==raw(''.join(b))
 assert difflib.SequenceMatcher(None,norm(''.join(w[n]for n in SIDE[1:8])),norm(''.join(d)),autojunk=False).find_longest_match().size==365
 for n,m,r,nb in zip(MAIN,S,Q,[12,*range(24,47,2)]):
  reason='同图名，图说前缀异写'if n==454 else '北朝另题'if n==458 else '去空白相同'if raw(v[n])==raw(a[m])else'异写'
  out.append(['2701',445,n,r,448185,nb,'选本'if m else '另题',m or '',len(raw(v[n])),hx(raw(v[n])),hx(raw(a[m]))if m else '',reason])
 ref=[10]+[12]*7+[18,20,22,22,22,24,'',192,194,'',346,348,'',366,368,370,372,374,376,378]
 for n,m,r,nb in zip(SIDE,T,R,ref):
  what='旧附录001'if n<481 else '已制选本'if n<508 else '另存资料'
  reason='马袅堡旧版'if n<481 else '三件之一'if n<508 else '同脑洞几个'
  if n in (468,492,500,508):nb='';reason+='，页面分题'
  if n==481:reason+='，北朝题开封菜'
  out.append(['2372',491,n,r,631621,nb,what,m or '',len(raw(w[n])),hx(raw(w[n])),hx(raw(b[m]))if m>=17 else '',reason])
 assert len(out)==41
 return out
def verify_north(north,vs):
 def post(t):return lines(get(north,BR,'content/beichao/'+str(t)+'.md'))
 a=post(448185);b=post(631621);v=vs['2701'];w=vs['2372']
 assert '荒野大嫖客'in a[10]and JPG in a[12]and '2051494o4r2oozb38b4242.jpg'in a[16]
 assert all(raw(v[n])==raw(a[m])for n,m in zip(MAIN[1:],range(24,47,2)))
 assert sha(get(north,BR,'img/'+JPG))==IMAGE
 assert '洪璜楠'in b[10]and '洪璜楠'in b[16]and '开封菜'==b[18]
 assert raw(''.join(w[n]for n in SIDE[1:8]))==raw(b[12].split('编辑 ',1)[1])
 assert raw(''.join(w[n]for n in range(485,488)))==raw(b[22])
 for i,j in [(484,20),(488,24),(496,194),(504,348),(512,368),*zip(range(515,520),range(370,379,2))]:assert raw(w[i])==raw(b[j])
 for i,j in [(495,192),(503,346),(511,366)]:assert w[i].split('：')[1]==b[j].split(' 于 ')[0]
def verify_old(original,vs,pub):
 a=lines(old(original,LONG));b=lines(old(original,FOOD));c=lines(old(original,'第一远征队登陆记'))
 v=vs['2701'];w=vs['2372'];sel=lines(manuscript(pub,'2701'))
 assert '448185'in a[8]and '2626353112'in c[9]and '4077537'in c[13]
 assert '631621'in b[8]and '4329011340'in b[12]
 assert all(FNAME in q for q in [a[4],a[33],c[36]])and v[454]in a[33]
 assert all(md(a[m])==raw(v[n])for n,m in zip(MAIN[1:],Q[1:]))
 assert all(md(b[m])==raw(w[n])for n,m in zip(SIDE,R))
 assert all(md(c[n])==raw(sel[m])for n,m in zip([30,32,34,*range(38,55,2),56,58,59,61,63,65],[1,3,5,*range(9,38,2)]))
def check(pub,private=None,proof=None,original=None,north=None,src=None):
 def output(name,h):
  b=(HERE/('page-'+name+'-160.csv')).read_bytes();assert sha(b)==h
  return list(csv.reader(io.StringIO(b.decode('utf-8-sig'))))[1:]
 def before(name):
  return {r['编号']:r for r in csv.DictReader(io.StringIO(get(pub,PUB,name+'.csv').decode('utf-8-sig')))}
 def table(name):return before('sources/cloud/'+name)
 def same(a,b):return [list(map(str,row))for row in a]==b
 records=output('files','3b782e807652910d79a498f60b557a688b5915821c4361456b1c6464c738e1eb')
 pairs=output('pairs','2bf139edd346690a6fd8ea8820d00c7d677c27fd963c13107798da3c3491e243')
 docs=output('rights','f53235ec35e9d132663af64e38c9d0bbb64aac91e0be7c1ab22f74d9b8b1d784')
 assert len(records)==4 and len(pairs)==41 and len(docs)==5
 assert [(r[0],int(r[1]),int(r[2]))for r in docs]==[(k,i,rev)for i,k,rev,*_ in MULTI]
 pro=before('production/list');cat=table('ready');pool=table('scope-156')
 assert pool.keys()-table('scope-152').keys()=={'S0905','S0906','S0908'}
 assert pool.keys()-table('scope-153').keys()=={'S0908'}
 assert len(pool)==121 and pool.keys()==cat.keys()-table('text/index').keys()
 assert pro['2372']['制作范围']=='音频 3/3 集'and pro['2372']['已生成音频']=='是'
 for k in ('2701','2372','S0240-1'):
  data=manuscript(pub,k);assert cat[k]['存本SHA256']==sha(data)and sha(data).startswith(pro[k]['版本指纹'])
  for r in pairs:
   if r[0]==k and r[10]:assert hx(raw(lines(data)[int(r[7])]))==r[10]
 assert [r[2]for r in pairs if r[-1]=='异写']==['466','468','469','470','471','472']
 assert [r[2]for r in pairs if r[6]=='另存资料']==['508','511','512','515','516','517','518','519']
 assert sum(int(r[8])for r in pairs if r[6]=='已制选本')==454
 assert sum(int(r[8])for r in pairs if r[6]=='旧附录001')==660
 for rr in docs[2:]:
  k=rr[0];q=pool[k];tag=q['核稿批次'];w=table('witness-'+tag)[k]
  assert w['响应SHA256']==rr[-2]and w['快照']==rr[-1]and q['署名']==rr[4]
  assert q['选本SHA256']==cat[k]['存本SHA256']and q['公开范围']=='仅公开书目'
  if private:
   d=private/'cloud'/tag/k
   b=(d/'02 整理正文.txt').read_bytes()
   assert sha(b)==q['选本SHA256']and sha((d/'原页.json').read_bytes())==w['归档SHA256']
   assert b==b''.join(f.read_bytes()for f in sorted((d/'分章').glob('*.txt')))
 vs={};expected={}
 if src:
  expected,report,vs=archive(src);assert same(report,docs)
 if proof:
  for r,name in zip(records,['原页摘录.json','同脑洞几个.txt',JPG,'原页摘录.json']):
   k=r[0];file=k+'/'+name;data=(proof/file).read_bytes()
   assert sha(data)==r[3]and len(data)==int(r[2])
   if name==JPG:assert sha(data)==IMAGE
   elif src:assert expected[file]==data
   if name.endswith('.json'):
    q=json.loads(data);assert q['原响应SHA256']==next(r[-2]for r in docs if r[0]==k)
    vs[k]={n:z for n,_,z in q['节点']}
  assert (proof/'2372/同脑洞几个.txt').read_bytes()==note(vs['2372'])
 if vs:
  assert same(compare(vs,pub),pairs)
  if north:verify_north(north,vs)
  if original:verify_old(original,vs,pub)
  if private:
   d=private/'cloud/022/2372'
   j=lines((d/'00 存本.txt').read_bytes());h=lines((d/'附录/001.txt').read_bytes())
   assert all(raw(vs['2372'][n])==raw(j[m])for n,m in zip(SIDE[:20],T))
   assert h==j[:16]and manuscript(pub,'2372')==(d/'02 整理正文.txt').read_bytes()
   assert (private/'cloud/015/2701/02 整理正文.txt').read_bytes()==manuscript(pub,'2701')
   if original:assert old(original,FOOD)==(d/'对照/旧页.txt').read_bytes()
   f,=(private/'library').glob('*/历史底稿/27xx/2701*ZT*')
   assert sha(f.read_bytes())=='df967080a8f534d4877f30a7f2727250c117c49a3a31af97adb1fb220f0ced00'
   a=lines(f.read_bytes());assert a[1]=='〔图注 '+vs['2701'][454]+'〕'
   assert all(raw(vs['2701'][i])==raw(a[m])for i,m in zip(MAIN[1:],range(3,26,2)))
   directory=lines((private/'cloud/135/directory.tmp').read_bytes())
   for n,i,t in [(6126,445,LONG),(6724,491,FOOD)]:
    assert clean(directory[n])==t and clean(directory[n-1])==str(i) and clean(directory[n+6])=='完结'
 else:assert not original and not north,'请同时传入 --proof 或 --src'
 print('160 核合41个位置及3项新增转载范围',*[k for k,val in [('pub',pub),('private',private),('proof',proof),('src',src),('original',original),('north',north)]if val])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for flag in ['pub','--private','--proof','--original','--north','--src']:p.add_argument(flag,type=Path)
 check(**vars(p.parse_args()))
