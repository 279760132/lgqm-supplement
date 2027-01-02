"""从两库固定版本及北朝原帖核六题和回帖，正文与元数据分存。"""
import csv,io,hashlib,html,re,sys,subprocess,json,difflib,unicodedata
from pathlib import Path
from urllib.parse import quote
if not __debug__:raise SystemExit('启用断言')
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
k='S0945'
title='一五工作总结'
u='https://github.com/lzjluzijie/lgqm/blob/'+W+'/data/wikitext/'+quote(title)+'.txt'
v='https://github.com/lzjluzijie/beichao/blob/'+N+'/content/beichao/'
def git(d,key):return subprocess.check_output(['git','-C',d,'show',key])
def sha(x):return hashlib.sha256(x).hexdigest()
def count(x):return len(''.join(x.decode().split()))
def norm(x):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',x))
def text(x):return html.unescape(re.sub('(?s)<[^>]*>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',x))).strip()
def table(header,rr):
 f=io.StringIO();csv.writer(f,lineterminator='\n').writerows([header.split(','),*rr]);return f.getvalue().encode('utf-8-sig')
def build(w,n,raw):
 src=git(w,W+':data/wikitext/'+title+'.txt')
 old=src.decode().splitlines()
 nt=git(n,N+':content/beichao/590171.md').decode().splitlines()
 tr=git(n,N+':content/beichao/613300.md').decode().splitlines()
 posts=json.loads(raw)['posts'];assert len(posts)==65
 def section(i,j):
  return [y for x in old[i-1:j] if (y:=re.sub('<[^>]*>','',x).replace("'''","").strip().strip('=').strip())]
 intro=('\n\n'.join(section(24,32))+'\n').encode()
 files={'原页.wiki':src,'原帖.json':raw,'附录/001.txt':intro}
 sections=[];rr=[];start=1
 for seq,(i,j)in enumerate([(34,68),(72,102),(105,123),(127,143),(147,168),(172,178)],1):
  ss=section(i,j);s='\n\n'.join(ss);sections.append(s)
  b=files[f'分章/{seq:03d}.txt']=(s+('\n\n'if seq<6 else '\n')).encode()
  rr.append([k,seq,ss[0],start,start+s.count('\n'),count(b),sha(b),u+f'#L{i}-L{j}'])
  start+=b.count(b'\n')
 body=files['00 存本.txt']=files['02 整理正文.txt']=('\n\n'.join(sections)+'\n').encode()
 assert body==b''.join(files[f'分章/{i:03d}.txt']for i in range(1,7))
 files['目录.csv']=table('编号,顺序,分件名,起行,止行,非空白字符,SHA256,来源',rr)
 files['附录.csv']=table('编号,顺序,分件名,非空白字符,SHA256,来源',[[k,1,'题名及存疑数据说明',count(intro),sha(intro),u+'#L24-L32']])
 files['来源与校记.csv']=table('编号,作品,署名,基线,分类,云端存档,选用范围,非空白字符,存本SHA256,制作核查,来源,复核说明',[[k,title,'无头骑士（发起）','灰机旧页329','G','原件与整理稿私存','六题工作报告，另存题名及数据说明',count(body),sha(body),'本项目已核，资料单列',u+'#L1-L197','按旧页题序保留原字，原帖第三产业在张好古题前。']])
 a=norm(''.join(section(28,178)));b=norm(text(posts[0]['content']))
 assert len(a)==len(b)==3643 and a.replace('来着张好古的报告第三产业','第三产业来着张好古的报告')==b
 credits=[]
 for num,pid,author,line,end,seq,desc in [
 (1,6885528,'无头骑士',10,116,0,'发起及汇编，旧页标完结待转正'),
 (11,6887491,'无头骑士',208,212,0,'说明数据为拟定值'),
 (14,6888906,'鹰从天降',246,254,3,'真理部、审核出版等'),
 (15,6889248,'Brain1127',258,280,4,'教育园和扫盲，非整帖照搬'),
 (16,6889363,'波尔布特',284,308,5,'海事统计及警备队，职能分配有改动'),
 (45,7131184,'南海',648,658,1,'农业建议'),
 (46,7131195,'南海',662,666,1,'农机下乡与禽蛋收购'),
 (47,7131414,'无头骑士',670,682,0,'确认按南海思路修改')]:
  r=posts[num-1];assert int(r['pid'])==pid and nt[line-1].startswith(author+' 于')
  same=difflib.SequenceMatcher(None,norm(sections[seq-1]),norm(text(r['content'])),autojunk=False).find_longest_match().size if seq else ''
  credits.append([k,author,pid,seq or '',same,desc,v+f'590171.md#L{line}-L{end}'])
 for line in [1252,2092]:assert '3852086136'in tr[line-1] and title in tr[line-1]
 credits.append([k,'','','','','转载目录两处同链，仅作线索 http://tieba.baidu.com/p/3852086136',v+'613300.md#L1252-L2092'])
 return files,table('编号,署名,北朝PID,题次,归一最长连续相同字符,证据,出处',credits)
if __name__=='__main__':
 c,d,w,n=map(Path,sys.argv[1:]);d=d/'cloud/329'/k
 files,credits=build(w,n,(d/'原帖.json').read_bytes())
 for key,val in files.items():assert (d/key).read_bytes()==val,key
 assert (c/'report-credits-329.csv').read_bytes()==credits
 print('329 六题、题注、原页、65帖及供稿对应已核')
