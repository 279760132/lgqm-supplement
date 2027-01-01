"""复验梧州大战。私存根目录、补遗根目录、原书库根目录。"""
import csv,re,json,hashlib,sys,html,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
V,P,O=map(Path,sys.argv[1:4]);root=Path(__file__).resolve().parent;build='--build'in sys.argv
def h(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def file(f,b):
 if build:f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 else:assert f.read_bytes()==b
def table(f,rs):
 if build:
  with f.open('w',encoding='utf-8-sig',newline='')as g:csv.writer(g,lineterminator='\n').writerows(rs)
 else:assert list(csv.reader(f.open(encoding='utf-8-sig')))==[list(map(str,r))for r in rs]
k='2527';d=root/k if build else V/'cloud/270/2527'
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
north='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
path='data/wikitext/梧州大战.txt'
wiki='https://github.com/lzjluzijie/lgqm/blob/'+rev+'/'+path
wraw=subprocess.check_output(['git','-C',O,'show',rev+':'+path])
file(d/'原档/梧州大战.txt',wraw)
w=wraw.decode().splitlines()
b=next((V/'library').glob('*续校/*/2527 */02 正文.txt')).read_bytes()
file(d/'00 存本.txt',b);file(d/'02 整理正文.txt',b)
ls=b.decode().splitlines(True)
assert len(ls)==1543 and size(b)==72633 and '未完结'in w[25]
dups=[['编号','旧页起','旧页止','续校起','续校止','段数','字符','按段换行SHA256','来源']]
def part(a,z):return [x.lstrip('|')for x in w[a-1:z] if x.strip()and x not in ('{{Quote','}}')]
for a,z,i,j in [(1292,1368,1117,1189),(1692,1730,1453,1491)]:
 t=part(a,z);assert t==[x.strip()for x in ls[i-1:j:2]]
 data='\n'.join(t).encode()
 dups.append([k,a,z,i,j,len(t),size(data),h(data),wiki+f'#L{a}-L{z}'])
assert part(37,1288)+part(1372,1688)+part(1734,1784)==[x.strip()for x in ls[::2]]
table(root/'wuzhou-repeats-270.csv',dups)
ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
ann=[['编号','顺序','分件名','非空白字符','SHA256','来源']]
head=[1,23,45,67,99,253,493,675,841,973,1159,1191,1313,1493,1544]
titles=['封川','梧州州衙','城中消息','南薰门','四月十二日凌晨起','四月十三日拂晓前起','十一时出发','榜山','战壕与攻防','入夜与熊文灿上书','次日天明','城北阵地与城内接应','孤狼的信与夜袭','陈邦传与手令']
for j,(a,e)in enumerate(zip(head,head[1:]),1):
 x=''.join(ls[a-1:e-1]).encode();i=w.index(ls[a-1].strip())+1;z=w.index(ls[e-3 if e<1544 else e-2].strip())+1
 assert part(i,z)==[x.strip()for x in ls[a-1:e-1:2]]
 file(d/f'分章/{j:03}.txt',x)
 ch.append([k,j,titles[j-1],a,e-1,size(x),h(x),wiki+f'#L{i}-L{z}'])
table(d/'目录.csv',ch)
archive='https://web.archive.org/web/20171013231334/http://bbs.northdy.com:80/thread-704846-1-1.html'
rec=[['编号','原页楼层','发文号','对应分件','段数','存档原块SHA256','原页SHA256','来源']]
pg=Path('leads267/2527-1.tmp') if build else Path(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4]!='-' else None
full=pg.read_bytes()if pg else None
for j,(floor,pid)in enumerate([(3,'10131776'),(7,'10131874'),(18,'10141528'),(25,'10153875')],1):
 f=d/f'原档/北朝-{pid}.html'
 if full:
  frag=re.search(rb'<td class="t_f" id="postmessage_'+pid.encode()+rb'">.*?</td>',full,re.S)[0]
  file(f,frag)
 frag=f.read_bytes()
 assert set(re.findall(rb'<[^>]+>',frag))=={b'<td class="t_f" id="postmessage_'+pid.encode()+b'">',b'<br/>',b'</td>'}
 lines=[s.strip()for s in html.unescape(re.sub('<[^>]+>','',frag.decode())).splitlines()if s.strip()]
 assert lines==[s.strip()for s in ls[head[j-1]-1:head[j]-1:2]]
 digest=h(full)if full else '95a46d430a9e8e9716f67cbcd39f09821677c83b317642592075d48ad6273340'
 rec.append([k,floor,pid,j,len(lines),h(frag),digest,archive+'#pid'+pid])
table(root/'wuzhou-pids-270.csv',rec)
ids=[['编号','主题','作者号','发文号','发文时间','主题原档SHA256','来源']]
for j,(tid,pid,i,z,name,sign)in enumerate([(716502,10499642,162,170,'蒋锁与人物对应','袁崇德'),(787250,12736678,160,168,'后续计划','填坑'),(792563,12893426,98,100,'作者自认与创作缘起','粤北平瑶记')],1):
 f=d/f'原档/发文-{pid}.json'
 u='https://github.com/lzjluzijie/beichao/blob/'+north+'/content/beichao/'+str(tid)+'.md'
 if build:
  raw=Path(f'raw{tid}.tmp').read_bytes()
  q=next(p for p in json.loads(raw)['posts']if p['pid']==pid)
  q['content']=q['content'].split('</blockquote></div>')[-1]
  assert set(re.findall('<[^>]+>',q['content']))<={'<br>','<br/>'}
  q['source_sha256']=h(raw)
  file(f,json.dumps(q,ensure_ascii=False,sort_keys=True).encode())
 q=json.loads(f.read_bytes());assert q['uid']==104266 and q['pid']==pid
 text=html.unescape(re.sub('<br/?>','',q['content'])).strip()
 md=subprocess.check_output(['git','-C',sys.argv[5]if len(sys.argv)>5 else 'beichao','show',north+f':content/beichao/{tid}.md']).decode().splitlines()
 assert '左小乙'in md[i-1] and sign in text and norm(text)in norm(''.join(md[i-1:z]))
 x=(text+'\n').encode();file(d/f'附录/{j:03}.txt',x)
 ann.append([k,j,name,size(x),h(x),u+f'#L{i}-L{z}'])
 ids.append([k,tid,q['uid'],pid,q['post_time'],q['source_sha256'],ann[-1][-1]])
table(root/'wuzhou-witnesses-270.csv',ids)
table(d/'附录目录.csv',ann)
if not build:
 for f,g in [('目录','chapters'),('附录目录','annex')]:assert (d/(f+'.csv')).read_bytes()==(root/f'{g}-270.csv').read_bytes()
print(h(b),len(ch)-1,len(ann)-1)
