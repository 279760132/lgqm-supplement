"""项目公开库、私存根、北朝历史库、同源镜像库。可用 - 略过私存。"""
import sys,json,csv,re,html,hashlib,unicodedata,subprocess
from pathlib import Path
from difflib import SequenceMatcher
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
R='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def raw(p,r,z):return ['']+subprocess.check_output(['git','-C',p,'show',r+':'+z]).decode().splitlines()
def match(a,b):return SequenceMatcher(None,norm(a),norm(b),autojunk=False).find_longest_match().size
def get(p,v,n,m,gen=False):
 c=p/'sources/cloud';folder=Path('pick512') if gen else v/'cloud/512'
 result=[];lines=[];texts={}
 for k,t,posts in [('2014',522458,[(5092711,'mariner',2178,2180,2182,1944,1946)]),('S0977',522458,[(5104035,'东莞义士',2354,2356,2358,2102,2104),(5113480,'mariner',2416,2426,2444,2156,2164)]),('S0978',99774,[(2696464,'东莞义士',384,392,392,322,328)])]:
  a=raw(n,R,f'content/beichao/{t}.md');b=raw(m,M,f'content/9025/{t:06}.md')
  f=folder/('2014-36' if k=='2014' else k)
  archived=json.loads((f/'原帖与同署.json').read_text()) if str(v)!='-' else None
  whole=[]
  for i,(pid,author,head,lo,hi,mhead,mlo) in enumerate(posts):
   assert a[head].startswith(author+' 于 ') and a[head]==b[mhead]
   date=a[head].split(' 于 ')[1].split(' 发表')[0]
   ls=[x.strip()for x in a[lo:hi+1]if x.strip()]
   assert ls==[x.strip()for x in b[mlo:mlo+hi-lo+1]if x.strip()]
   if archived:
    item=archived[i];assert item['pid']==pid and item['post_time']==date
    z=re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',item['content'])
    assert [s.strip()for s in html.unescape(re.sub('(?s)<[^>]+>','',z)).splitlines()if s.strip()]==ls
    if pid==5113480:assert 'pid=5104035' in item['content']
   url=f'https://github.com/lzjluzijie/beichao/blob/{R}/content/beichao/{t}.md#L{head}-L{hi}'
   url2=f'https://github.com/lzjluzijie/lgqm-sjk/blob/{M}/content/9025/{t:06}.md#L{mhead}-L{mlo+hi-lo}'
   y='\n\n'.join(ls)
   result.append([k,author,pid,date,len(ls),len(''.join(y.split())),sha(y.encode()),url,url2])
   for j,s in enumerate(ls):
    assert a[lo+2*j].strip()==s==b[mlo+2*j].strip()
    lines.append([k,pid,lo+2*j,mlo+2*j,1+2*len(whole),len(''.join(s.split())),sha(s.encode())]);whole.append(s)
  text='\n\n'.join(whole)+'\n';texts[k]=text
  if archived:assert text.encode()==(f/'00 存本.txt').read_bytes()
  if k!='2014':
   d=f if gen else c/'text'/k
   assert text.encode()==(d/('02 整理正文.txt'if gen else 'manuscript.txt')).read_bytes()==(d/('分章/001.txt'if gen else 'chapters/001.txt')).read_bytes()
 if str(v)!='-':
  h=v/'library/临高启明同人底稿总集';r,=[x for x in read(h/'底稿索引.csv')if x['卷号']=='2014' and x['原序']=='36']
  hist=(h/r['文件']).read_bytes()
  assert sha(hist)==r['SHA256']=='46c2d877dcdb2f95fe040de01f74a29fd83e2e1d83e0710b56dc37343a599eee'
  assert norm(texts['2014'])[15:]==norm(hist.decode())[10:] and match(texts['2014'],hist.decode())==118
  rec,=[x for x in read(v/'records/audio/逐集视频.csv') if x['卷号']=='2014'and x['分P']=='36']
  assert rec['BV']=='BV1nz12zwEnt'and rec['CID']=='44046091174' and r['篇名'] in rec['标题']
 same=raw(n,R,'content/beichao/74770.md')[80]
 assert match(same,texts['S0978'])==15
 for k in ['S0783','S0961','S0785','2854','2233-10']:
  val=(c/'text'/k/'manuscript.txt').read_text()
  assert all(match(val,x)<15 for x in texts.values())
 out=folder if gen else c
 for name,rs in [('tax-posts',[['编号','署名','固定发文号','原页时间','段数','非空白字符','选段SHA256无尾换行','北朝','同源镜像']]+result),('tax-lines',[['编号','固定发文号','北朝行','镜像行','合读行','字数','行SHA256']]+lines)]:
  path=out/(name+'-512.csv')
  if gen:
   with path.open('w',encoding='utf-8-sig',newline='')as fp:csv.writer(fp,lineterminator='\n').writerows(rs)
  with path.open(encoding='utf-8-sig')as fp:assert list(csv.reader(fp))==[list(map(str,row))for row in rs]
 print('四帖十五段，收两则，排除2014原36。')
if __name__=='__main__':get(*map(Path,sys.argv[1:]))
