"""核三卷存档、已制分集和同题位置。参数为补遗根、原档根。"""
import csv,io,hashlib,subprocess,sys
from pathlib import Path
if not __debug__:raise SystemExit('需启用断言')
p,v=map(Path,sys.argv[1:3])
def sha(b):return hashlib.sha256(b).hexdigest()
def read(fn):return list(csv.DictReader(fn.open(encoding='utf-8-sig')))
def chosen(fn):return [r for r in read(fn)if r['卷号']in ('2013','2021','2023')]
def git(rev,path):return subprocess.check_output(['git','-C',p,'show',rev+':'+path])
lib=v/'library/临高启明同人底稿总集';audio=v/'records/audio'
idx=chosen(lib/'底稿索引.csv');src=chosen(audio/'底稿对照.csv');ep=chosen(audio/'逐集视频.csv')
label='扫灯塔的女仆';entries=[]
for vol,n,m,l in [('2013',114,104,91),('2021',38,30,29),('2023',10,10,10)]:
 sub=[[r for r in rr if r['卷号']==vol] for rr in [idx,src,ep]]
 assert list(map(len,sub))==[n,m,l]
 assert sorted(int(x['分P'])for x in sub[2])==list(range(1,l+1))
 assert not any(label in r['标题']for r in sub[1]+sub[2])
 for r in sub[0]:
  b=(lib/r['文件']).read_bytes();assert sha(b)==r['SHA256']
  for i,t in enumerate(b.decode().splitlines(),1):
   if label not in t:continue
   rev,name=r['来源'].split('/blob/')[1].split('/',1)
   body=git(rev,name).decode().splitlines()
   j,=[j for j,z in enumerate(body,1)if label in z]
   islist=t=='第三篇：'+label
   if islist:
    assert '蓬莱公司相关同人' in body[j-7] and '布是故乡柔' in body[j-3] and '大丽花开'in body[j+1]
   else:
    assert '可能会挖的坑' in body[j-13] and '安心元老女仆'in t
   entries.append(['S0299',vol,r['篇名'],i,j,'系列第三篇题录'if islist else'作者设想，女仆视角',r['SHA256'],r['来源']+'#L'+str(j)])
assert [e[4]for e in entries]==[48,151,57,138]
for k,path in [('S0655',p/'sources/cloud/text/S0655/manuscript.txt'),('2722',v/'cloud/095/2722/02 整理正文.txt'),('S0253',p/'sources/cloud/text/S0253/manuscript.txt')]:
 b=path.read_bytes();r,=[r for r in read(p/'sources/cloud/catalog.csv')if r['编号']==k]
 assert r['存本SHA256']==sha(b)
 if k=='S0253':assert '萱春'in b.decode().splitlines()[26] and '萱春之死'not in b.decode() and r['署名']=='明月昭昭'
 else:assert label not in b.decode()
f=Path(__file__).with_name('penglai-227.csv')
if '--write' in sys.argv:
 with f.open('w',encoding='utf-8-sig',newline='')as stream:
  w=csv.writer(stream,lineterminator='\n');w.writerow('编号 卷号 存本分件 存本行 来源行 结论 分件SHA256 来源'.split());w.writerows(entries)
assert [list(x.values())for x in read(f)]==[[str(y)for y in x]for x in entries]
print('已核三卷162件、144条对照、130集和四处同题文字')
