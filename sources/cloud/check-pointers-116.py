from pathlib import Path
import subprocess,re,csv,sys,hashlib
ref='e85b5ff40ed8fd6ae999b881cda35a537f91e742'
def check(repo):
 def tree(*cmd):return subprocess.check_output(['git','-C',repo,*cmd])
 fs=[x for x in tree('ls-tree','-r','--name-only','-z',ref).decode().split('\0') if x.endswith('.md')and not re.search('临高人物库|地虎噬天王',x)]
 assert len(fs)==42 and b'\nparent ' not in tree('cat-file','-p',ref)
 with Path(__file__).with_name('pointers-116.csv').open(encoding='utf-8-sig')as stream:rows=list(csv.DictReader(stream))
 src={x:tree('show',ref+':'+x).decode().splitlines()for x in fs}
 for r in rows:
  name=r['文档'];i=int(r['行']);s=src[name][i-1]
  assert r['核对词']in s and r['行指纹']==hashlib.sha256(s.encode()).hexdigest()
  assert r['来源'].endswith('#L'+str(i))and ref in r['来源']
 assert not any(term in s for t in src.values()for s in t for term in ('特别篇二','故事提纲'))
 hits=[(i,s)for t in src.values()for i,s in enumerate(t,1) if '进击旅顺口' in s]
 assert len(hits)==4 and all(i==1 and ('游戏设定文档' in s or 'UI Demo' in s)for i,s in hits)
 assert len(rows)==12
 print('S0033 固定版本42份文档、十二处同词及出处复验通过')
if __name__=='__main__':check(*sys.argv[1:])
