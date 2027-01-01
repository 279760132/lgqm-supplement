"""第148批五页题署、授权范围与2684旧稿离线核对。仅输出汇总数字。"""
import argparse,csv,hashlib,html,io,json,re,subprocess
from pathlib import Path
from urllib.parse import unquote
if not __debug__:raise SystemExit('核验请勿使用 -O')
BASE='618aa4274874ee64c7aa3bf63f9449f4777eb02f'
ORIGINAL='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
HEAD='题录编号,对应稿,旧目录序号,题名,目录署名,页内署名,作品署名行,来源平台,页面标注原帖,原帖行,官坛待核,北朝投票行,页面状态,末更,修订号,题首声明行,题首SHA256,页脚行,页脚SHA256,快照,页面SHA256'.split(',')
POS='编号,顺序,修订16798行,原库行,016存本及选本行,非空白字符,净段SHA256,016选段SHA256,处理'.split(',')
META={
'S0368':(966,'月夜深人静',5255812846,13322,352,16798,436,440,444,537),
'S0675':(977,'ralfa',5315923049,982,706,16783,436,440,444,644),
'S0677':(965,'红的领巾',5247534745,971,258,16663,436,440,444,557),
'S0678':(952,'ziming zhang',29026585,957,228,16535,436,440,444,546),
'S0831':(969,'文革的过来人',5275687367,974,216,16686,458,461,465,572)}
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(x):return html.unescape(re.sub('<[^>]*>','',x)).strip()
def get(repo,ref,p):return subprocess.check_output(['git','-C',repo,'show',ref+':'+p])
def table(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def csvrows(name):return list(csv.reader(io.StringIO(Path(__file__).with_name(name+'-148.csv').read_text(encoding='utf-8-sig'))))
def probe(k,src,d):
 idx,w,tid,back,num,rev,start,n,m,end=META[k]
 path=src/f'idx{idx}.tmp';b=path.read_bytes();s=b.decode()
 t=['']+s.splitlines();v=[clean(x)for x in t]
 rec=json.loads(path.with_suffix('.json').read_bytes())['archived_snapshots']['closest']
 uri=rec['url'].replace('http://web.','https://web.')
 assert rec['available']and str(rec['status'])=='200'and uri.startswith('https://web.archive.org/web/'+rec['timestamp']+'/')
 assert unquote(uri).endswith('/wiki/'+d['目录题名'])and re.search(r'"wgRevisionId":\s*(\d+)',s)[1]==str(rev)
 assert w+'同人重要信息'in v[n] and '《'+d['目录题名']+'》版权归《临高启明》版权方和同人作者所有'in v[start]
 assert '未经特别声明'in v[end]and 'creativecommons.org/licenses/by-sa/3.0/'in t[end]
 platform='知乎专栏'if idx==952 else'百度贴吧'
 url=('https://zhuanlan.zhihu.com/p/'if idx==952 else'https://tieba.baidu.com/p/')+str(tid)
 assert '/'+url+'"'in t[m] and not re.search(r'thread-\d+|[?&]tid=\d+',s)
 assert v[m+1].startswith('未完结')and v[m+3].startswith(d['目录末更'])
 assert not re.search('转载|禁止改编|禁止播讲|有声书|允许发布',''.join(v[m+1:end]))
 asserted=[j for j in range(m+1,end)if '授权'in v[j]]
 if idx==977:
  assert '修改版'in v[444] and asserted==[570] and '授权连锁经营'in v[570]
  assert len(v[469])==88 and t[469].count('<a ')==2
  assert sha(v[469][:48].encode())=='2de03547d17d48f1df59d9ce8447c0a259780deed0ff44c6458301ad4692add6'
  assert sha(v[469][48:].encode())=='313278a84e5849f809cec6d2d4ada3c51283880735fd907c6a6c5a38fef6d25f'
  assert all(v[a][p-1:p+1]=='**'for a,p in [(480,29),(481,11),(523,17)])
 else:assert not asserted
 if idx==965:assert v[473][150]=='《'and v[473][156]=='》'and v[475][278:280]=='**'
 if idx==952:assert '知乎：ziming zhang'in v[n]and '编者序'in v[457]and v[458]=='作者：李筌'
 if idx==969:assert '革去掉命'in v[m] and '第一次写同人'in v[475]
 if idx==966:assert [j for j in range(450,471)if v[j]]==[454,455,*range(457,466)]
 def h(j):return sha((t[j]+'\n').encode())
 return list(map(str,[k,'2684'if idx==966 else k,idx,d['目录题名'],d['目录署名'],w,n,platform,url,m,d['原线索'],num,'未完结',d['目录末更'],rev,start,h(start),end,h(end),uri,sha(b)])),v
def segments(vers):
 result=[]
 for j,(a,b)in enumerate(zip([454,455,*range(457,466)],[38,39,*range(43,60,2)]),1):
  pos=2*j-1;s=vers[a]
  if a==462:
   assert s[289]=='"'and [m.span()for m in re.finditer(r'\*+',s)]==[(293,295),(304,307)]
   y=s[:289]+'“'+s[290:];desc='校读仅第290列改开引号，294–295、305–307两组仍遮字'
  else:
   y=s;desc='涉及歌曲，仅记位置及指纹'if a==458 else'三方净段相同'
  result.append(list(map(str,['2684',j,a,b,pos,len(''.join(s.split())),sha(s.encode()),sha(y.encode()),desc])))
 return result
def check(pub,src=None,private=None,original=None,north=None,drafts=None):
 def read(p):return table(get(pub,BASE,p))
 def by(p):return {q['编号']:q for q in read(p)}
 directory=by('sources/cloud/directory-135.csv');cat=by('sources/cloud/catalog.csv')
 pro=by('production/list.csv');ed=by('sources/cloud/editions-016.csv')['2684']
 assert cat['2684']['分类']=='D'and cat['2684']['署名']=='月夜深人静'and ed['整理SHA256']==cat['2684']['存本SHA256']
 assert cat['S0368']['署名']=='剑客春秋'and cat['S0368']['作品']==cat['2684']['作品']
 links=csvrows('wiki-rights');parts=csvrows('cheng-pairs')
 assert links[0]==HEAD and parts[0]==POS and len(links)==6 and len(parts)==12
 assert sum(int(q[5])for q in parts[1:])==2381
 assert all(q[2]==str(i)and q[4]==str(2*j-1)for j,(i,q)in enumerate(zip([454,455,*range(457,466)],parts[1:]),1))
 assert all((q[6]!=q[7])==(q[2]=='462')for q in parts[1:])
 if north:poll=['']+get(north,NORTH,'content/beichao/753128.md').decode().splitlines()
 for k,row in zip(META,links[1:]):
  idx,w,tid,back,num,rev,start,n,m,end=META[k];d=directory[k]
  assert cat[k]['分类']=='E'and pro[k]['可开始制作']=='否'
  assert d['目录署名']==w.replace(' ','') and d['目录序号']==str(idx) and d['目录状态']=='未完结'
  assert d['原线索']==cat[k]['来源']==f'https://lgqmonline.top/thread-{back}-1-1.html'
  assert row[:7]==[k,'2684'if idx==966 else k,str(idx),d['目录题名'],d['目录署名'],w,str(n)]
  assert row[8].endswith('/p/'+str(tid)) and row[10]==d['原线索']and row[14]==str(rev)
  if north:assert d['目录题名']in poll[num].replace('Hua','华') and w not in poll[num]
  if src:
   computed,v=probe(k,src,d);assert row==computed
   if idx==966:assert segments(v)==parts[1:]
  if drafts and idx!=966:
   obj=json.loads((drafts/k/'原页.json').read_bytes())
   assert obj['原响应SHA256']==row[-1]and obj['旧页']==row[-2] and w in obj['页头']
   assert any(url.endswith('/p/'+str(tid))for url in obj['引用'])
   if idx==977:assert sha(obj['节点']['469'][1].encode())=='313278a84e5849f809cec6d2d4ada3c51283880735fd907c6a6c5a38fef6d25f'
 if original:
  b=get(original,ORIGINAL,'data/wikitext/程咏昕的一双儿女.txt')
  assert sha(b)=='067b3436ebfc32371cd790247bdeaaf18a66213839aad0a78fe1ef4b97bee7a3'
  v=['']+b.decode().splitlines();assert '月夜深人静'in v[10]and '5255812846'in v[11]and '未完结'in v[26]
  for q in parts[1:]:assert sha(v[int(q[3])].strip().encode())==q[6]
 if private:
  for name,col,field in [('00 存本.txt',6,'基线SHA256'),('02 整理正文.txt',7,'整理SHA256')]:
   b=(private/'cloud/016/2684'/name).read_bytes();assert sha(b)==ed[field]
   v=['']+b.decode().splitlines();assert len(v)==22
   for q in parts[1:]:assert sha(v[int(q[4])].strip().encode())==q[col]
 print('五页来源和2684十一段位置已核。已核参数',*[k for k,v in [('pub',pub),('src',src),('original',original),('private',private),('north',north),('drafts',drafts)]if v])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('pub','--src','--original','--private','--north','--drafts'):p.add_argument(k,type=Path)
 check(**vars(p.parse_args()))
