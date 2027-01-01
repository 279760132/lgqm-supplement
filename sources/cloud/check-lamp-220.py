"""复核北朝发文次序、七章和同署回帖。传入公库、私库、北朝、资料库路径。"""
from pathlib import Path
import hashlib,csv,io,subprocess,re,sys
if not __debug__:raise SystemExit('请启用断言')
P,V,N,M=map(Path,sys.argv[1:5])
C=P/'sources/cloud';D=V/'cloud/079/S0738'
def sha(b):return hashlib.sha256(b).hexdigest()
def get(repo,rev,p):return ['']+subprocess.check_output(['git','-C',repo,'show',rev+':'+p]).decode().splitlines()
def records(n):return [r for r in csv.DictReader((C/n).open(encoding='utf-8-sig'))if r['编号']=='S0738']
rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def lines(t):return get(N,rev,'content/beichao/'+str(t)+'.md')
t=lines(733303);ref=lines(746677);u=lines(775771)
sec=get(M,'d739be8b7104ac65f39880cc9f0e01a2737dcb7a','content/9025/733303.md')
raw=(D/'02 整理正文.txt').read_bytes()
assert sha(raw)==records('editions-079.csv')[0]['整理SHA256']
s=raw.decode().splitlines();assert s[368][79:81]=='**'
for x in [t,sec]:assert x[410].strip().replace('\\*','*')==s[368]
assert '石出由' in t[186] and '技术预演' in t[186] and '刚才' in t[96]
assert ref[430].startswith('晚到的约瑟 于 2018-4-8') and all(x in ref[444]for x in ('石出由','长坡','石碌'))
assert '神灯计划' in u[2328] and not any('台风绕道'in x for x in ref+u)
w=['编号 序号 章题 原发时刻 署名行 题头行 末行 原发署名行SHA256 选本起行 选本止行 选本分章SHA256 原发'.split()]
parts=[]
for r in records('chapters-079.csv'):
 i=int(r['顺序']);b,e=map(int,re.search(r'#L(\d+)-L(\d+)',r['来源']).groups())
 a=b-2;dt=re.fullmatch('晚到的约瑟 于 2018-1-4 (00:\\d+:\\d+) 发表了：',t[a]).group(1)
 assert r['分件名'] in t[b]
 chunk=(D/'分章'/f'{i:03}.txt').read_bytes()
 assert sha(chunk)==r['SHA256']
 parts.append(chunk)
 w.append(['S0738',i,r['分件名'],dt,a,b,e,sha(t[a].encode()),r['起行'],r['止行'],r['SHA256'],r['来源'].split('#')[0]+f'#L{a}-L{e}'])
assert len(parts)==7 and b''.join(parts)==raw and [v[3] for v in w[1:]]==sorted({v[3] for v in w[1:]})
f=io.StringIO();csv.writer(f,lineterminator='\n').writerows(w)
target=Path(__file__).with_name('lamp-220.csv')
if '--build'in sys.argv:target.write_bytes(f.getvalue().encode('utf-8-sig'))
assert target.read_bytes()==f.getvalue().encode('utf-8-sig')
print('S0738七件、同署回帖和两镜像双星均核合')
