"""离线复核灰机旧页、北朝十一帖与2680选本，分开统计连载与已选范围。"""
import csv,hashlib,html,json,re,subprocess,sys
from pathlib import Path
if not __debug__:raise SystemExit('请开启断言')
wref='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nref='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
wurl="https://github.com/lzjluzijie/lgqm/blob/"+wref+"/data/wikitext/"
from urllib.parse import quote
wurl=wurl+quote('秘密档案')+'.txt#L'
nurl='https://github.com/lzjluzijie/beichao/blob/'+nref+'/content/beichao/75066.md#L'
def sha(x):return hashlib.sha256(x.encode()if isinstance(x,str)else x).hexdigest()
def size(x):return len(''.join(x.split()))
def get(d,x):return subprocess.check_output(['git','-C',d,'show',x])
def clean(x):return html.unescape(re.sub('(?s)<[^>]*>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',x))).strip()
def rows(x):
 with x.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def collect(c,v,w,n,t):
 wikitext=get(w,wref+':data/wikitext/秘密档案.txt');wiki=wikitext.decode().splitlines()
 north=get(n,nref+':content/beichao/75066.md').decode().splitlines()
 assert '未完结'in wiki[25] and t['tid']==75066 and t['author']==10388 and len(t['posts'])==272
 old=(v/'library/临高启明同人底稿编校/未完或缺文/2680 秘密档案/02 正文.txt').read_bytes()
 assert [x.strip("='").rstrip()for x in wiki[35:952]]==old.decode().splitlines()
 raw={};pp=[];src={};extra={};label={}
 for ord,pid,num in zip([1,18,35,53,82,93,121,142,156,158,167],[1653870,1656529,1659522,1664434,1669858,1676441,1683590,1692794,1705659,1720163,1759060],range(1,12),strict=True):
  r=t['posts'][ord-1];assert r['uid']==10388 and r['pid']==pid
  x=clean(r['content']);raw[num]=x
  line,=[i for i,z in enumerate(north,1) if 'ss5 于 '+r['post_time'] in z]
  body,=[i for i in range(line+1,line+6) if len(north[i-1])>2000]
  src[num]=(pid,nurl+str(body));pp.append([num,ord,pid,r['post_time'],sha(r['content']),sha(north[body-1]),src[num][1]])
  extra[f'原发/{pid}.html.txt']=r['content']
  extra[f'原发/{pid}.txt']=x+'\n'
 post=[r for r in t['posts'][167:] if r['uid']==10388]
 assert [r['pid']for r in post]==[1764467,1765607,1766106,1766265,1767927,11064928]
 assert raw[11].endswith('第十一章完') and '不保证能写完'in raw[1]
 for z in post:
  j,=[i for i,x in enumerate(north,1) if 'ss5 于 '+z['post_time'] in x]
  pp.append(['后续答复',t['posts'].index(z)+1,z['pid'],z['post_time'],sha(z['content']),sha(north[j-1]),nurl+str(j)])
 extra['原页.txt']=wikitext.decode();extra['00 存本.txt']=old.decode()
 starts=[36,56,142,212,302,380,464,540,608,686,786,876,954]
 foot={88,140,208,210,268,462,520,604,606,952}
 fixes={216:[('**','警察')],650:[('**','警察')],732:[('**局','警察局'),('***','派出所')],734:[('***','派出所')],160:[('历罥史','历史'),('敏罥感','敏感')]}
 punct={454:[('吗？？','吗？？”')],660:[('“火舞“','“火舞”')],742:[('说。”','说。')],758:[('。“老人','。”老人')],790:[('呢。“','呢。”')]}
 seq=[];ed=[];lines=[];ann=[];text='';orig=old.decode().splitlines()
 for no,(lo,stop)in enumerate(zip(starts,starts[1:])):
  num=max(no,1);pid,href=src[num];title=orig[lo-36]
  assert title.replace(' ','')in re.sub(r'\s+','',raw[num])
  vals=[]
  for i in range(lo,stop,2):
   x=orig[i-36];assert x
   if i in foot:
    extra[f'附录/{len(ann)+1:02}.txt']=x+'\n'
    ann.append([len(ann)+1,i,'致敬'if i==210 else '作者原注',size(x),sha(x+'\n'),wurl+str(i)])
    continue
   if i==946:continue
   y=x
   if i==944:
    y=x+orig[946-36];assert y in raw[num]
    ed.append([i,'跨行','944与946','同一发言','北朝连续原句',sha(x+'\n\n'+orig[946-36]),sha(y),pid,href])
   for a,b in fixes.get(i,[])+([('囯','国')]if '囯'in x else [])+punct.get(i,[]):
    assert a in y
    before=y;y=y.replace(a,b)
    if i not in punct:
     u=re.sub(r'\s+','',raw[num]);u=u.replace('‘','“').replace('’','”')
     for z in re.finditer(re.escape(a),before):
      j=z.start();seg=before[max(j-3,0):j]+b+before[z.end():z.end()+3]
      if a=='囯':seg=seg.replace(a,b)
      assert seg.replace("......","。。。").replace("..","。。") in u,(i,a,seg)
    ed.append([i,before.count(a),a,b,'编辑标点'if i in punct else '北朝同篇',sha(before),sha(y),pid,href])
   assert not re.search('[＊*□�囯罥]',y)and y.count('“')==y.count('”') and y.count('‘')==y.count('’'),i
   vals.append(y)
   lines.append([no,i,'944及946'if i==944 else str(i),len(lines)*2+1,sha(y),pid,wurl+str(i)])
  if no:assert [x for x in vals if x in ('第一节','第二节')]==['第一节','第二节']
  block='\n\n'.join(vals)+('\n\n' if no<11 else '\n')
  if 3<=no<=5:
   assert (c/f'text/2680/chapters/{no-2:03}.txt').read_text().rstrip()==block.rstrip(),no
  extra[f'分章/{no:02}.txt']=block
  seq.append([2680,no,title,lo,stop-2,len(text.splitlines())+1,len((text+block).splitlines()),size(block),sha(block),'原选本'if 3<=no<=5 else '连载存档',pid,wurl+f'{lo}-L{stop-2}',href])
  text+=block
 assert len(ann)==10 and sum(i[1]for i in ed if i[2]=='囯')==24
 assert len(set(z[8]for z in seq))==12
 assert all(text.splitlines()[a[3]-1] and sha(text.splitlines()[a[3]-1])==a[4]for a in lines)
 extra['02 整理正文.txt']=text
 return {'files-parts':seq,'files-lines':lines,'files-posts':pp,'files-edits':ed,'files-notes':ann},extra
def check(c,v,w,n):
 d=v/'cloud/326/2680';t=json.loads((d/'原帖.json').read_bytes());tabs,extra=collect(c,v,w,n,t)
 for name,x in extra.items():assert (d/name).read_bytes()==x.encode(),name
 for f,r in tabs.items():assert [list(map(str,z))for z in r]==[list(q.values())for q in rows(c/(f+'-326.csv'))],f
 print('2680序曲和十一章，22节，10项另存，原选三件同文，整稿',size(extra['02 整理正文.txt']))
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
