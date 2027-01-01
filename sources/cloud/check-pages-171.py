"""参数为公开库、原书库和灰机存页目录。复核旧页范围与栏目。"""
from pathlib import Path
from lxml import html
import sys,subprocess,csv,hashlib,urllib.parse,unicodedata,re
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def load(f):
 with f.open(encoding='utf-8-sig')as s:return list(csv.DictReader(s))
def calc(P,O,src):
 idx={r['原序']:r for r in load(P/'sources/cloud/rescreen-103.csv')}
 result=[]
 for i,j,start,stop,tid in [(268,35,473,524,9974),(269,36,473,497,9707),(1190,824,315,627,44090851),(1202,825,470,577,44166230)]:
  z=(src/f'idx{i}.tmp').read_bytes()
  p=html.fromstring(z.decode()).get_element_by_id('mw-content-text')
  rev=re.search(r'wgRevisionId":(\d+)',z.decode())[1]
  row=idx[str(j)]
  path=urllib.parse.unquote(row['固定来源'].split('/data/')[-1])
  b=subprocess.check_output(['git','-C',O,'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/'+path])
  assert sha(b)==row['来源页SHA256']
  u=norm(b.decode())
  nodes=[x for x in p.xpath('.//p|.//h2')if start<=x.sourceline<=stop and x.text_content().strip()]
  same=[x for x in nodes if norm(x.text_content())in u]
  assert any(str(tid)in x.get('href')for x in p.xpath('.//a[@href]'))
  kind={268:'军校教材提纲和年代列表',269:'教材构思、战例示意',1190:'相声改编，402行引唱另核',1202:'三口相声，491行起快板另核，579行起评论分开'}[i]
  result.append([i,j,row['页题'],row['旧目署名'],rev,tid,start,stop,len(nodes),len(same),'、'.join(str(x.sourceline)for x in nodes if x not in same),sha(z),sha(b),kind,row['固定来源']])
 return result
if __name__=='__main__':
 P,O,src=map(Path,sys.argv[1:])
 assert [list(x.values())for x in load(P/'sources/cloud/genres-171.csv')]==[list(map(str,r))for r in calc(P,O,src)]
 print('四份旧页复核通过')
