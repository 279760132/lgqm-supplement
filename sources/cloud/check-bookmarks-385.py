"""传入只读原库根目录及私库根目录，核查四条线索与历史查档回执。"""
from pathlib import Path
import json
if not __debug__:raise SystemExit('须启用断言')
build=__name__=='__assemble__'

import csv,subprocess,sys,hashlib
BASE='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
o,v=map(Path,sys.argv[1:3]);d=Path(__file__).parent
rows=[['编号','原库修订或私档','对照文件','起行','末行','全件SHA256','见证行SHA256（原换行）','结论']]
def test(k,path,first,last,yes,no,msg):
    rel=path if path.startswith('library/') else 'data/wikitext/'+path+'.txt'
    src='私档' if rel.startswith('library/') else BASE
    b=(v/rel).read_bytes() if src=='私档' else subprocess.check_output(['git','-C',o,'show',BASE+':'+rel])
    part=b''.join(b.splitlines(keepends=True)[first-1:last]);s=part.decode()
    assert all(z in s for z in yes)and not any(z in s for z in no)
    rows.append([k,src,rel,first,last,hashlib.sha256(b).hexdigest(),hashlib.sha256(part).hexdigest(),msg])
test('S0490','元老院的黑历史',640,644,['黑历史五十三','打倒万恶的元老院','掉水里'],['阿才'],'2178 口号命中，落水等例中的契卡笑话，无法对应官坛9574')
test('S0490','澳宋野史系列',72,78,['落入道旁河中','打倒万恶的元老院'],['阿才'],'2594 第五则长者落水，口号命中，无法对应官坛9574')
test('S0281','澳宋自然资源部的故事',16,43,['易优','tid=4287','护士王语嫣的南吕宋回忆录','未完结','余鱼'],[],'官坛4287所示锚文错题，35至43仅简介，正文仍需查证')
test('S0015','library/临高启明同人底稿总集/原卷与补遗/2018 青澳往事/补充材料/0001 P18 · 青澳往事-作者附言.txt',151,151,['平越事记','东江镇战略'],[],'2018 作者附言提未完书单，无官坛16605独立正文')
test('S0105','library/临高启明同人底稿总集/原卷与补遗/2018 青澳往事/补充材料/0001 P18 · 青澳往事-作者附言.txt',149,151,['平越事记','西洋殖民殇'],[],'与平越事记并列，无21387号正文')
def emit(name,rr):
 p=d/(name+'-385.csv')
 if build:
  with p.open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rr)
 assert list(csv.reader(p.open(encoding='utf-8-sig')))==[list(map(str,r))for r in rr]
emit('bookmarks',rows)
base=d/'raw'if build else v/'cloud/385'
rr=[['编号','回执号','查档地址','目标日期','结果','回执SHA256']]
for i,(k,u,ts) in enumerate(json.loads((base/'entries.json').read_text())):
 b=(base/'查档'/f'{i}.json').read_bytes();o=json.loads(b)
 assert o['timestamp']==ts and not o['archived_snapshots']
 url=('https://lgqm.gq/'if i in (3,4)else 'https://lgqmonline.top/')+u
 assert url==o['url']
 rr.append([k,i,url,ts,'未返回快照',hashlib.sha256(b).hexdigest()])
assert len(rr)==7
emit('receipts',rr)
print('385 四条线索，五个见证段，六份回执核合')
