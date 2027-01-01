"""灰机Wiki旧页权属声明与通用许可。只读六份已有网页快照及固定历史提交。"""
from pathlib import Path
import csv,hashlib,html,io,re,subprocess,sys
from urllib.parse import quote
if not __debug__:raise SystemExit('请勿使用 -O')
PUB='5c447d983e752486f98f40b6ef54517e1a065285'
OLD='adbc76d107bd99062c095ca3a38c1b2ce1a473f5'
KEYS=['S0724','S0769','S0770','S0771','S0772','S0773']
HEAD=['编号','作品','贴吧署名','旧页修订号','快照时间UTC','题首声明行','题首声明行SHA256','署名栏行','贴吧原帖','页脚行','页脚行SHA256','旧页快照','适用范围']
def sha(b):return hashlib.sha256(b).hexdigest()
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def text(s):return ''.join(html.unescape(re.sub(r'<[^>]+>','',s)).split())
def probe(src,k):
 s=(src/(k+'.tmp')).read_text(encoding='utf-8')
 lines=['']+s.splitlines()
 title=html.unescape(re.search('<title[^>]*>(.*?)</title>',s,re.S)[1].split(' - 临高启明')[0])
 rev=re.search(r'"wgRevisionId":\s*(\d+)',s)[1]
 i,=[i for i,l in enumerate(lines)if '版权归'in l]
 j,=[i for i,l in enumerate(lines)if '本站文字内容若未经特别声明'in l]
 a,=[i for i,l in enumerate(lines)if '作者ID'in l and '百度贴吧'in l]
 def dig(n):return sha((lines[n]+'\n').encode())
 assert text(lines[i])=='《临高启明》同人作品《'+title+'》版权归《临高启明》版权方和同人作者所有；为方便阅读，WIKI编辑仅进行必要的区分章节。'
 assert text(lines[j])=='本站文字内容若未经特别声明，则遵循协议CCBY-SA3.0协议，转载请务必注明出处。此协议与百度百科不相容，请勿转载至百度百科！'
 assert '模板:同人作品版权声明'in s
 assert 'creativecommons.org/licenses/by-sa/3.0/deed.zh'in lines[j]
 stamp=re.search(r'web.archive.org/web/(\d{14})/https?://creativecommons.org/',lines[j])[1]
 page='https://web.archive.org/web/'+stamp+'/https://lgqm.huijiwiki.com/wiki/'+quote(title)
 assert page in s
 w=re.search(r'作者ID百度贴吧(.*?)同人重要信息',text(''.join(lines[a:a+5])))[1]
 link,=re.findall(r'href="[^"]*?(https?://tieba.baidu.com/p/[0-9]+)',s)
 body=text(''.join(lines[i+1:j]))
 assert not re.search('转载|授权|版权归|禁止改编|不得改编|有声|演播|播讲|配音|翻录|朗读|公开许可|知识共享|著作权',body)
 return [k,title,w,rev,stamp,i,dig(i),a,link,j,dig(j),page,'通用许可覆盖同人全文待核']
def check(pub,src=None):
 rows=list(csv.reader(Path(__file__).with_name('wiki-rights-120.csv').read_text(encoding='utf-8-sig').splitlines()))
 assert rows[0]==HEAD and [r[0]for r in rows[1:]]==KEYS
 def old(path):return {r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PUB,'sources/cloud/'+path).decode('utf-8-sig')))}
 cat=old('catalog.csv')
 for r in rows[1:]:
  k=r[0];assert (cat[k]['作品'],cat[k]['署名'])==tuple(r[1:3])
  assert cat[k]['分类']=='E'and cat[k]['来源'] in r[11]
  if src:assert list(map(str,probe(src,k)))==r,k
 v=old('release-033.csv')['S0774']
 assert '仅公开书目'in str(v)and '旧页待核'in str(v)
 full=git(pub,OLD,'sources/cloud/text/S0774/manuscript.txt')
 assert sha(full)in list(v.values())
 assert '明确适用于该作者、该作品和整篇转载' in git(pub,PUB,'sources/cloud/release-033.md').decode()
 print('六条原题录及S0774历史发布核对通过。','已核六个快照的权属、署名和页脚。'if src else'未提供快照。')
if __name__=='__main__':
 if len(sys.argv)not in (2,3):sys.exit('用法：python3 check-wiki-rights-120.py 补遗库 [六份本地快照目录]')
 check(*map(Path,sys.argv[1:]))
