"""用北朝714962备份重建两件、三条附录与五处原发证据。复验参数为私库、北朝库，可追加原始逐帖包。"""
from pathlib import Path
import re,csv,json,hashlib,gzip,html,subprocess,sys
if not __debug__: raise SystemExit('请开启断言')
k='S0924';rev='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
u='https://github.com/lzjluzijie/beichao/blob/'+rev+'/content/beichao/714962.md'
ids=[10450912,10451208,10452376,10453727,10453746]
def sha(b):return hashlib.sha256(b).hexdigest()
def compact(t):return ''.join(t.split())
def extract(gz):
 for l in gzip.open(gz,'rt'):
  t=json.loads(l)
  if t['tid']==714962:
   return [r for r in t['posts'] if r['pid'] in ids]
 raise AssertionError('未见原帖')
def clean(s):
 s=re.sub(r'(?si)<blockquote\b.*?</blockquote>|<i class="pstatus".*?</i>','',s)
 return [l.strip()for x in html.unescape(re.sub('<[^>]+>','',s)).splitlines()if (l:=x.strip())]
def rebuild(n,rs):
 lines=subprocess.check_output(['git','-C',n,'show',rev+':content/beichao/714962.md']).decode().splitlines()
 assert [r['pid']for r in rs]==ids and all(r['uid']==108034 for r in rs)
 rows=[];texts=[]
 for r,(a,b),role in zip(rs,[(54,116),(134,146),(150,178),(196,206),(210,220)],['后记及附注','写作说明','前言','作者自认同人','后续写作答复'],strict=True):
  assert lines[a-1]=='btiger333 于 '+r['post_time']+' 发表了：'
  raw=r['content']
  text=clean(raw)
  if r['pid'] in [10450912,10452376]:
   assert compact(''.join(lines[a:b])).replace('**','').replace('\\','')==compact(html.unescape(re.sub('<[^>]+>','',raw)))
  else:assert compact(''.join(text)) in compact(''.join(lines[a:b]))
  texts.append(text)
  rows.append([k,r['pid'],r['uid'],r['post_time'],role,len(text),sha(raw.encode()),u+f'#L{a}-L{b}'])
 e,reply,p,aut,more=texts
 assert len(e)==32 and len(p)==16 and e[0]==p[0] and e[1]=='作者后记' and p[1]=='前言'
 assert all(s.startswith('P个S') for s in (e[-1],p[-1]))
 assert set(e[20])=={'-'} and e[21].startswith('附注')
 assert '91%' in reply[0] and '同人'in ''.join(aut) and '正文'in ''.join(more)
 def block(arr):return ('\n'.join(compact(x)for x in arr)+'\n').encode()
 chapters=[block(p[:15]),block(e[1:20])]
 appendix=[block(e[21:31]),block([p[-1]]),block([e[-1]])]
 assert set(re.findall('[①-⑫]',chapters[1].decode()))==set('①②③④⑤⑥⑦⑧⑨⑩⑪⑫')==set(re.findall('[①-⑫]',appendix[0].decode()))
 return rows,chapters,appendix,('\n'.join(lines[53:116]+lines[149:178])+'\n').encode()
def test(v,n,gz=None):
 d=Path(v)/'cloud/288'/k
 rs=json.loads((d/'原帖.json').read_text())
 if gz:assert rs==extract(gz)
 rows,chapters,appendix,raw=rebuild(n,rs)
 assert raw==(d/'00 存本.txt').read_bytes()
 assert b''.join(chapters)==(d/'02 整理正文.txt').read_bytes()
 for label,seq in [('分章',chapters),('附录',appendix)]:
  for j,b in enumerate(seq,1):assert b==(d/label/f'{j:03}.txt').read_bytes()
 with Path(__file__).with_name('preface-288.csv').open(encoding='utf-8-sig')as f:
  assert list(csv.reader(f))[1:]==[list(map(str,row))for row in rows]
 print('北朝714962五份发文、两件、三附录与十二个注号通过')
if __name__=='__main__':test(*sys.argv[1:])
