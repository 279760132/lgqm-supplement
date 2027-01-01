"""复验第122批旧 Wiki 快照的原署及声明。只读历史记录和可选的私存快照，不联网。"""
from pathlib import Path
from urllib.parse import unquote,urlsplit
import csv,hashlib,html,io,re,subprocess,sys,unicodedata
if not __debug__:raise SystemExit('请勿使用 -O')
PUB='0184350e5dcd21fc0fe29e38fc8bdc9df3941be4'
HEAD=['编号','旧页作品','原署平台','旧页署名','旧页修订号','快照时间UTC','题首声明行','题首声明行SHA256','署名栏行','旧页原帖链接','页脚行','页脚行SHA256','旧页快照','适用范围','页面SHA256']
FILE=Path(__file__).with_name('wiki-rights-122.csv')
def sha(b):return hashlib.sha256(b).hexdigest()
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def text(s):return ''.join(html.unescape(re.sub(r'<[^>]+>','',s)).split())
def fold(s):return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold()if c.isalnum())
def path(u):return unquote(urlsplit(u).path).replace('_',' ').strip('/')
def probe(src,k,page):
 b=(src/(k+'.tmp')).read_bytes()
 s=b.decode('utf-8')
 lines=['']+s.splitlines()
 title=html.unescape(re.search('<title[^>]*>(.*?)</title>',s,re.S)[1].split(' - 临高启明')[0])
 rev=re.search(r'"wgRevisionId":\s*(\d+)',s)[1]
 i,=[i for i,l in enumerate(lines)if '版权归'in l]
 j,=[i for i,l in enumerate(lines)if '本站文字内容若未经特别声明'in l]
 a,=[i for i,l in enumerate(lines)if '作者ID'in l and re.search('百度贴吧|官方论坛|北朝论坛',l)]
 def dig(n):return sha((lines[n]+'\n').encode())
 assert text(lines[i])=='《临高启明》同人作品《'+title+'》版权归《临高启明》版权方和同人作者所有；为方便阅读，WIKI编辑仅进行必要的区分章节。',k
 assert text(lines[j])=='本站文字内容若未经特别声明，则遵循协议CCBY-SA3.0协议，转载请务必注明出处。此协议与百度百科不相容，请勿转载至百度百科！'
 assert '模板:同人作品版权声明'in s
 assert 'creativecommons.org/licenses/by-sa/3.0/deed.zh'in lines[j]
 stamp=re.search(r'web.archive.org/web/(\d{14})/https?://creativecommons.org/',lines[j])[1]
 assert page.startswith('https://web.archive.org/web/'+stamp+'/')
 assert fold(path(page.split('/',5)[5])[5:])==fold(title),k
 info=''.join(lines[a:a+12])
 platform,w=re.search(r'作者ID(百度贴吧|官方论坛|北朝论坛)(.*?)同人重要信息',text(info)).groups()
 link,=re.findall(r'href="[^"]*?(https?://(?:tieba.baidu.com/p/[0-9]+|(?:lgqm\.(?:gq|top)|bbs\.northdy\.com)/thread-[0-9-]+\.html))',info)
 body=text(''.join(lines[i+1:j]))
 if k=='S0343':
  # 剧情中的元老院和商贸授权，四处均非作品的使用条件。
  assert [n for n in range(i+1,j)if '授权'in text(lines[n])]==[803,804,805,806]
  assert all('元老院授权'in text(lines[n])for n in range(803,807))
  body=body.replace('元老院授权','')
 assert not re.search('转载|授权|版权归|禁止改编|不得改编|有声|演播|播讲|配音|翻录|朗读|公开许可|知识共享|著作权',body),k
 return list(map(str,[k,title,platform,w,rev,stamp,i,dig(i),a,link,j,dig(j),page,'通用许可覆盖同人全文待核',sha(b)]))
def compare(src,selected):
 from lxml import html as htmltree
 parts=sorted((selected/'分章').glob('*.txt'))
 assert len(parts)==52
 b=b'\n'.join(p.read_bytes()for p in parts)
 assert b==(selected/'02 整理正文.txt').read_bytes()
 assert sha(b)=='0ab8cb5afe1ec79fd1428be5c7ae8c231512231b6c77b65c098afaf572539a6c'
 page=htmltree.fromstring((src/'S0343.tmp').read_text(encoding='utf-8')).get_element_by_id('mw-content-text')
 normalized=fold(page.text_content())
 different=[];prev=0
 for n,p in enumerate(parts,1):
  x=fold(''.join(p.read_text(encoding='utf-8').splitlines()[1:]))
  start=normalized.index(x[:28],prev);end=normalized.index(x[-30:],start)+30
  prev=end;y=normalized[start:end]
  if x==y:continue
  different.append(n)
  if n==2:assert x[:58]==y[:58]and x[67:]==y[72:]
  elif n==3:assert x[:1185]==y[:1185]and x[1187:]==y[1187:]and (x[1185:1187],y[1185:1187])==('精力','经历')
  elif n==21:assert x[:1383]+x[1391:]==y and all('ARABIC'in unicodedata.name(c)for c in x[1383:1391])
 assert different==[2,3,21]
 print('S0736 现存52节顺次匹配，49节归一同文，另3节已定位异文。')
def check(pub,src=None,selected=None):
 rows=list(csv.reader(io.StringIO(FILE.read_text(encoding='utf-8-sig'))))
 assert rows[0]==HEAD and len(rows)>1 and len(set(r[0]for r in rows))==len(rows)
 def old(path):return csv.DictReader(io.StringIO(git(pub,PUB,'sources/'+path).decode('utf-8-sig')))
 cat={r['编号']:r for r in old('cloud/catalog.csv')}
 links={r['编号']:r['入口']for r in old('links.csv')if 'huijiwiki.com/wiki/'in r['入口']}
 for r in rows[1:]:
  k=r[0]
  assert cat[k]['分类']=='E'
  source=k
  if k=='S0343':
   assert (cat[k]['署名'],r[3],r[9])==('九曲通洋','bbbullet','http://bbs.northdy.com/thread-730671-1-1.html')
   assert 'thread-3562-' in cat[k]['来源'] and '730671.md'in cat['S0736']['来源']
   source='S0736'
  assert fold(cat[source]['署名'])==fold(r[3]),k
  assert r[12].startswith('https://web.archive.org/web/'+r[5]+'/')
  target=r[12].split('/',5)[5]
  assert urlsplit(target).hostname in ('lgqm.huijiwiki.com','lgqm.huiji.wiki')
  if k in links:assert path(target)==path(links[k]),k
  else:assert fold(path(target)[5:])==fold(cat[k]['作品']),k
  assert fold(path(target)[5:])==fold(r[1]),k
  if source==k and '/thread-' in cat[k]['来源']and '/thread-'in r[9]:assert path(cat[k]['来源'])==path(r[9]),k
  assert all(re.fullmatch('[0-9a-f]{64}',r[i])for i in (7,11,14))
  assert 0<int(r[6])<int(r[8])<int(r[10])
  if src:assert probe(src,k,r[12])==r,k
 if selected:compare(src,selected)
 print(len(rows)-1,'条旧题录与原署核对通过。','已核本地快照、页首、署名、页脚及散列。'if src else'未提供快照。')
if __name__=='__main__':
 if len(sys.argv)not in (2,3,4):sys.exit('用法：python3 check-wiki-rights-122.py 补遗库 [本地快照目录 [S0736私存目录]]')
 check(*map(Path,sys.argv[1:]))
