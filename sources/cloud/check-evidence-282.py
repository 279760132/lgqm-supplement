"""python3 -B check-evidence-282.py 私库根目录 [第200批原网页]，核对图位及两稿关联，不输出正文。"""
import sys,csv,hashlib,json,re,difflib
from pathlib import Path
if not __debug__:raise SystemExit('请打开断言')
v=Path(sys.argv[1])/'cloud'
p=Path(__file__).resolve().parent
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
d=v/'282'
for r in rows(p/'access-282.csv'):
 f=d/'回执'/r['文件']
 assert sha(f)==r['回执SHA256']
 data=json.loads(f.read_text())
 assert data['url']==r['查档地址'] and not data['archived_snapshots']
 assert ('超时' in r['结果'])==(data.get('error',{}).get('code')=='timeout')
a,b=[json.loads((d/'回执'/('img%d.json'%i)).read_text())for i in range(2)]
im,=rows(v/'265/S0005/图位.csv')
assert a['url']=='https://web.archive.org/web/20260519043539im_/'+b['url']
assert b['url']=='https://'+im['原图床']+'/'+im['原文件名']
assert a['status']==404 and b['status']==200 and b['mime']=='image/jpeg'
img=d/'S0005/532625399.jpg'
assert sha(img)==b['sha']==rows(p/'illustration-282.csv')[0]['图像SHA256']
assert img.stat().st_size==b['size']==22406
raw=img.read_bytes()
assert raw.startswith(b'\xff\xd8') and raw.endswith(b'\xff\xd9')
at=raw.index(b'\xff\xc0')
assert int.from_bytes(raw[at+5:at+7],'big')==404 and int.from_bytes(raw[at+7:at+9],'big')==370
base=v/'200/S0005'
src=(base/'原帖/532625399.txt').read_text().splitlines()
assert '插图位置'in src[117] and src[120]=='（陈宛娘两寸照片）'
assert [src[114],src[120]]==(base/'分章/002.txt').read_text().splitlines()[55:57]==(base/'02 整理正文.txt').read_text().splitlines()[69:71]
if len(sys.argv)>2:
 from lxml import html
 page=Path(sys.argv[2]);assert sha(page)==im['存页SHA256']
 node,=html.fromstring(page.read_text()).xpath('//td[@id="postmessage_532625399"]//img')
 assert node.get('src')==a['url'] and not node.get('alt') and not node.get('title')
 assert node.getnext().tag=='br' and node.getnext().tail.strip()==src[120]
def norm(s):return re.sub(r'[\W_]+','',s)
h=v/'093/2282/附录/001.txt'
z=norm(h.read_text().split('\n',1)[1])
for i,r in enumerate(rows(p/'kinship-282.csv'),1):
 g=v/f'213/2909/分章/{i:03}.txt'
 assert sha(g)==r['分章SHA256'] and sha(h)==r['构思SHA256']
 m=difflib.SequenceMatcher(None,z,norm(g.read_text()),autojunk=False).find_longest_match()
 assert m.size==int(r['最长归一同文'])==[3,3,5,4][i-1]
 for field,f in [('构思行',h),('分章行',g)]:
  for loc in r[field].split('、'):
   token,j=loc.split('@')
   assert token in f.read_text().splitlines()[int(j)-1]
print('面首原图及题注、黎区构思与黎人歌四件、八份查档回执通过')
