"""只读复核《过年》卷次和查档记录。传入私存库、公库。"""
import sys,csv,re,io,json,hashlib
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
v,p=map(Path,sys.argv[1:3]);c=p/'sources/cloud';build=__name__=='__assemble__'
folder=Path('study348') if build else c
base=Path('study348/raw') if build else v/'cloud/348'
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(name,h,rr):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(rr)
 b=s.getvalue().encode('utf-8-sig');f=folder/(name+'-348.csv')
 if build:f.write_bytes(b)
 assert b==f.read_bytes()
k='S0121-3'
def third(f):return [a for a in rows(f)if a['编号']==k]
raw=third(p/'sources/collection-10-parts.csv')
chapters=third(c/'chapters-043.csv')
ann=third(c/'annex-043.csv')
auth={r['编号']:r for r in rows(p/'sources/collection-10-audio.csv')}
assert len(raw)==42 and len(chapters)==39 and len(ann)==4
d=c/'text'/k
doc=(d/'manuscript.txt').read_bytes()
assert sha(doc)=='e2434d5b318f5d349ae20e2829298a91a55319f5683b6a6d4c37fccd6e182f65'
assert b''.join(x.read_bytes()for x in sorted((d/'chapters').glob('*.txt')))==doc
parts=[]
for i,a in enumerate(chapters,1):
 b=(d/f'chapters/{i:03}.txt').read_bytes();x=raw[i-1]
 assert x['顺序']==a['顺序']==str(i)
 assert x['作品']=='过年三之开旗永平'and x['署名']=='Umikey'
 assert a['SHA256']==sha(b)and a['来源'].endswith('#pid'+x['发文号'])
 assert int(a['非空白字符'])==len(''.join(b.decode().split()))
 if i>=32:
  title='过年（'+'一二三四五六七八'[i-32]+'）'
  assert a['分件名'].endswith(title)and b.decode().strip().splitlines()[0].endswith(title)
  parts.append([k,i,a['分件名'],x['楼层'],x['发文号'],a['非空白字符'],sha(b),a['来源']])
assert parts[-1][4]=='532635203'
emit('newyear-parts','编号 部内章次 原题 楼层 发文号 非空白字符 分件SHA256 来源',parts)
notes=[];texts=[]
for i,r in enumerate(ann[1:],2):
 b=(v/f'cloud/043/{k}/附录/{i:03}.txt').read_bytes();texts.append(b.decode())
 x=raw[37+i]
 assert sha(b)==r['SHA256']==x['分件 SHA-256'] and r['来源'].endswith('#pid'+x['发文号'])
 notes.append([k,r['分件名'],x['发文号'],sha(b),r['来源']])
assert '业余游览拍摄集'in texts[0] and '业余游览拍摄集'in texts[1]
assert '此部完结'in texts[2]and '题写大纲'in texts[2]and '永平实业之北直隶战局'in texts[2]
for key,pid,day in [('S0121-1','532622417','25.6.12'),('S0121-2','532625353','25.7.18')]:
 r=auth[key];assert r['作者']=='Umikey' and r['作品'] in texts[0] and day+'连更五章'in texts[0]
 assert r['作者说明'].endswith('#pid'+pid)and r['完结日期']=='20'+day.replace('.','-')
 notes.append([key,'完结题注与第三部卷首互证',pid,ann[1]['SHA256'],r['作者说明']])
emit('newyear-series','编号 事项 发文号 对应第三部附录SHA256 来源',notes)
pages=[]
for key,tid,nums in [('S0121-1',20261,[1,2,3,4]),('S0121-2',20770,[1,2]),('S0065',21447,[1]),('S0068-04',22108,[1]),('S0056',22063,[1]),('S0056',22075,[1]),('S0121-4',20927,[12]),('S0063',10516,[1,2,3,4])]:
 for n in nums:
  i=len(pages);f=base/f'查档/{i}.json';j=json.loads(f.read_text())
  assert j['url']==f'https://lgqmonline.top/forum.php?mod=viewthread&tid={tid}&page={n}'and j['archived_snapshots']=={}
  pages.append([key,tid,n,i,j['url'],sha(f.read_bytes()),'动态页未返回快照'])
emit('receipts','编号 主题号 页码 回执号 地址 回执SHA256 结果',pages)
if not build:
 pr={r['编号']:r for r in rows(p/'production/list.csv')}
 assert pr['S0121']['可开始制作']=='否' and '第三部引唱待校'not in pr['S0121']['底稿依据']
 assert pr[k]['可开始制作']=='是'and pr[k]['版本指纹']==sha(doc)[:12]
 assert all(pr[r[0]]['可开始制作']=='否'for r in pages)
print('过年第三部39章与分章还原通过，八个同名章、三附录、两条完结依据、15份回执核合')
