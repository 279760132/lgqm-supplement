"""第147批，原发出处、权属、正文私存与章节逐件复核。只读，不下载。"""
from pathlib import Path
import csv,hashlib,html,io,json,re,unicodedata,difflib,subprocess,argparse
from urllib.parse import unquote,urlsplit
if not __debug__:raise SystemExit('请勿使用 -O')
BASE='43aabd4413813e1664a6e0d499f82fa0eee3a3c5';NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
PLANS={
811:('S0855','澳儒答问','猫仔很忙SS',4996599430,13693,'20190814002648','f16d5f1d255ba5d7979f44148fe7ca3a3a904eea00d6ec7c2a608c636c4343a1',448,784,[481,489,510,521,541,566,576,595,611,641],[('权属、题署及页脚',[440,443,444,445,446,447,448,449,450,451,452,784]),('作者引言及报名说明',range(474,478)),('附：【夏妖其人】人设',range(641,654)),('作者结语',[664,665])]),
790:('S0859','毛利人与澳宋的毁灭','ID密码丢失无数',4997865270,13487,'20190814002618','a813442db747c132ccf1c949d8fa31613e28fed6fc43da245a30dfcc314cbb07',449,644,[479,487,495,504,515,526,534],[('权属、题署及页脚',[440,443,444,445,446,447,448,449,450,451,452,453,644]),('作者引言',[472,473]),('我的思路',range(534,545))])}
PLANS[802]=('S0859','毛利人与澳宋的毁灭——威力加强版','ID密码丢失无数',5006024548,13629,'20190814002623','f4aa7ea39e218ccb138d96d0f47b01947aeafeadc6b674a8beaa9b2a4bbef16f',449,623,[468,482,492,501,512,523,554],[('权属、题署及页脚',[440,443,444,445,446,447,448,449,450,451,452,453,623])])
def location(i):return Path('S0859/异版/初版')if i==790 else Path(PLANS[i][0])
def revised(n,x):
 if n==504:return x.replace('太*%庙','太庙')
 if n==536:return x.replace('疯%zi','疯子')
 if n==552:return x.replace('沉沉默','沉默').replace('15分种','15分钟')
 return x
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return ''.join(z for z in unicodedata.normalize('NFKC',s).casefold()if z.isalnum())
def size(b):return len(''.join(b.decode().split()))
def pack(ls):return ('\n'.join(ls)+'\n').encode()
def overlap(b,y):return difflib.SequenceMatcher(None,norm(b.decode()),norm(y.decode('utf-8-sig')),autojunk=False).find_longest_match().size
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def clean(s):return html.unescape(re.sub('<[^>]*>','',s)).strip()
def url(i):
 _,name,_,_,_,ts,*_=PLANS[i]
 from urllib.parse import quote
 return 'https://web.archive.org/web/'+ts+'/http://lgqm.huijiwiki.com:80/wiki/'+quote(name)
def cells(i,t):
 if isinstance(t,dict):t=[t.get(j,"")for j in range(max(t)+1)]
 a=PLANS[i][-2];extras=PLANS[i][-1]
 return [[n for n in range(lo,hi)if t[n]]for lo,hi in zip(a,a[1:])],[[n for n in r if t[n]]for name,r in extras]
def source(i,src):
 u=src/f'idx{i}.tmp';b=u.read_bytes()
 k,name,author,tid,rev,stamp,h,link,footer,heads,_=PLANS[i]
 p=json.loads(u.with_suffix('.json').read_bytes())['archived_snapshots']['closest'];assert p['available']and p['url'].replace('http://web.','https://web.')==url(i)
 s=b.decode();t=['']+s.splitlines();v=[clean(z)for z in t]
 assert h==sha(b)and re.search(r'"wgRevisionId":\s*(\d+)',s)[1]==str(rev)
 assert name in v[440] and '版权归'in v[440] and v[444].startswith(author)
 assert f'tieba.baidu.com/p/{tid}'in t[link] and v[link+1].startswith('未完结'if i==802 else'完结')
 assert '未经特别声明'in v[footer]and 'CC BY-SA 3.0'in v[footer]
 assert [n for n,z in enumerate(t)if '<h2>'in z and 470<=n<footer]==(heads[1:-1]if i==802 else heads)
 assert not re.search(r'thread-(816|795|807)-|[?&]tid=(816|795|807)\b',s)
 a,r=cells(i,v);ns=sorted(sum(a+r,[]))
 assert len(ns)==len(set(ns))
 assert not [n for n in range(468,max(ns[:-1])+1)if v[n]and n not in ns and n>=468]
 return [[n,sha(t[n].encode()),v[n]]for n in ns]
def pieces(i,v):
 a,r=cells(i,v);t=[[v[n]for n in ns]for ns in a];att=[pack([v[n]for n in ns])for ns in r]
 raw=pack(['\n'.join(x)for x in t])
 if i==802:t=[[revised(n,v[n])for n in ns]for ns in a]
 parts=[('\n\n'.join(x)+('\n\n'if j<len(t)else'\n')).encode()for j,x in enumerate(t,1)]
 return raw,parts,att
def read(repo,p):return subprocess.check_output(['git','-C',repo,'show',BASE+':'+p])
def scopeaudit(pub,private):
 def by(p):return {q['编号']:q for q in rows(read(pub,p+'.csv'))}
 pro=by('production/list');cat=by('sources/cloud/catalog');ready=by('sources/cloud/ready')
 published=by('sources/cloud/text/index');scope=by('sources/cloud/scope-144')
 assert len(scope)==107 and len(ready)==867 and len(published)==760
 assert scope.keys()==ready.keys()-published.keys()
 assert sum(int(q['正文分件'])for q in scope.values())==273 and sum(int(q['非空白字符'])for q in scope.values())==335297
 files=0;terms=[]
 for k,q in scope.items():
  assert ready[k]['存本SHA256']==q['选本SHA256']==cat[k]['存本SHA256']
  assert pro[k]['可开始制作']=='是' and pro[k]['版本指纹'] and q['选本SHA256'].startswith(pro[k]['版本指纹'])
  if not private:continue
  folder=private/'cloud'/q['核稿批次']/k
  b=(folder/'02 整理正文.txt').read_bytes()
  assert sha(b)==q['选本SHA256'] and size(b)==int(q['非空白字符'])
  pp=sorted((folder/'分章').glob('*.txt'));assert len(pp)==int(q['正文分件'])
  assert ''.join(b.decode().split())==''.join(''.join(p.read_text(encoding='utf-8-sig')for p in pp).split())
  for pat in ('附录/*.txt','原件/*.txt','原件/*.csv','原页/*.txt','原页.json'):
   for f in folder.glob(pat):
    files+=1
    if re.search('转载|版权|授权',f.read_text(encoding='utf-8-sig')):terms.append((k,f.name))
 if private:
  assert files==98 and terms==[('S0816','原页.json')]
  s=(private/'cloud/144/S0816/原页.json').read_text(encoding='utf-8')
  assert '引用的时候'in s and '唯一的要求'in s and '版权归'in s and not re.search('自由转载|欢迎转载|跨站转载|同意转载',s)
  records=list((private/'records/audio').glob('*.*'));assert len(records)>=7
  for f in records:
   s=f.read_text(encoding='utf-8-sig')
   if f.suffix=='.json':s=json.dumps(json.loads(s),ensure_ascii=False)
   assert not re.search('澳儒答问|澳儒问答|猫仔很忙SS|毛利人与澳宋|毛利人和澳宋|ID密码丢失无数|夏妖其人|S0855|S0859',s,re.I)
 return pro,cat,by('sources/cloud/directory-135')
BOOKS={
811:(3625,9,1183,'bf81f1d13916c94365717b262e4cc646789b300f4f7fcc507243af3b0c16571e','d199e6ffdf2d2292c4096ff1c70625058a0283307626dc6d24f9eb297d0a20b9','6d30d186fe33e3fb55edba6b86d82d61cb90f1cee54da64353be5537952d7aac'),
790:(2776,6,755,'76bda72a5f710a845f27001f87b06b204f77bd43241ecefe6102abeb209dc21d','0f6cd1bc4e6d53fcb1150606603d19dd572eb9e1c42512ebfd8cabbe575e8102','f1e59a51e521d2455022ed704c473d8d6f8a99c24e1e52c9cbd55f8fc33e9422')}
BOOKS[802]=(7868,6,276,'fbe21e90c02fb27d5b56d45034883ff99c835a4edd2cbbcbbf100118b12282f7','5221a1b450c54871056b0540d5c2f375226ffa606c9b262af3bfdeeb858a910d','60b518b5cf13e32df9abb0d64079fb76f2b4bb26060de615c054de16be6857f8')
def check(pub,src=None,private=None,drafts=None,north=None,original=None):
 pro,cat,directory=scopeaudit(pub,private)
 if north:
  def line(tid,n):return subprocess.check_output(['git','-C',north,'show',NR+f':content/beichao/{tid}.md']).decode().splitlines()[n-1]
  assert '4996599430'in line(707385,130)and '澳儒答问'in line(707385,130)
  assert all(name in line(707639,n)and author in line(707639,n)for n,name,author in [(234,'澳儒答问','猫仔很忙SS'),(236,'毛利人与澳宋的毁灭','ID密码丢失无数'),(242,'威力加强版','ID密码丢失无数')])
  assert '威力加强版'in line(712662,278)
 if src or private:
  catalog=(private/'cloud/135/directory.tmp'if private else src/'同人作品列表.tmp').read_bytes()
  assert sha(catalog)==('08b5febc59c7850d09e8dabadba79aaa4d3e38e0b5727728230d7cf938e6cecf'if private else'6d412d9eeead31d7bd90e7168cd1c8e573f8c2aa6e765e0d5c78ef35bb335653')
  title=['']+[clean(z)for z in catalog.decode().splitlines()]
  assert title[10774:10777]==['802',PLANS[802][1],PLANS[802][2]]and title[10781]=='完结'
 details=[];obs={}
 for i,(k,name,author,tid,rev,stamp,h,link,footer,heads,aux)in PLANS.items():
  count,chapters,appendix,rawsha,fullsha,csvsha=BOOKS[i]
  if i in (811,790):
   assert cat[k]['分类']=='E'and cat[k]['署名']==author and pro[k]['作品']==name and pro[k]['可开始制作']=='否'
   assert directory[k]['目录序号']==str(i)and directory[k]['目录状态']=='完结'and directory[k]['目录署名']==author
   assert all(pro[k][key]=='未见'for key in ('已生成音频','已制成视频','已上传B站'))
  assert not any(q['版本指纹']and fullsha.startswith(q['版本指纹'])for q in pro.values())
  details.append([k,str(i),name,author,str(tid),str(rev),url(i),str(link),str(footer),h,csvsha,str(chapters),str(count),fullsha,'异版另存'if i==790 else'主选'])
  records=source(i,src)if src else None
  if drafts:
   root=drafts/location(i)
   orig=(root/'原件'/f'{rev}.csv').read_bytes()
   assert sha(orig)==csvsha
   archived=[[int(n),h,z]for n,h,z in (r.values()for r in rows(orig))]
   if records:assert archived==records
   records=archived
  if records:
   v={n:z for n,_,z in records};assert len(v)==len(records)
   if i==811:
    assert v[634]=='....' and '张岱'in v[484]and '张岱'in v[650] and ']]'in v[653]
   if i==790:
    assert v[504].startswith('四、')and v[515].startswith('四、')and '#ren'in v[507]and 'liu'in v[507]and v[508].count('*')==3
   raw,parts,att=pieces(i,v);full=b''.join(parts);obs[i]=full
   z=[x for x in full.decode().splitlines()if x];assert len(set(z))==len(z)
   s=norm(full.decode());assert len({s[j:j+16]for j in range(len(s)-15)})==len(s)-15
   if i==802:
    assert v[488][54:58]=='#ren' and '太庙'in v[486] and '太庙'in v[529]and '疯子'in v[471] and v[551]=='.'*13
    assert '发言结束'in v[552]and '议长'in v[552] and '葛元老'in v[553]
    assert v[504][109:111]=='*%'and v[536][118:121]=='%zi'and '沉沉默'in v[552]and '15分种'in v[552]
    assert full.decode().count('#ren')==1 and size(raw)==7873 and overlap(full,obs[790])==155
    assert overlap(full,read(pub,'sources/cloud/text/2182/chapters/013.txt'))==4
    if original:
     almanac=subprocess.check_output(['git','-C',original,'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/澳宋大事年表（草稿）.txt'])
     assert sha(almanac)=='4f370644aeca3ce49e4e07d02b3937659913139ac3489c68bbd015c569ab312e'
     assert difflib.SequenceMatcher(None,norm(full.decode()),norm(almanac.decode()),autojunk=False).find_longest_match()==(2125,579,86)
    if drafts:
     notes=rows((root/'原件/校记.csv').read_bytes());assert len(notes)==5
     for note,n in zip(notes,[488,504,536,552,553]):
      assert list(note.values())[:3]==[str(n),v[n],revised(n,v[n])]
   assert sha(raw)==rawsha and sha(full)==fullsha and size(full)==count and len(parts)==chapters
   assert sum(size(p)for p in att)==appendix and len(att)==len(aux)
   if i in (811,790):
    assert overlap(full,read(pub,'sources/cloud/text/2182/chapters/013.txt'))==3
    if private:
     item,=(private/'library').glob('*/原卷与补遗/1001 */正文')
     files=list(item.glob('*.txt'));assert len(files)==135
     key=norm(full.decode());nmax=7 if i==811 else 5
     text='\n'.join(norm(path.read_text(encoding='utf-8-sig'))for path in files)
     for goal in (nmax,nmax+1):
      tokens={key[j:j+goal]for j in range(len(key)-goal+1)}
      assert any(text[j:j+goal]in tokens for j in range(len(text)-goal+1))==(goal==nmax)
   if drafts:
    assert raw==(root/'00 存本.txt').read_bytes()and full==(root/'02 整理正文.txt').read_bytes()
    assert parts==[p.read_bytes()for p in sorted((root/'分章').glob('*.txt'))]
    assert att==[p.read_bytes()for p in sorted((root/'附录').glob('*.txt'))]
    extras=rows((root/'附录目录.csv').read_bytes());assert len(extras)==len(att)
    for j,(b,r)in enumerate(zip(att,extras),1):
     assert list(r.values())==[k,str(j),aux[j-1][0],str(size(b)),sha(b),url(i)]
    table=rows((root/'目录.csv').read_bytes());assert len(table)==len(parts);first=1
    for j,(b,r)in enumerate(zip(parts,table),1):
     stop=first+len(b.splitlines())-1
     assert list(r.values())==[k,str(j),b.decode().splitlines()[0],str(first),str(stop),str(size(b)),sha(b),url(i)]
     first=stop+1
 assert [list(r.values())for r in rows(Path(__file__).with_name('wiki-books-147.csv').read_bytes())]==details
 print('107项公开范围及本批书目通过。已核参数',*[m for m,v in [('pub',pub),('src',src),('private',private),('drafts',drafts),('north',north),('original',original)]if v])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('pub','--src','--private','--drafts','--north','--original'):p.add_argument(k,type=Path)
 check(**vars(p.parse_args()))
