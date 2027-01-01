"""只读第123批基线的94条书目。可附八个旧页的本地网页字节复验。"""
from pathlib import Path
from urllib.parse import unquote,urlsplit
import re,sys,subprocess,csv,io,hashlib,html
if not __debug__:raise SystemExit('请勿使用 -O')
PR='f69b20bccbc73d7c3b8bc80e777605636ef9942d'
T={'2087':(452,[485]),'2134':(440,[513]),'2205':(459,[868,995]),'2479-02':(444,[]),'2579-02':(444,[625]),'2596':(461,[]),'2678':(452,[494]),'2731':(452,[497])}
HEAD=['对应原号','旧页题名','题录署名','署名行起','修订号','权属行','权属行SHA256','页脚行','页脚行SHA256','剧情内授权字样行','历史快照','页面SHA256']
def sha(b):return hashlib.sha256(b).hexdigest()
def text(s):return ''.join(html.unescape(re.sub('<[^>]+>','',s)).split())
def ids(k):return {'2479-02':'2479-02、2479-03','2579-02':'2579-02、2579-07'}.get(k,k)
def probe(d,k,name,u):
 b=(d/(k+'.tmp')).read_bytes();s=b.decode('utf8');lines=['']+s.splitlines()
 rev=re.search(r'"wgRevisionId":\s*(\d+)',s)[1]
 title=html.unescape(re.search('<title[^>]*>(.*?)</title>',s,re.S)[1].split(' - 临高启明')[0])
 i,=[m for m,l in enumerate(lines)if '版权归'in l]
 j,=[m for m,l in enumerate(lines)if '本站文字内容若未经特别声明'in l]
 assert '版权归《临高启明》版权方和同人作者所有'in text(lines[i])
 assert 'creativecommons.org/licenses/by-sa/3.0/'in lines[j]
 assert re.search(r'/web/(\d{14})/',u)[1]in lines[j]
 a,words=T[k]
 assert all(w in text(''.join(lines[a:a+2]))for w in name.split(' / ')),k
 assert [m for m in range(i,j)if '授权'in text(lines[m])]==words,k
 assert not re.search('转载|转贴|转帖|请勿转|开放许可|授予许可|同意发布|允许发布|朗读权|禁止改编|禁止有声|不得改编|著作权|知识共享',text(''.join(lines[i+1:j]))),k
 if k=='2596':assert '原作者为SC论坛的dhunter221'in text(lines[475])
 if k=='2479-02':assert '外＃￥残￥＃内＆＾%忍'in text(lines[892])
 if k=='2579-02':assert [m for m in range(i,j)if '改编'in text(lines[m])]==[574,1121,1146]
 def dig(q):return sha((lines[q]+'\n').encode())
 return list(map(str,[ids(k),title,name,a,rev,i,dig(i),j,dig(j),'、'.join(map(str,words)),u,sha(b)]))
def check(pub,src=None):
 def rows(path):
  t=subprocess.check_output(['git','-C',pub,'show',PR+':'+path]).decode('utf-8-sig')
  return {x['编号']:x for x in csv.DictReader(io.StringIO(t))}
 prod=rows('production/list.csv')
 ready=rows('sources/cloud/ready.csv');scope=rows('sources/cloud/scope-120.csv');online=rows('sources/cloud/text/index.csv')
 assert len(scope)==94 and len(online)==760 and len(ready)==854 and scope.keys()==ready.keys()-online.keys()
 for k,d in scope.items():
  assert d['选本SHA256']==ready[k]['存本SHA256'] and d['选本SHA256'].startswith(prod[k]['版本指纹'])and prod[k]['版本指纹']and prod[k]['可开始制作']=='是'
 data=list(csv.reader(Path(__file__).with_name('rights-125.csv').read_text(encoding='utf-8-sig').splitlines()))
 assert data[0]==HEAD and [r[0]for r in data[1:]]==list(map(ids,T))
 for row in data[1:]:
  k=row[0].split('、')[0];u=row[10];assert u.startswith('https://web.archive.org/web/')
  url=u.split('/',5)[5];assert urlsplit(url).hostname=='lgqm.huijiwiki.com'
  for key in row[0].split('、'):
   assert scope[key]['署名']==row[2]
   assert unquote(urlsplit(url).path.split('/wiki/')[-1]).replace('_',' ')==unquote(urlsplit(scope[key]['来源']).path.split('/wikitext/')[-1]).removesuffix('.txt').replace('_',' '),k
  if src:assert probe(src,k,row[2],u)==row,k
 print('基线854个开工号，760公开选本，94仅书目。八页对应十项。','已核原页面。'if src else'未提供原页面。')
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
