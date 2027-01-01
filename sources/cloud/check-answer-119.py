"""S0856 第三则八段的散列，官坛S0857仅核题录。不下载或输出正文。"""
import argparse,csv,gzip,hashlib,html,io,json,re,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('核验时请不要使用 -O')
PUB='5c447d983e752486f98f40b6ef54517e1a065285'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
RAW='912a6237e0de7a55d2d69c6b4aea47f3ae001ddb7b395149b1ada2f72db618c2'
SEL='b42c5d2d382c59d99718d2f04410a99c74b3aceb7f5695d334ba04a906bb4e19'
POSTS={697671:(9907592,'0c13782f94723ad514ba172f0afe7e833f87902abbd649a29e343870fb58d2ee'),
707639:(10220467,'1c8660f563cf4ba0d2f2e8e122ffe2c58c117085d1ce97eb823b0432a59a0dc3'),
753128:(11756586,'57212e5c64100a4874c46b5f949cf2c7ff121e145c7af295fd41688f0bbe2923')}
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def sha(b):return hashlib.sha256(b).hexdigest()
def check_answer(payload):
 s=payload.decode()
 state=json.loads(re.search(r'<script[^>]*id="js-initialData"[^>]*>(.*?)</script>',s,re.S)[1])
 obj=state['initialState']['entities']['answers']['160208672']
 assert obj['author']['name']=='汪涵' and obj['id']==160208672
 assert (obj['createdTime'],obj['updatedTime'])==(1493016022,1496896338)
 assert obj['reshipmentSettings']=='disallowed' and obj['isCopyable'] is False
 b=obj['content'];assert sha(b.encode())==RAW
 assert not re.search('改编|有声|音频|语音|配音|朗诵|播讲|广播|朗读|二创|音视频|授权|转载',b)
 parts=[]
 for pid,y in re.findall(r'<p(?: data-pid="([^"]+)")?>(.*?)</p>',b,re.S):
  txt=html.unescape(re.sub(r'<[^>]+>','',y)).strip()
  if txt:parts.append((pid,txt))
 assert len(parts)==42 and [i for i,(_,v)in enumerate(parts,1)if re.fullmatch(r'\d，',v)]==[1,8,18,27,36]
 assert [sum(len(''.join(v.split()))for _,v in parts[a-1:z])for a,z in [(1,7),(8,17),(18,26),(27,35),(36,42)]]==[130,242,449,227,140]
 assert sha(('\n'.join(v for _,v in parts)+'\n').encode())=='021a2a1da5f2955b9bdfddb899ad455c12b75eb670eac7856756afe9b20d4dab'
 assert all(not re.search('临高|文德嗣|克拉克瓷|执委会|元老|澳宋',v)for _,v in parts[:17]+parts[26:])
 return [(n,pid,len(''.join(v.split())),sha(v.encode())) for n,(pid,v) in enumerate(parts,1) if 19<=n<=26]
def verify(pub,north,private=None,snapshot=None,threads=None):
 data=list(csv.DictReader(Path(__file__).with_name('answer-119.csv').open(encoding='utf-8-sig')))
 checks=[(int(r['知乎非空段']),r['知乎段标识'],int(r['非空白字符']),r['段SHA256'])for r in data]
 assert [int(r['北朝行'])for r in data]==list(range(18,33,2))
 assert [r[0]for r in checks]==list(range(19,27)) and sum(y[2]for y in checks)==447
 def lines(n):return ['']+git(north,NORTH,f'content/beichao/{n}.md').decode().splitlines()
 t=lines(697671)
 assert '东莞义士'in t[10] and '58600449/answer/160208672'in t[14] and '第三条'in t[16]
 part=t[18:33:2]
 assert [(len(''.join(x.split())),sha(x.encode()))for x in part]==[r[2:]for r in checks]
 assert sha(('\n\n'.join(part)+'\n').encode())==SEL
 assert '汪涵'in lines(707639)[320] and '2017/4/25'in lines(707639)[320]
 assert '神转折'in lines(753128)[576]
 scope=list(csv.DictReader(io.StringIO(git(pub,PUB,'sources/cloud/scope-117.csv').decode('utf-8-sig'))))
 assert len(scope)==93 and [r['选本SHA256']for r in scope if r['编号']=='S0856']==[SEL]
 if private:
  d=private/'cloud/099/S0856'
  assert sha((d/'02 整理正文.txt').read_bytes())==sha((d/'分章/001.txt').read_bytes())==SEL
 if snapshot:
  assert check_answer(snapshot.read_bytes())==checks
  print('原答署名、时间、转载字段、五条及第三条段散列通过。')
 if threads:
  found=set()
  with (gzip.open if threads.suffix=='.gz' else open)(threads,'rt',encoding='utf-8')as f:
   for line in f:
    thread=json.loads(line);n=int(thread['tid'])
    if n not in POSTS:continue
    pid,digest=POSTS[n]
    post,=[p for p in thread['posts']if int(p['pid'])==pid]
    assert sha(post['content'].encode())==digest;found.add(n)
  assert found==set(POSTS)
  print('北朝三条固定发文通过。')
 print('S0856 八段447字与099选本、北朝题录及对照表相合。')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('pub',type=Path);p.add_argument('north',type=Path);p.add_argument('private',nargs='?',type=Path)
 p.add_argument('--snapshot',type=Path);p.add_argument('--threads',type=Path)
 verify(**vars(p.parse_args()))
