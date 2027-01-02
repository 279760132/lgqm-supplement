"""第421批。补遗根、私库根。复核卷2026与雷州篇人物关系、发文及外链存证。"""
import csv,io,hashlib,sys,json,re,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
p,v=map(Path,sys.argv[1:]);c=p/'sources/cloud';make=__name__=='__assemble__'
d=Path('study421')if make else c
q=d if make else v/'cloud/421'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def emit(name,keys,ls):
 f=d/(name+'-421.csv');s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(keys.split());w.writerows(ls)
 b=s.getvalue().encode('utf-8-sig')
 if make:f.write_bytes(b)
 assert b==f.read_bytes()
 print(name,len(ls))
src=p/'sources';a='S0401';b='S0421';g='S0432'
catalog={x['编号']:x for x in rows(c/'catalog.csv')}
links=[x for x in rows(src/'collection-13-links.csv')if x['编号']==b]
z,=[x for x in rows(src/'collection-13-links.csv')if x['编号']==a]
ch=rows(src/'collection-13-parts.csv')
ah=next(v.glob('library/*十三辑/分书/S0401 *'))
bh=v/'cloud/038/S0421'
gh=next(v.glob('library/*续收/分书/S0432 *'))
rec=[];idx={}
for x in ch:
 k=x['编号']
 if k not in (a,b):continue
 base=ah if k==a else next(v.glob('library/*十三辑/分书/S0421 *'))
 tag='附录'if x['分区']=='附录'else'分件'
 i=int(x['顺序']);u=x['阅读地址'];j=x['发文号或旧稿定位']
 f,=(base/tag).glob(f'{i:03}*txt')
 t=f.read_bytes();s=t.decode().splitlines()
 assert sha(t)==x['分件 SHA-256'] and u.endswith('#pid'+j)
 rec.append([k,j,x['分区'],i,x['分件名'],len(s),x['非空白字符'],sha(t),u])
 idx[j]=['']+s
assert len(rec)==10
r,=[x for x in rows(src/'continued-parts.csv')if x['编号']==g]
o,=(gh/'分件').glob('001*.txt')
assert sha(o.read_bytes())==r['整理后 SHA256']==catalog[g]['存本SHA256']
ss=['']+o.read_text().splitlines();assert len(ss)==42
assert sha((v/'cloud/014/S0432/02 整理正文.txt').read_bytes())==sha(o.read_bytes())
rec.append([g,r['发文号'],'正文',1,r['分件'],41,r['整理后非空白字符'],sha(o.read_bytes()),r['原帖位置']])
emit('reposts','编号 发文号 分区 原序 题名 行数 非空白字符 原件SHA256 来源',rec)
plans=idx['532445471']
assert len(links)==5 and len(plans)==12
look=[]
for i,x in enumerate(links,1):
 assert plans[2*i+1]==x['核查项'] and x['原帖'].endswith('#pid532445471')
 look.append([b,i,x['对照出处'],x['核查项'],x['原帖']])
assert (bh/'附录/001.txt').read_text().splitlines()==plans[1:]
assert (bh/'分章/001.txt').read_bytes()==(c/'text/S0421-01/manuscript.txt').read_bytes() or (bh/'分章/001.txt').read_bytes().strip()==(c/'text/S0421-01/manuscript.txt').read_bytes().strip()
t=(src/'forum-continued.md').read_text().splitlines()[50]
u=re.findall(r'https://lgqmonline.top/thread-(\d+)-1-1.html#pid(\d+)',t)
assert u==[('11509','532448764'),('11511','532448774'),('11509','532448775')]
def addr(t,j):return f'https://lgqmonline.top/forum.php?mod=redirect&goto=findpost&ptid={t}&pid={j}'
for i,((tid,j),txt)in enumerate(zip(u,['署名首发','匿名复发','前帖重复说明']),1):look.append([g,i,addr(tid,j),txt,'https://lgqmonline.top/thread-'+tid+'-1-1.html#pid'+j])
look+=[[a,1,'https://lgqm.gq/thread-7954-1-1.html','旧域名推查',z['原帖']],[a,2,addr('7954','532352889'),'上篇发文定位',rec[0][-1]]]
assert rec[0][1]=='532352889'
rr=[]
for k,i,url,n,source in look:
 raw=(q/'query'/f'{k}-{i}.json').read_bytes();js=json.loads(raw)
 assert js['url']==url and not js.get('error') and js['archived_snapshots']=={}
 rr.append([k,i,n,url,source,'未返回快照',sha(raw)])
emit('receipts','编号 查询号 目标 查档地址 原位 结果 回执SHA256',rr)
f=idx['532352886'];assert z['对照出处']in ''.join(f) and '雷州篇'in f[-3] and '临高篇'in f[-1]
main=idx['532352889'];assert len(main)==320 and '王星白元老的女儿'in main[69]and '渡海'in main[319]
assert sha((ah/'02 校读正文.txt').read_bytes())==catalog[a]['存本SHA256']
rev='41495a88d59c30976e28d1874ae8e8c4360404e9'
refs=[];n1=n2=n3=0
for i in range(1,99):
 path=f'content/2026/{i:04}.md'
 data=subprocess.check_output(['git','-C',p,'show',rev+':'+path]);s=data.decode()
 assert '季升' not in s and '眺望那绯红的彼岸'not in s
 v1=s.count('王汐音');v2=s.count('未来文化研究会')
 n1+=v1;n2+=v2;n3+=bool(v1)
 if i==67:assert '妹妹'in s.splitlines()[64] and '王汐音'in s.splitlines()[64]
 if i==90:assert '王汐音'in s.splitlines()[124] and '女儿'in s.splitlines()[124] and '名字'in s.splitlines()[124]
 if v1 or v2:
  ls='、'.join(str(j)for j,h in enumerate(s.splitlines(),1)if '王汐音'in h or '未来文化研究会'in h)
  refs.append([a,'2026',i,v1,v2,ls,sha(data),f'https://github.com/279760132/lgqm-supplement/blob/{rev}/{path}#L'+ls.split('、')[0]])
emit('knut','编号 卷号 原序 王汐音次数 未来文化研究会次数 所在行 全件SHA256 定位',refs)
print(n1,n2,n3)
queries=json.loads((q/'queries.json').read_text())
assert len(queries)==6 and all(n==0 and not res and k in [a,b,g]for k,s,n,res in queries)
emit('search','编号 代码检索式 返回数 范围',[[k,s,n,'GitHub默认分支，最多12条']for k,s,n,res in queries])
