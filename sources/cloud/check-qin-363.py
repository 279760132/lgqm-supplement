"""依次传入私存根、北朝库、北朝发文压缩档、资料库镜像。只读。"""
import csv,sys,subprocess,json,html,gzip,hashlib,re
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
D=Path(__file__).resolve().parent
def read(x):return list(csv.DictReader((D/('qin-'+x+'-363.csv')).open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def flat(s):return ''.join(s.split())
def get(p,ref):return [b'']+subprocess.check_output(['git','-C',p,'show',ref]).splitlines(keepends=True)
v,b,t,m=map(Path,sys.argv[1:])
orig=(v/'library/临高启明同人底稿续校/续补/N0004 写一个同人 宣传向 平民元老向/04 主线待补.txt').read_bytes()
assert sha(orig)=='b5840da6153cf1a578a5b01bf31b47d45fe19e95a69d0f51787d0118f84d117a'
old=[b'']+orig.splitlines(keepends=True)
n=get(b,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa:content/beichao/724328.md')
mir=get(m,'d739be8b7104ac65f39880cc9f0e01a2737dcb7a:content/9025/724328.md')
with gzip.open(t,'rb') as archive:
 doc=next(z for l in archive if b'724328'in l and str((z:=json.loads(l))['tid'])=='724328')
def piece(s,a,b):return b''.join(s[a:b+1])
assert sha(piece(old,1263,1641))=='5105cecadf8233484b6a117c624ae778e009a3ea94ed16ef221d6e3b6ef8596b'
for i,(r,ab)in enumerate(zip(read('sources'),[(1170,1308),(1316,1396),(1404,1426),(1434,1502)],strict=True)):
 post=doc['posts'][51+i];raw=post['content']
 assert str(post['pid'])==r['发文号'] and post['post_time']==r['发文时间']
 assert int(r['章'])==20+i and '表情生动泰瑞尔 于 '+post['post_time'] in n[int(r['署名行'])].decode()
 x=piece(old,int(r['旧稿起']),int(r['旧稿止']));y=piece(n,int(r['正文起']),int(r['正文止']))
 assert sha(raw.encode())==r['HTML字段SHA256'] and sha(x)==r['旧档范围SHA256'] and sha(y)==r['北朝正文行SHA256']
 txt=flat(html.unescape(re.sub('<[^>]+>','',re.sub(r'<i class="pstatus">.*?</i>','',raw))))
 assert txt==flat(x.decode())==flat(y.decode())==flat(piece(mir,*ab).decode())
 assert len(txt)==int(r['非空白数']) and sha(txt.encode())==r['旧档去空白SHA256']
for r in read('markers'):
 x=flat(old[int(r['旧行'])].decode());assert x in flat(piece(n,int(r['北朝起']),int(r['北朝止'])).decode())
 assert sha(x.encode())==r['行去空白SHA256']
assert max(int(z['最长连续相同归一字']) for z in read('duplicates'))==11
print('N0004原20至23章，四处来源逐章核合，26处定位核合')
