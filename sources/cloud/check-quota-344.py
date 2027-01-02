from pathlib import Path
import html,json,gzip,csv,hashlib,subprocess,re,unicodedata
REV='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def count(v):return len(''.join(v.decode().split()))
def fields(rows):return [list(r.values())for r in rows]
def same(rows,reference):assert [list(map(str,z))for z in rows]==fields(reference)
def longest(s,y):
    # 二分寻找最长连续匹配，返回归一字符偏移，不输出正文。
    def match(m):
        if not m:return 0,0
        pos={}
        for i in range(len(s)-m+1):pos.setdefault(s[i:i+m],i)
        for j in range(len(y)-m+1):
            at=pos.get(y[j:j+m])
            if at is not None:return at,j
        return None
    top=min(len(s),len(y),16)
    if top==0:return 0,0,0
    lo=0
    while match(top):
        lo=top;top*=2
    while lo+1<top:
        mid=(lo+top)//2
        if match(mid):lo=mid
        else:top=mid
    a,b=match(lo)
    return a,b,lo
def project(body,private,CHILD):
    import collections,bisect
    lib=private/'library/临高启明同人底稿总集'
    archive=read(lib/'底稿索引.csv')
    s=norm(body.decode());bounds=[];total=0
    for u in body.decode().splitlines():
        total+=len(norm(u));bounds.append(total)
    assert total==len(s)
    hits={s[i:i+8]for i in range(len(s)-7)}
    stats=collections.defaultdict(lambda:[0,0,0,0])
    result=[]
    for r in archive:
        k=r['卷号'];stats[k][0]+=1
        if not r['文件']:continue
        b=(lib/r['文件']).read_bytes()
        assert sha(b)==r['SHA256']
        stats[k][1]+=1
        y=norm(b.decode('utf-8-sig'))
        if not any(y[i:i+8]in hits for i in range(0,len(y)-7,8)):continue
        a,z,m=longest(s,y)
        if m<15:continue
        result.append([CHILD,k,r['原序'],r['篇名'],a,z,m,bisect.bisect_right(bounds,a)+1,bisect.bisect_right(bounds,a+m-1)+1,sha(s[a:a+m].encode()),sha(b)])
        stats[k][2]+=1;stats[k][3]=max(stats[k][3],m)
    return result,stats
from lxml import html as dom
import sys,io
v,p,src=map(Path,sys.argv[1:4]);build=__name__=='__assemble__'
base=src/'raw' if build else v/'cloud/344'
cloud=p/'sources/cloud';k='S0005-301';d=base/k
def save(f,b):
 if build:
  f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 assert f.read_bytes()==b,f
def table(t,h,items):
 f=io.StringIO();w=csv.writer(f,lineterminator='\n');w.writerow(h.split());w.writerows(items)
 save((src if build else cloud)/(t+'-344.csv'),f.getvalue().encode('utf-8-sig'))
receipts=[]
for i in range(10):
 q=base/f'查档/{i}.json';a=json.loads(q.read_text())
 assert a['url']=='https://lgqmonline.top/forum.php?mod=viewthread&tid=20853&page='+str(i+2)
 assert (i==9)==bool(a['archived_snapshots'])
 receipts.append(['S0005',i+2,a['url'],sha(q.read_bytes()),'20260519034050'if i==9 else '无快照'])
table('quota-pages','编号 页号 查档入口 回执SHA256 结果',receipts)
page=(src/'9.tmp').read_bytes()
assert sha(page)=='c5d27fcbd18820d0aac3d5f837afe80cb3e9ad561c91e3270e22cb0b3208289e'
site=a['archived_snapshots']['closest']['url'].replace('http://','https://',1)
assert site=='https://web.archive.org/web/20260519034050/'+a['url']
t=dom.fromstring(page.decode());assert '面首'in t.xpath('//title/text()')[0]
nodes=t.xpath('//*[starts-with(@id,"postmessage_")]')
assert len(nodes)==27
work=[];lines=[]
for i,x in enumerate(nodes,1):
 pid=x.get('id')[12:]
 div=t.get_element_by_id('post_'+pid)
 a=div.xpath('.//div[contains(@class,"authi")]/a[contains(@class,"xw1")]')
 if not a or a[0].text_content().strip()!='lop717211':continue
 assert 'space-uid-18635.html' in a[0].get('href')
 dt=div.xpath('.//em[starts-with(@id,"authorposton")]/text()')[0].replace('发表于 ','')
 for q in x.xpath('.//div[@class="quote"]'):q.drop_tree()
 for z in x.iter():
  assert z.tag in ['td','br','i','font','strong','span','p','div','a']
  z.attrib.clear()
 node=dom.tostring(x,encoding='utf-8',with_tail=False)
 save(d/'原帖'/(pid+'.html'),node)
 note={'532650452':'番外名额下','532650587':'契卡讨论','532650776':'设定说明','532651514':'更新计划'}[pid]
 work.append([k,i,pid,dt,'lop717211',18635,note,sha(node),sha(page),site+'#pid'+pid])
 if i!=1:continue
 assert pid=='532650452'and set(z.tag for z in x.iter())=={'td','br'}
 raw=x.text_content().encode();save(d/'00 存本.txt',raw)
 lines=[u.strip()for u in raw.decode().splitlines()if u.strip()]
 assert len(lines)==33 and lines[0]=='《临高启明》同人《面首 番外 名额·下》'
 body=('\n\n'.join(lines)+'\n').encode()
 assert count(raw)==count(body)==2583 and norm(raw.decode())==norm(body.decode())
 assert len(set(lines))==len(lines)
 assert all(u.count('“')==u.count('”')and u.count('‘')==u.count('’') for u in lines)
 assert not re.search('[唱歌曲*＊�□■]|待续|全文完',body.decode())
 save(d/'02 整理正文.txt',body);save(d/'分章/001.txt',body)
assert len(work)==4
table('quota-posts','编号 页内序 发文号 发表时间 作者 作者号 性质 节点SHA256 网页SHA256 来源',work)
table('quota-lines','编号 段序 合稿行 性质 字符 段SHA256 来源',[[k,i,2*i-1,'原题'if i==1 else'正文',count(t.encode()),sha(t.encode()),work[0][-1]]for i,t in enumerate(lines,1)])
assert sha((v/'cloud/200/S0005/02 整理正文.txt').read_bytes())=='26445f6d1f0239d600d0ae5935b5ebbef420d3409c60de2f03a63a239a3eaae4'
print(k,sha(body),len(norm(body.decode())),count(body),'字',len(work),'个署名节点',flush=True)
if '--all'in sys.argv:
 hits,stats=project(body,v,k)
 print(len(hits),'同文片段',hits[:4],flush=True)
 assert not hits and sum(x[1]for x in stats.values())==3523
extra=[]
for i,lab in enumerate(['作者视图','主题动态首页','静态第12页','静态第10页'],10):
 q=base/f'查档/{i}.json';a=json.loads(q.read_text())
 assert '20853'in a['url']and not a['archived_snapshots']
 extra.append(['S0005',lab,a['url'],sha(q.read_bytes()),'未返回快照'])
table('quota-extra','编号 入口 查档地址 回执SHA256 结果',extra)
assert raw==b'\n'+body[:-1]and sha(body)=='cf32d3291ecb7389095e8504eb758c91c884d4c7b62c63eb021fb7d2069951ea'
if not build:
 def find(path,key):return next(r for r in read(path)if r['编号']==key)
 for f in ['catalog','missing']:
  x=find(cloud/(f+'.csv'),k);assert x['分类']=='C' and x['存本SHA256']==sha(body)
 assert find(cloud/'serials.csv','S0005')['存本SHA256']==sha((v/'cloud/200/S0005/02 整理正文.txt').read_bytes())
 assert find(cloud/'editions-344.csv',k)['基线SHA256']==sha(raw)
 assert find(cloud/'chapters-344.csv',k)['SHA256']==sha(body)
 assert find(p/'production/list.csv',k)['可开始制作']=='否'
 assert find(p/'production/list.csv',k)['版本指纹']==sha(body)[:12]
 assert not (cloud/'text'/k).exists()
