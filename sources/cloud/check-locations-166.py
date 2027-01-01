"""复查存页回执、五项原目录及《旱码头》原卷与项目分集。参数为补遗库、私库、原库。"""
import sys,hashlib,re,csv,json,unicodedata,subprocess,html
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def load(p):
 with p.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def dry(v,o):
 hist=v/'library/临高启明同人底稿总集'
 hs={r['原序']:r for r in load(hist/'底稿索引.csv')if r['卷号']=='1010'and '0412'<=r['原序']<='0425'}
 rev='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
 loc=[r for r in load(hist/'核对/合订本定位.csv')if r['原编号']=='S0318']
 movies=[r for r in load(v/'records/audio/逐集视频.csv')if r['卷号']=='1010'and '旱码头'in r['标题']]
 assert len(loc)==len(movies)==10 and len(hs)==14
 ans=[]
 for j,i in enumerate([*range(412,419),423,424,425]):
  k=str(i).zfill(4);q=hs[k];m=movies[j];l=loc[j]
  title='旱码头（'+'一二三四五六七八九十'[j]+'）'
  assert m['标题']==f'P{i}-第{i}章 '+title and q['篇名']==title and m['CID'] and m['SHA256']
  a=(hist/q['文件']).read_bytes()
  assert sha(a)==q['SHA256']==l['SHA256'] and l['底稿']==q['文件']
  path='content/1010/'+k+'.md'
  b=subprocess.check_output(['git','-C',o,'show',rev+':'+path])
  t=norm(a.decode('utf-8-sig'))
  assert t==norm(b.decode('utf-8-sig').split('---',2)[-1]) and q['来源'].endswith(rev+'/'+path)
  ans.append(dict(zip('原号 合读卷 正文序 存档文件序 篇名 分P标题 分P序 归一字数 归一SHA256 存档SHA256 来源'.split(),['S0318','1010',k,Path(q['文件']).name[:4],title,m['标题'],m['分P'],str(len(t)),sha(t.encode()),sha(a),q['来源']])))
 assert not any('旱码头'in hs['0'+str(i)]['篇名']for i in range(419,423))
 return ans
if __name__=='__main__':
 p,v,o=map(Path,sys.argv[1:]);d=v/'cloud/166';c=p/'sources/cloud'
 assert dry(v,o)==load(c/'wharf-166.csv')
 lines=(v/'cloud/135/directory.tmp').read_text().splitlines()
 for r in load(c/'leads-166.csv'):
  n=int(r['题名行'])
  cells=[html.unescape(re.sub('<[^>]+>','',x)).strip()for x in lines[n-2:n+8]]
  assert cells==[r[k]for k in '目录序号 作品 署名 主题 地点 首发 末更 目录状态 转正 目录千字'.split()]
  assert r['入口'] in lines[n-1]
 for r in load(c/'receipts-166.csv'):
  b=(d/'回执'/r['文件']).read_bytes()
  assert r['SHA256']==sha(b) and json.loads(b)==dict(url=r['原入口'],archived_snapshots={})
 print('十节分集与原卷、五条旧题录、十二个查档回执均核合')
