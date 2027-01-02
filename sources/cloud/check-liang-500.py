"""python3 check-liang-500.py 私档仓库 公开仓库"""
import hashlib,sys,csv,json,re,html,unicodedata,difflib
from pathlib import Path
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def extract(raw):
 u=re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',raw)
 u=re.sub('(?is)<div[^>]*>|<br[^>]*>','\n',u)
 a=[s.strip()for s in html.unescape(re.sub('(?s)<[^>]+>','',u)).splitlines() if s.strip()]
 return ('\n\n'.join(a[1:])+'\n').encode()
if __name__=='__main__':
 if not __debug__:raise SystemExit('请启用断言')
 v,p=map(Path,sys.argv[1:]);d=v/'cloud/500/2148-46';c=p/'sources/cloud'
 t=json.loads((d/'回帖.json').read_text())
 w=(d/'第四十六节对照.txt').read_text()
 y=(v/'cloud/472/2604-01/02 整理正文.txt').read_text().splitlines()
 for row,num,expected,ref in zip(rows(c/'liang-500.csv'),[11635555,11646349,11664894],[2013,1901,2317],[w,''.join(y[2:33]),''.join(y[36:63])],strict=True):
  raw=t[str(num)]['content']
  b=extract(raw);s=norm(b.decode())
  assert sha(raw.encode())==row['发文内容SHA256'] and sha(b)==row['分存SHA256'] and row['发文号']==str(num)
  assert len(s)==expected and sha(norm(ref).encode())==row['对照归一SHA256']
  if expected==2013:
   assert b==(d/'02 整理正文.txt').read_bytes()==(d/'分章/001.txt').read_bytes()
   assert sha(b)==next(r['存本SHA256']for r in rows(c/'catalog.csv')if r['编号']=='2148-46')
   lib=v/'library/临高启明同人底稿总集'
   entry=next(r for r in rows(lib/'底稿索引.csv')if r['卷号']=='2148')
   assert norm(ref) in norm((lib/entry['文件']).read_text())
   hits=[x.size for x in difflib.SequenceMatcher(None,s,norm(ref),autojunk=False).get_matching_blocks()if x.size>=15]
   assert (sum(hits),max(hits))==(1817,1047)
  else:assert s==norm(ref) and b==(d/f'{num}.txt').read_bytes()
 a=v/'records/audio'
 assert any(r['卷号']=='2148' and r['分集']=='46' and r['底稿SHA256']=='1426a66676eb3d1e17576eedf78f559f80eb83262aa2c15ab7be131c6e10ed20' for r in rows(a/'八部制作清单.csv'))
 assert any(r['书名']=='人到中年' and r['集号']=='46' and r['全书集数']=='95' and r['文件校验']=='SHA-256 一致' for r in rows(a/'八部备份核验.csv'))
 print('500 三帖、梁府原卷、焚楼两章和项目集号核合')
