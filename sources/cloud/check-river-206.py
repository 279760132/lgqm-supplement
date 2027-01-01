"""从公开存页核第1至4章及说明。参数为批目录、网页快照目录。"""
import sys,hashlib,csv,re
from pathlib import Path
from lxml import html
def sha(b):return hashlib.sha256(b).hexdigest()
def cp(b):return len(''.join(b.decode().split()))
def build(path):
 k='S0052';b=path.read_bytes();p=html.fromstring(b.decode());tags=p.xpath('//*[starts-with(@id,"postmessage_")]')
 assert '续写十七章'in p.xpath('//title/text()')[0] and len(tags)==30
 ids=['532635887','532635888','532635919','532635992','532635997']
 site='https://web.archive.org/web/20260710222449/https://lgqmonline.top/thread-21393-1-1.html'
 files={};ch=[];ax=[];rr=[];parts=[];raw=[];j=1
 for num,idx in enumerate([1,2,8,16,17]):
  pid=ids[num];url=site+'#pid'+pid
  x=tags[idx-1];assert x.get('id')=='postmessage_'+pid
  div=x.xpath('ancestor::div[starts-with(@id,"post_")]')[-1]
  assert div.xpath('.//div[contains(@class,"authi")]/a[contains(@class,"xw1")]/text()')==['Explo~sion']
  for y in x.iter():
   assert y.tag in ['td','p','font','i','div','strong','br']
   y.attrib.clear()
  files['原帖/'+pid+'.html']=html.tostring(x,encoding='utf-8',with_tail=False)
  for y in x.iter():
   if y.tag in ['p','div','br','strong']:y.tail='\n'+(y.tail or '')
  a=[t.strip()for t in x.text_content().splitlines()if t.strip()]
  assert a[0].startswith('本帖最后由 Explo~sion 于 ')
  orig=('\n'.join(a)+'\n').encode();raw.append(orig)
  if not num:
   assert a[1]=='已授权@zmr1628进行续写' and a[2]=='同人简介'
   title='授权续写声明与同人简介'
   aux=orig;body=b''
  else:
   aux=(a.pop(0)+'\n').encode();title='第'+str(num)+'章编辑时间'
   assert a[0].startswith('第'+'一二三四'[num-1]+'章')
   text='\n'.join(a)+'\n'
   if num==4:
    assert text.count('*')==4 and len(re.findall(r'\*\*[^*\n]+\*\*',text))==1
    text=text.replace('**','')
   assert not set('*＊■□�').intersection(text) and text.count('“')==text.count('”') and text.count('‘')==text.count('’')
   body=text.encode();parts.append(body);files[f'分章/{num:03}.txt']=body
   ch.append([k,num,a[0],j,j+len(a)-1,cp(body),sha(body),url]);j+=len(a)
  ax.append([k,num+1,title,cp(aux),sha(aux),url]);files[f'附录/{num+1:03}.txt']=aux
  rr.append([k,idx,pid,num or '说明',sha(b),sha(orig),cp(orig),sha(body)if num else '',url])
 files['00 存本.txt']=b''.join(raw);files['02 整理正文.txt']=b''.join(parts)
 return files,ch,ax,rr
def check(batch,snap):
 d=batch/'S0052';files,ch,ax,rr=build(snap/'S0052.tmp')
 for name,b in files.items():assert (d/name).read_bytes()==b
 for p,r in [(d/'目录.csv',ch),(d/'附录目录.csv',ax),(batch/'river-206.csv',rr)]:
  with p.open(encoding='utf-8-sig')as f:assert list(csv.reader(f))[1:]==[list(map(str,row))for row in r]
 print('S0052 四章、五件附录、五个固定发文号核验通过')
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
