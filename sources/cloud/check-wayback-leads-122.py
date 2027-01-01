"""复查第122批灰机旧址、北朝行号及获取凭据。读取既存文件，不自动查询。"""
from pathlib import Path
from urllib.parse import unquote,urlsplit
import csv,hashlib,io,json,re,subprocess,sys
if not __debug__:raise SystemExit('请勿使用 -O')
PUB='0184350e5dcd21fc0fe29e38fc8bdc9df3941be4'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
HEAD=['编号','作品','题录署名','旧题出处','查询网址','接口回复UTC','接口SHA256','历史快照','网页回复UTC','旧修订号','页面SHA256','结论','下一步']
SKIP={'S0719','S0720','S0721','S0723','S0724','S0725'}
EXTRA={'S0816':246,'S0826':376,'S0828':402,'S0855':234,'S0858':420,'S0859':236}
BASE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path]).decode('utf-8-sig')
def source(n):return 'https://github.com/lzjluzijie/beichao/blob/'+NORTH+'/content/beichao/707639.md#L'+str(n)
def uri(u):return unquote(urlsplit(u).path).replace('_',' ').strip('/')
def check(pub,north=None,src=None):
 def old(p):return git(pub,PUB,'sources/'+p)
 cat={r['编号']:r for r in csv.DictReader(io.StringIO(old('cloud/catalog.csv')))}
 lead={l.split(' | ')[0][2:]for l in old('cloud/leads.md').splitlines()if l.startswith(('| S','| N'))}
 assert len(lead)==524
 links={r['编号']:r for r in csv.DictReader(io.StringIO(old('links.csv')))if r['编号']in lead and 'huijiwiki.com/wiki/'in r['入口']}
 assert len(links)==28 and SKIP<=links.keys()
 if north:lines=git(north,NORTH,'content/beichao/707639.md').splitlines()
 with (BASE/'wayback-leads-122.csv').open(encoding='utf-8-sig')as f:
  reader=csv.DictReader(f);assert reader.fieldnames==HEAD
  rows=list(reader)
 assert len(rows)==len({r['编号']for r in rows}) and {r['编号']for r in rows}==(links.keys()-SKIP)|EXTRA.keys()
 with (BASE/'wiki-rights-122.csv').open(encoding='utf-8-sig')as f:rights={r['编号']:r for r in csv.DictReader(f)}
 assert {r['编号']for r in rows if r['页面SHA256']}==rights.keys()
 for r in rows:
  k,t,a,ref,u,ts,h,web,stamp,rev,page,status,follow=(r[c]for c in HEAD)
  assert k in lead and cat[k]['分类']=='E'and status and follow
  assert (t,a)==(cat[k]['作品'],cat[k]['署名']),k
  if k in links:assert u==links[k]['入口'] and ref=='sources/links.csv'
  else:
   assert ref==source(EXTRA[k]) and u.startswith('http://lgqm.huiji.wiki/wiki/')
   if north:assert '['+t+']('+u+') | '+a+' | 'in lines[EXTRA[k]-1],k
  if h:assert re.fullmatch('[0-9a-f]{64}',h)and ts
  if web:
   assert re.fullmatch('https://web.archive.org/web/[0-9]{14}/https?://.+',web)
   target=web.split('/',5)[-1]
   assert urlsplit(u).hostname==urlsplit(target).hostname and uri(u)==uri(target)
  if page:
   assert (web,rev,page)==tuple(rights[k][c]for c in ('旧页快照','旧页修订号','页面SHA256'))
   assert stamp and rev and web
   if src:assert sha((src/(k+'.tmp')).read_bytes())==page
  if src and h:
   b=(src/(k+'.json')).read_bytes()
   assert sha(b)==h and json.loads(b)['url']==u
   match=json.loads(b)['archived_snapshots'].get('closest')
   if web:assert match['url'].replace('http://web.archive.org/','https://web.archive.org/',1)==web
   if status=='未返回匹配快照':assert not match
 print('历史线索',len(lead),'核网址',len(rows),'核页面凭据',len(rights),'北朝原行'+('已核'if north else'未提供'),'采集件'+('已核'if src else'未提供'))
if __name__=='__main__':
 if len(sys.argv)not in (2,3,4):sys.exit('用法：python3 check-wayback-leads-122.py 补遗库 [北朝库 [采集件目录]]')
 check(*map(Path,sys.argv[1:]))
