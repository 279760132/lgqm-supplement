"""复验2851旧页访谈、北朝首楼、同署发文、同题分集和原编号，所有文件只读。"""
import argparse,csv,gzip,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
from urllib.parse import unquote
if not __debug__:raise SystemExit('请启用断言')
cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('public',type=Path)
for opt in 'original private north sjk threads old-index cloud-index'.split():cli.add_argument('--'+opt,type=Path)
cli.add_argument('--before',action='store_true',help='合并前复核，使用原件库或原书库')
q=cli.parse_args()
c=q.public/'sources/cloud'
def h(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def rows(f):return read((c/f).read_bytes())
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def link(repo,url):
    rev,path=url.split('/blob/')[1].split('/',1)
    return git(repo,rev,unquote(path.split('#')[0]))
def chosen(rs):return [r for r in rs if r['编号']=='2851']
def one(rs):
    r,=chosen(rs);return r
def table(name,digest):
    b=Path(__file__).with_name(name+'-223.csv').read_bytes();assert h(b)==digest
    return read(b)
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def longest(x,y):return SequenceMatcher(None,x,y,autojunk=False).find_longest_match().size
m,=table('eagle','2cc4efc925e8639ba96661a62ca30c7c738fc79d0715f6b3c78de0398ec2a069')
pos=table('eagle-positions','a6ea1ec4f60d37a29c9f70e91ea542c82abcbf373ac9ea85d0be322dd4577c71')
di=m['选本SHA256'];ni=m['北朝存本SHA256'];u=m['来源'];nu=m['北朝首帖']
part=one(rows('chapters-012.csv'));assert part['来源']==u and part['原分件SHA256']==part['整理SHA256']==di
assert one(rows('editions-012.csv'))['归一SHA256']==m['归一SHA256']
wit={r['文件']:r for r in chosen(rows('witnesses-012.csv'))}
assert wit['北朝初帖.txt']['SHA256']==ni and wit['北朝初帖.txt']['来源']==nu
base='d413a1659154e5b5d020c51f29281eb3dd866db7'
def state(rev,f):return one(read(git(q.public,rev,f)))
f='sources/cloud/catalog.csv';g='production/list.csv'
assert state(base,f)==state('809a0b7f977b4d981ecef79f0978efa83758bbfc',f)
old=state(base,g);assert old==state('0005a6286a5e2f4425ffdcc5f34ed0acc8c2c621',g)
assert old['版本指纹']==di[:12]and old['可开始制作']=='否' and old['成品依据']=='项目清单未命中'
assert all(old[k]=='未见' for k in ['已生成音频','已制成视频','已上传B站'])
wb=[];nb=[]
if not q.before:
    p=c/'text/2851';wb.extend([(p/'manuscript.txt').read_bytes(),(p/'chapters/001.txt').read_bytes()])
    assert one(rows('text/index.csv'))['选本SHA256']==di
    assert one(rows('catalog.csv'))['分类']=='A'and one(rows('ready.csv'))['编号']=='2851'
    job=one(read((q.public/g).read_bytes()))
    assert job['可开始制作']=='是'and len(job['版本指纹'])>=12 and di.startswith(job['版本指纹'])
else:assert q.original or q.private
if q.private:
    p=q.private/'cloud/012/2851'
    wb.extend((p/z).read_bytes()for z in ('00 存本.txt','02 整理正文.txt','分章/001.txt'))
    nb.append((p/'来源/北朝初帖.txt').read_bytes())
if q.original or q.private:
    z=link(q.original,u)if q.original else(p/'来源/旧页.txt').read_bytes()
    if q.private:assert z==(p/'来源/旧页.txt').read_bytes()
    assert h(z)==wit['旧页.txt']['SHA256']
    a=['']+z.decode().splitlines()
    assert m['署名']in a[16] and m['知乎题录']in a[17] and '未完结'in a[26]and '2018-11-11'in a[19]
    assert [i for i in range(38,83)if a[i].strip()]==list(range(38,73,2))
    wb.append(('\n'.join(a[38:73])+'\n').encode())
if q.north:
    z=link(q.north,nu);assert h(z)=='7a834bd4a2e97e8b548a1b263365020b732428f2563ef87234e3213d5f1b34d2'
    a=['']+z.decode().splitlines()
    assert '【短同人】'+m['作品'] in a[4] and m['署名']in a[10] and m['署名']in a[82]
    assert a[48]=='---------' and '2019-2-27 22:06:25'in a[10]
    nb.append(('\n'.join(a[12:47])+'\n').encode())
if q.threads:
    z=q.threads
    def threads():
        with gzip.open(z,'rb')as src:
            for line in src:yield json.loads(line)
    t=next(x for x in threads()if str(x['tid'])=='796746');p0=t['posts'][0]
    assert t['post_count']==7 and len(t['posts'])==8 and t['title']=='【短同人】'+m['作品']
    assert str(p0['pid'])==m['北朝首帖PID'] and h(p0['content'])=='00df702b7d2424d524f127ac61040186a5b2acd0fefe235fd1b8820657a70d33'
    p6=t['posts'][6]
    assert str(p6['pid'])==m['北朝作者答复PID'] and h(p6['content'])=='a92086e50dad382b9a5de4c4a5562a63715de5373b0626a5bd8df285a22e692c'
    assert p0['uid']==p6['uid']
    words=[html.unescape(x.strip())for x in re.sub('<[^>]*>','',p0['content']).splitlines()if x.strip()]
    nb.append(('\n\n'.join(words)+'\n').encode())
    own=[];found=set();cnt=0
    for it,x in enumerate(threads(),1):
        for post in x['posts']:
            cnt+=1
            if post['uid']==p0['uid']:own.append((x['tid'],post['pid']))
            if re.search('雏鹰之怒|雛鷹之怒|澳宋空军第一战|49287140|796746',x['title']+(post['content']or'')):found.add(x['tid'])
    assert (it,cnt,len(own))==(5413,222890,14)and found=={796746}
    assert [str(i)for j,i in own if j==796746]==[m['北朝首帖PID'],m['北朝作者答复PID']]
assert len(wb)>0 and all(h(z)==di for z in wb) and all(h(z)==ni for z in nb)
w=wb[0].decode();v=norm(w);assert h(v)==m['归一SHA256'] and len(v)==2989
def check(s,col,n):
    lines=s.splitlines();assert len(lines)==35 and len(''.join(s.split()))==n
    assert not re.search('[*�歌唱]',s)and len(pos)==18 and all(not y for y in lines[1::2])
    for i,(r,para)in enumerate(zip(pos,lines[::2])):
        assert int(r['顺序'])==i+1 and r[col+'段SHA256']==h(para)and r['北朝PID']==m['北朝首帖PID']
        assert int(r[col+'字符'])==len(''.join(para.split()))
        assert [int(r[k])for k in ('存本行','旧页行','北朝行')]==[2*i+1,2*i+38,2*i+12]
        assert r['旧页']==u.split('#')[0]+'#L'+r['旧页行']and r['北朝']==nu.split('#')[0]+'#L'+r['北朝行']
        assert para.count('“')==para.count('”')and para.count('（')==para.count('）')
    assert '1707年11月11日'in lines[0]and '平叛全部结束'in lines[-1]and lines[-1].endswith('纪念他们！')
check(w,'选本',3313);vs=[v]
if nb:
    n=nb[0].decode();check(n,'北朝',3321);vs.append(norm(n))
    diffs=[]
    for i,(a,b)in enumerate(zip(w.splitlines(),n.splitlines()),1):
        for op,k,l,u1,u2 in SequenceMatcher(None,norm(a),norm(b),autojunk=False).get_opcodes():
            if op!='equal':diffs.append(list(map(str,[i,i+11,op,k,l,u1,u2])))
    assert diffs==[list(r.values())[1:8]for r in chosen(rows('variants-012.csv'))]and len(diffs)==23
    assert all(sum(t[0]==p['存本行'] for t in diffs)==int(p['归一异文数'])for p in pos)
if q.sjk:
    z=link(q.sjk,m['北朝镜像']);assert h(z)=='166c415ab0fb61b1589c42e3799c645f8a11cde376aa77980b2c34a4e289641e'
    lines=z.decode().splitlines()[11:46:2]
    assert len(lines)==18 and all(h(''.join(s.split()))==r['北朝段SHA256']for s,r in zip(lines,pos))
if q.private:
    lib=q.private/'library/临高启明同人底稿总集';refs=read((lib/'底稿索引.csv').read_bytes())
    def saved(volume,seq):
        item,=[r for r in refs if r['卷号']==volume and r['原序']==seq]
        b=(lib/item['文件']).read_bytes();assert h(b)==item['SHA256'];return b
    assert saved('2851','1')==wb[0]
    rec=q.private/'records/audio';files={}
    for name in '全书总表 八部制作清单 八部备份核验 公开稿件 底稿对照 逐集视频 投稿记录'.split():
        f=rec/(name+('.json'if name=='投稿记录'else'.csv'));s=f.read_text(encoding='utf-8-sig')
        assert not any(word in s for word in '谢雨晨 796746 空军第一战 花莲 伏波军空军 台湾平叛 49287140 雏鹰之怒'.split())
        if f.suffix=='.csv':files[name]=read(f.read_bytes())
    for name,idx,expected in [('底稿对照','原序',{('2013','37'),('2025','523')}),('逐集视频','分P',{('2013','37'),('2025','87')})]:
        assert {(r['卷号'],r[idx])for r in files[name]if '雏鹰'in r['标题']}==expected
    for vol,seq,partno,size in [('2013','37','37',4),('2025','523','87',5)]:
        sel,=[r for r in files['底稿对照']if r['卷号']==vol and r['原序']==seq]
        ep,=[r for r in files['逐集视频']if r['卷号']==vol and r['分P']==partno]
        f=saved(vol,seq);assert sel['标题']in ep['标题']and h(f)==sel['SHA256']
        assert all(longest(x,norm(f.decode('utf-8-sig')))==size for x in vs)
    for tag,k,size in [('012','2455',6),('014','S0504',7),('078','S0639',6),('138','S0042',6)]:
        s=(q.private/'cloud'/tag/k/'02 整理正文.txt').read_text()
        assert all(longest(x,norm(s))==size for x in vs)
if q.old_index or q.cloud_index:
    blocks={s[i:i+15]for s in vs for i in range(len(s)-14)}
    def compare(f,digest,n,expected):
        assert h(f.read_bytes())==digest
        hits=set()
        with f.open(encoding='utf-8')as st:
            for num,line in enumerate(st,1):
                key,s=line.rstrip('\n').split('\t',1)
                if any(s[i:i+15]in blocks for i in range(len(s)-14)):hits.add(key)
        assert num==n and hits==set(expected)
    if q.old_index:compare(q.old_index,'3655199685c82c488bfff614e5124b374a13a349ad0ccdc2eb54155ad568726a',15582,['L2851/3426','W'+m['作品'],'N796746'])
    if q.cloud_index:compare(q.cloud_index,'6810c97ee9bfdeb26dadb8417ff889b2276e0914abb78dd8decfae2342ee1a3f',1510,['2851'])
print('2851，18段3313字，选本',di[:12],'已核',','.join(k for k,v in vars(q).items()if v))
