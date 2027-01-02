from pathlib import Path
import re,unicodedata,hashlib
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def sha(s):return hashlib.sha256(s).hexdigest()
windows=[('003','2796',1879,1883,2009,2053),('084','2557',837,843,878,884),('091','2619',723,727,760,764),('091','2619',1153,1159,1270,1276)]
import csv,io,sys,json,subprocess
def run(v,p,w,make=False,search=None):
 d=Path('gap476')if make else p/'sources/cloud'
 rr=(d if make else v/'cloud/476')/'records'
 names={'2796':'谍影重重','2557':'海述祖淳安当官记','2619':'玻璃剑'}
 rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
 def table(fn,fields,data):
  f=d/(fn+'-476.csv');s=io.StringIO();t=csv.writer(s,lineterminator='\n')
  t.writerow(fields.split());t.writerows(data);b=s.getvalue().encode('utf-8-sig')
  if make:f.write_bytes(b)
  else:assert f.read_bytes()==b,f
 hist=v/'library/临高启明同人底稿总集'
 with (hist/'底稿索引.csv').open(encoding='utf-8-sig')as f:idx=list(csv.DictReader(f))
 with (p/'sources/cloud/catalog.csv').open(encoding='utf-8-sig')as f:catalog={x['编号']:x for x in csv.DictReader(f)}
 matches=[];chap=[];marks=[];targets=[];expected=set()
 for tag,k,a,b,i,j in windows:
  name=names[k];folder=v/'cloud'/tag/k
  raw=(folder/'02 整理正文.txt').read_bytes()
  assert sha(raw)==catalog[k]['存本SHA256']
  ls=['']+raw.decode().splitlines();x=norm(ls[a])[-18:];y=norm(ls[b])[:18]
  path='data/wikitext/'+name+'.txt'
  wiki=subprocess.check_output(['git','-C',w,'show',rev+':'+path]).decode()
  source='https://github.com/lzjluzijie/lgqm/blob/'+rev+'/'+path
  page=['']+wiki.splitlines()
  assert norm(page[i]).endswith(x)and norm(page[j]).startswith(y)
  if k=='2796':
   assert page[1975:2012]==page[2013:2050] and len(norm(''.join(page[1975:2012])))==972
  if k=='2557':assert page[802]=='==第三节==' and page[882]=='==第五节==' and '完璧书房'in page[878] and '完璧书坊'in page[884]
  if k=='2619':assert page[762]=='“行' and page[1272]=='（段落有缺失）'
  targets.append((k,a,x,y))
  marks.append([k,name,a,b,i,j,len(x),len(y),sha(x.encode()),sha(y.encode()),f'{source}#L{i}-L{j}'])
  row={'2796':3369,'2557':3124,'2619':3188}[k];r=idx[row-2];assert r['卷号']==k
  history=(hist/r['文件']).read_bytes();assert sha(history)==r['SHA256']
  for label,rawtext in [(f'L{k}/{row}',history.decode('utf-8-sig')),('W'+name,wiki),(k,raw.decode())]:
   t=norm(rawtext);ll=[m.end()for m in re.finditer(x,t)];rl=[m.start()for m in re.finditer(y,t)]
   expected.add((k,a,label));assert len(rl)==1 and ll
   lengths=[]
   for left in ll:
    right=rl[0];gap=t[left:right];lengths.append(len(gap))
    matches.append([k,a,label,left,right,len(gap),sha(gap.encode()),sha(t.encode())])
   assert lengths==([977,2]if k=='2796' and label!=k else [2]if k=='2796' else [15]if k=='2557' else [1]if a==723 else [9])
  if k=='2619'and a==1153:continue
  files=sorted((folder/('分件'if k=='2796'else'分章')).glob('*.txt'))
  assert len(files)=={'2796':46,'2557':36,'2619':18}[k]
  sep=b'\n' if k=='2796' else b''
  assert sep.join(f.read_bytes()for f in files)==raw
  for rank,f in enumerate(files,1):
   b0=f.read_bytes()
   chap.append([k,rank,int(f.stem),len(''.join(b0.decode().split())),sha(b0),len(sep),sha(raw)])
 table('borders','编号 作品 整理左 整理右 旧页左 旧页右 左长度 右长度 左SHA256 右SHA256 来源',marks)
 table('border-matches','编号 整理左 对照 左界后 右界前 归一间距 间隔SHA256 全件归一SHA256',matches)
 table('border-files','编号 顺序 档号 非空白字符 SHA256 件间换行数 整稿SHA256',chap)
 receipts=[]
 for i in range(9):
  b0=(rr/f'{i}.json').read_bytes();obj=json.loads(b0)
  assert obj['response']['archived_snapshots']=={}
  receipts.append([obj['k'],i,obj['u'],obj['time'],obj['response']['timestamp'],'本次未返回快照',sha(b0)])
 table('receipts','编号 序 地址 时间 目标日期 结果 回执SHA256',receipts)
 if search:
  refs=[];found=set()
  for base,file in zip(['历史正文及旧页、北朝','472批末云端'],search,strict=True):
   h=hashlib.sha256();count=0
   with open(file,'rb')as f:
    for line in f:
     count+=1;h.update(line);label,t=line.rstrip(b'\n').split(b'\t',1)
     for k,a,x,y in targets:
      if x.encode()in t or y.encode()in t:found.add((k,a,label.decode()))
   refs.append([base,count,h.hexdigest()])
  assert found==expected
  table('border-corpus','范围 条数 SHA256',refs)
 print('476 四组断点、三种存本共',len(matches),'个区间、分件',len(chap),'份、九条回执核合')
if __name__=='__main__':
 if not __debug__:raise SystemExit('请启用断言')
 run(*map(Path,sys.argv[1:4]),search=sys.argv[4:]or None)
