"""复核项目历史文本、续校本、分件和移出的说明。参数为授权存档、旧书库，可加本批分件根目录。"""
import csv,sys,hashlib,subprocess,unicodedata,re
from pathlib import Path
from collections import Counter
if not __debug__:raise SystemExit('请启用断言')
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def pack(s):return ('\n\n'.join(s)+'\n').encode()
starts={'2190':[3,71,163,219,265,321,351,401,451,531],'2214':[1,201,277,423,515,587,653,791]}
titles=['肇庆议事','何鸣与军校筹划','诸葛公略接到通知','转调与报告','雨中的海南岛','席亚洲夜访','芳草地招人','学员动员','南海咖啡厅','博铺港与军马']
addons={'2190':{1:'发帖说明',7:'灵感来源图注',239:'次段完整重现的短段',355:'军校校歌改编说明'},'2214':{547:'教育制度规划图说明'}}
ids={'2190':'b0faed0e2b30359302e47fcc435b7dfedc9a8055786d86c9247ec0d8599fd273','2214':'cf5b3e1e958ba0635d7dae6bea736a49536e74ede990f0bed04ced372a103329'}
def edit(k,i,x):
 if k=='2214':return x
 if i==139:return x.replace('泡杯茶。“','泡杯茶。”“')
 if i==261:return x.replace('广州."','广州.')
 if i in [269,271,353,379,431,517]:return x.replace('"','”')
 if i==491:return x.replace('疑惑道。杨晓东','疑惑道。“杨晓东')
 if i==499:return '“'+x
 if i==529:return x.replace('那里啊！','那里啊！”')
 if i==533:return x+'”'
 if i==535:return x[1:]
 if i==545:return x+'”'
 return x
def build(pri,book,k):
 lib=Path(pri)/'library'
 f,=lib.glob('*/历史底稿/2*/*'+k+' *.txt')
 g,=lib.glob('*续校/未完或缺文/'+k+' */02 正文.txt')
 src=f.read_bytes();alt=g.read_bytes()
 assert sha(src)==ids[k] and norm(src.decode())==norm(alt.decode())
 assert sha(alt)==(ids[k] if k=='2190' else '3969f0c52112a7cd9b6d6545ca1a868d53904a29f901fab232e635b32fb96abc')
 t=['']+src.decode().splitlines()
 assert len(t)==(548 if k=='2190'else 864) and all(bool(i%2)==bool(x)for i,x in enumerate(t))
 title=f.stem.split(' ',1)[1]
 w=['']+subprocess.check_output(['git','-C',str(book),'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/'+title+'.txt']).decode().splitlines()
 assert '未完结'in w[26 if k=='2190' else 19]
 if k=='2190':
  assert t[241].startswith(t[239]) and len(t[239])==144 and w[295]==t[239] and w[297]==t[241]
  assert '校歌'in t[355] and w[524].startswith('{{Quote') and '}}'in w[556]
 else:assert '**'in t[491] and '图注'in t[547] and '歌'in w[761]
 locate={};cursor=0
 for i,s in enumerate(t):
  if not s:continue
  if (k,i) in [('2190',7),('2214',547)]:
   cursor=45 if k=='2190' else 574
   assert w[cursor].startswith('[[Image')
  else:
   cursor=next(j for j in range(cursor+1,len(w)) if norm(w[j])==norm(s))
  locate[i]=cursor
 assert cursor==(668 if k=='2190' else 908)
 parts=[];ann=[];changes=[];line=1
 for i,name in addons[k].items():ann.append((name,i,locate[i],pack([t[i]])))
 for seq,l in enumerate(starts[k]):
  r=(starts[k]+[len(t)+1])[seq+1]-2
  first=locate[l];name=t[l] if k=='2214' else titles[seq]
  if k=='2214':assert first==[28,228,304,450,542,619,685,833][seq]
  piece=[]
  for i in range(l,r+1,2):
   if i in addons[k]:continue
   x=t[i];y=edit(k,i,x)
   if x!=y:changes.append([k,i,locate[i],line,sha(x.encode()),sha(y.encode())])
   assert norm(x)==norm(y)
   piece.append(y);line+=2
  parts.append((name,l,r,first,locate[r],pack(piece)+(b'\n' if seq+1<len(starts[k]) else b'')))
 text=b''.join(x[-1]for x in parts)
 assert len(set(i[1]for i in changes))==(14 if k=='2190'else 0),changes
 assert not any(v>1 for v in Counter(norm(x)for x in text.decode().splitlines()if len(norm(x))>=25).values())
 return src,alt,text,parts,ann,changes,locate
if __name__=='__main__':
 for k in starts:
  src,alt,text,parts,ann,edits,where=build(*sys.argv[1:3],k)
  if len(sys.argv)>3:
   d=Path(sys.argv[3])/k
   assert (d/'02 整理正文.txt').read_bytes()==text and (d/'00 存本.txt').read_bytes()==src
   for name,seq in [('分章',parts),('附录',ann)]:
    assert [p.read_bytes() for p in sorted((d/name).glob('*.txt'))]==[x[-1] for x in seq]
  print(k,len(parts),len(ann),size(src),size(text),sha(text),len(edits),len(where))
