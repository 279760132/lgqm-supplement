"""输入本批存档目录，离线复核目录题名、署名、状态及每条入口。"""
import csv,re,hashlib,sys
from pathlib import Path
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
a=(Path(sys.argv[1])/'directory.tmp').read_bytes()
assert hashlib.sha256(a).hexdigest()=='08b5febc59c7850d09e8dabadba79aaa4d3e38e0b5727728230d7cf938e6cecf'
assert b'FILE ARCHIVED ON 21:33:06 Dec 03, 2022' in a and b'"wgRevisionId":32087' in a
rs={tr[0].text_content().strip():tr for tr in html.fromstring(a.decode()).get_element_by_id('mw-content-text').xpath('.//tr') if len(tr)>=8 and tr[0].text_content().strip().isdigit()}
assert set(rs)==set(map(str,range(1442)))
d=list(csv.DictReader(Path(__file__).with_name('directory-135.csv').open(encoding='utf-8-sig')))
assert len(d)==len({r['编号']for r in d})==58
def norm(s):return re.sub(r'[\W_]+','',s).lower()
for r in d:
 tr=rs[r['目录序号']]
 assert all(r[n]==tr[i].text_content().strip() for n,i in zip('目录题名 目录署名 起更 目录末更 目录状态 目录千字'.split(),(1,2,5,6,7,9)))
 assert norm(r['作品'])==norm(r['目录题名'])
 assert any(x.get('href').endswith('/'+r['另版入口']) and x.sourceline==int(r['源行']) for x in tr[1].xpath('.//a[@href]'))
 assert (norm(r['项目署名'])==norm(r['目录署名']))==(r['署名核对']=='同署')
print('1442项题录，58条入口与来源行一致')
