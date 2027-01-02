"""参数为补遗仓库、私存库、原书库。仅内存试校，不改原页。"""
from pathlib import Path
import csv,hashlib,sys,subprocess
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def verify(p,v,o):
 d=v/'cloud/053/2077'
 s=(d/'02 整理正文.txt').read_bytes()
 assert sha(s)=='a5e434b24943420a8c2ea72bf64a129dab3d9daa7994a36382db85e84b36fd17'
 assert sha(s)==next(r['存本SHA256'] for r in read(p/'sources/cloud/catalog.csv')if r['编号']=='2077')
 q=read(d/'目录.csv')
 a=[(d/f'分章/{i:03}.txt').read_bytes()for i in range(1,13)]
 assert b''.join(a)==s and [sha(b)for b in a]==[r['SHA256']for r in q]
 t=s.decode();lines=t.splitlines(keepends=True)
 assert len(''.join(t.split()))==19702 and t.count('杨湖言')==80 and t.count('杨湖青')==1
 assert '杨湖言' in lines[30] and '杨湖青' in lines[26]
 w=subprocess.check_output(['git','-C',o,'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/东亚大贸易圈的诞生.txt']).decode().splitlines()
 assert '太湖仓管小杨' in w[13] and '4802-' in w[14] and '未完结' in w[25]
 assert '高雄万象' in w[362] and w[364].strip()=='23333333' and '高雄万象' not in t
 assert (d/'附录/001.txt').read_text().splitlines()==['第三节 高雄万象','','23333333']
 rules=[
 (5,40,'自洽的的','自洽的','重字，概要35同误'),
 (27,61,'杨湖青','杨湖言','于鄂水同场招呼，见合稿31'),
 (139,169,'没有有过','没有过','否定句末重字'),
 (275,303,'洒出的的','洒出的','修饰光辉，重字'),
 (299,327,'杂乱的的','杂乱的','修饰脚步声，重字'),
 (319,347,'走进徐陆','走近徐陆','下接小声汇报，所近为人'),
 (323,351,'忙不达','忙不迭','应下后急去监督，按惯用语'),
 (331,359,'有个了解','有个了结','徐陆报复意向，见323至329。255了解贸易状况保留')]
 out=[]
 for i,j,x,y,why in rules:
  l=lines[i-1];assert l.count(x)==1 and w[j-1].count(x)==1
  col=l.index(x);start=sum(map(len,lines[:i-1]))+col
  tmp=t[:start]+y+t[start+len(x):]
  assert sha(tmp[:start]+x+tmp[start+len(y):])==sha(s)
  k,=[r['顺序']for r in q if int(r['起行'])<=i<=int(r['止行'])]
  out.append(dict(编号='2077',分件=k,底稿行=str(i),底稿列=str(col+1),旧页行=str(j),旧页列=str(w[j-1].index(x)+1),原字=x,试校=y,编辑判断=why,单处试校SHA256=sha(tmp)))
 return out
if __name__=='__main__':
 assert __debug__ and verify(*map(Path,sys.argv[1:]))==read(Path(__file__).with_name('trade-406.csv'))
 print('2077 十二节回拼、原书库八处、单项试校与回退核合')
