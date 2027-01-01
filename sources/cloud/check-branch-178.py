"""参数为公库、私库、本次官坛存页目录、灰机存页目录及北朝镜像。"""
from pathlib import Path
import hashlib,sys,re,csv,json,subprocess
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def build(P,V,src,wiki,north,write=False):
 from lxml import html
 C=P/'sources/cloud'
 D=V/'cloud/178'
 page=(src/'S0063-3.tmp').read_bytes()
 doc=html.fromstring(page.decode())
 rows=[]
 for j,pid in enumerate(['532651302','532651869','532652486'],1):
  x=doc.get_element_by_id('postmessage_'+pid)
  assert doc.get_element_by_id('post_'+pid).xpath('.//div[@class="authi"]/a/text()')[0]=='波尔布特'
  txt=x.text_content().strip()
  if j==1:assert all(w in txt for w in ('淞沪启明','明末穿越糗事录','五年平辽','星星之火','将《东江镇攻略》恢复更新','有一定的出入'))
  url,=re.findall('https://mp[.]weixin[.]qq[.]com/s/[a-zA-Z0-9_-]+',txt)
  name=['第一节，首楼未题','第二节 血腥的开局','第三节 穿越是灾难，也是机遇'][j-1]
  if j!=1:assert ''.join(name.split()) in ''.join(txt.split())
  f=D/'原发'/(pid+'.txt')
  data=(txt+'\n').encode()
  if write:f.parent.mkdir(exist_ok=True);f.write_bytes(data)
  assert f.read_bytes()==data
  rows.append([pid,name,x.sourceline,sha(data),url,'https://lgqmonline.top/thread-22055-1-1.html#pid'+pid,'https://web.archive.org/web/20260519042928/https://lgqmonline.top/thread-22055-1-1.html',sha(page)])
 a=[x for x in load(C/'gaps-004.csv')if x['编号']=='S0063']
 b=load(P/'sources/parts.csv')
 shared=[x for x in b if x['编号']=='S0680'and '532491874' in x['定位']]
 assert len(shared)==3 and len(a)==76
 r=next(x for x in a if x['发文号']=='532491874')
 assert r['序号']=='5'and r['证据']==shared[-1]['定位']
 assert {x['发文号']for x in a if x['序号']=='72'}=={'532649864','532649911'}
 u={x['证据'].split('#')[0]for x in a};assert len(u)==6
 rec=load(C/'receipts-178.csv')
 assert len(rec)==17 and u<={x['入口']for x in rec}
 for r in rec:
  raw=(D/'回执'/r['文件']).read_bytes()
  val=json.loads(raw)
  assert sha(raw)==r['回执SHA256']and val['url']==r['入口']
  if r['快照时间']:
   assert val['archived_snapshots']['closest']['timestamp']==r['快照时间']=='20260519042928'
  else:assert val['archived_snapshots']=={}
 raw=(wiki/'idx1107.tmp').read_bytes()
 main=html.fromstring(raw.decode()).get_element_by_id('mw-content-text')
 assert 'wgRevisionId":20799' in raw.decode()and 'ぱるる大好き！'in main.text_content()
 assert any(x.sourceline==448 and 'thread-760983-1-1.html' in x.get('href','')for x in main.xpath('.//a'))
 ref='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
 bk=subprocess.check_output(['git','-C',north,'show',ref+':content/beichao/760983.md'])
 assert 'author: ぱるる大好き！' in bk.decode().splitlines()[:8]
 assert any(x['题录号']=='S0396'and x['署名或账号']=='政委1917' for x in load(P/'sources/works.csv'))
 hist=V/'library/临高启明同人底稿总集'
 old=next(x for x in load(hist/'底稿索引.csv')if x['卷号']=='2523')
 assert sha((hist/old['文件']).read_bytes())==old['SHA256'] and old['作者']=='ぱるる大好き！'
 z=[['2523','原卷',old['作者'],old['SHA256'],'底稿索引2523'],['2523','灰机20799',old['作者'],sha(raw),'https://web.archive.org/web/20190814002538/https://lgqm.huijiwiki.com/wiki/枪杆子里面出政权'],['2523','北朝760983',old['作者'],sha(bk),'https://github.com/lzjluzijie/beichao/blob/'+ref+'/content/beichao/760983.md#L4-L7']]
 for name,cols,table in [('branch','发文号 关联题名 存页行 发文SHA256 公众号入口 原发位置 官坛存页 响应SHA256',rows),('byline','编号 版本 标署 SHA256 位置',z)]:
  f=C/(name+'-178.csv')
  if write:
   with f.open('w',encoding='utf-8-sig',newline='')as fp:
    w=csv.writer(fp,lineterminator='\n');w.writerow(cols.split());w.writerows(table)
   (D/f.name).write_bytes(f.read_bytes())
  assert [list(r.values())for r in load(f)]==[list(map(str,r))for r in table]
 print('核合17份查档、三处原发、目录76行与三处同署')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
