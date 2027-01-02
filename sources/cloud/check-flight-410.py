"""参数为补遗根、存本根和原书库。仅重放已有的五次查档，无需联网。"""
import csv,re,sys,unicodedata,hashlib,json,subprocess
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
def sha(t):return hashlib.sha256(t if isinstance(t,bytes)else t.encode()).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def build(p,v,o,d=None):
 c=p/'sources/cloud';f=v/'cloud/022/2685'
 t=(c/'text/2685/manuscript.txt').read_text()
 assert sha(t)=='ad17efdb621837d2478644132a3e992cc1d1192f74b118110388e9d57ee7cd27'
 assert t==(c/'text/2685/chapters/001.txt').read_text()==(f/'02 整理正文.txt').read_text()
 s=t.splitlines(keepends=True)
 w=['']+subprocess.check_output(['git','-C',o,'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/空中浩劫第1期——折断的三叉戟.txt']).decode().splitlines()
 assert '马千瞩'in w[24] and 'tzx666'in w[15] and 'thread-2982-'in w[16] and '完结情况 = 完结'in w[27]
 assert [i for i,l in enumerate(s,1)if '256号'in l]==[13,65]and '三叉戟256号航班'in s[12]and '无人生还'in s[34]
 assert [i for i,l in enumerate(s,1)if '气囊'in l]==[53,55,59,61] and '事故发生'in s[44]
 assert '1655年'in s[82] and '音波公司的707'in s[82]
 assert all(x in w[127]for x in ['下期预告','海南航空256号班机','音波707','广州白云机场'])and '下期预告'not in t
 for i,l in [(1,38),(2,127)]:
  b=(f/f'附录/{i:03}.txt').read_bytes()
  assert sha(b)==next(x['SHA256']for x in rows(c/'annex-022.csv')if x['编号']=='2685'and x['顺序']==str(i))
  assert norm(b.decode())==norm(w[l])
 table=[]
 for i,x,y,why in [(3,'马千属','马千瞩','旧24题注及85同一人'),(43,'气襄','气囊','53、55、59、61均为气囊'),(81,'事故发送','事故发生','45行同词及本段语义'),(85,'马千属','马千瞩','旧24题注及3同一人')]:
  l=s[i-1];j=l.index(x);assert x in w[i+40]and l.count(x)==1
  out=''.join(s[:i-1]+[l.replace(x,y)]+s[i:])
  pos=sum(map(len,s[:i-1]))+j
  assert out[:pos]+x+out[pos+len(y):]==t
  table.append(dict(编号='2685',旧页行=i+40,主稿行=i,起列=j+1,原字=x,备校=y,编辑判断=why,单处试校SHA256=sha(out)))
 a=norm(t);b=norm((c/'text/F05/manuscript.txt').read_text())
 m=SequenceMatcher(None,a,b,autojunk=False).find_longest_match()
 assert '三叉戟级飞艇'in b and '256号'not in b and '音波707'not in b
 print('F05',m,a[m.a:m.a+m.size])
 q=[]
 for i in range(5):
  blob=((d or v/'cloud/410/查档')/f'{i}.json').read_bytes();r=json.loads(blob)
  assert r['archived_snapshots']=={}
  q.append(dict(关联='2685、S0782',查档日='2027-01-02',入口=r['url'],依据=['旧16原帖','同号现域','第一期题名','预告题名推查','第二期仿题推查'][i],结果='未返回快照',记录SHA256=sha(blob)))
 return table,q
if __name__=='__main__':
 for name,rs in zip(('flight','flight-archives'),build(*map(Path,sys.argv[1:]))):
  assert rows(Path(__file__).with_name(name+'-410.csv'))==[dict(zip(r,map(str,r.values())))for r in rs]
 print('2685 主稿及两件原附录，4处试校、5次查档核合')
