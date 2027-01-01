"""离线核对，参数依次为私存、补遗、旧书库、北朝库、可选北朝离线发文包。"""
import csv, gzip, hashlib, io, itertools, json, re, subprocess, sys, unicodedata
from pathlib import Path
if not __debug__: raise SystemExit('请启用断言')
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
P='4a7be3a698632f1b6660501375137d11d728fda3'
O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def git(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(p):return rows(p.read_bytes())
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def one(root,mask):
    p,=root.glob(mask)
    return p
def longest(a,b):
    if len(a)>len(b):return longest(b,a)
    def exists(n):
        S={a[i:i+n]for i in range(len(a)-n+1)}
        return any(b[j:j+n]in S for j in range(len(b)-n+1))
    low=0;high=min(12,len(a)+1)
    while high<=len(a) and exists(high):
        low=high;high=min(2*high,len(a)+1)
    while high-low>1:
        n=(high+low)//2
        if exists(n):low=n
        else:high=n
    return low

def verify(v,p,o,n,g=None):
    threads={tid:['']+git(n,N,f'content/beichao/{tid}.md').decode().splitlines()for tid in (716988,763546,762399)}
    facts=[
      (716988,10515951,80,[82],'自陈在贴吧写三篇','贴吧里我写了3篇同人'),
      (716988,10518636,116,[126,128,130],'自列杭州站、招揽、婚礼三题','杭州站新元老 有选择性的招揽名人 澳宋下的第一场集体婚礼'),
      (716988,10521620,150,[162],'确认三篇风格不同','我的三同人 风格也不一样'),
      (763546,12016681,16,[18],'就杜易斌出处并列招揽、婚礼及动物保护','招揽同人 集体婚礼 灭绝和濒危动物保护'),
      (763546,12043942,94,[102],'原账号与帖子情况属历史自述，指向Wiki','临高WIKI 大号被封'),
      (762399,11979055,10,[12],'动物保护开篇承接集体婚礼','1636年底 集体婚礼 杜易斌 穿山甲'),
      (762399,11998052,1206,[1212],'追述穿山甲与集体婚礼','穿山甲 集体婚礼')]
    raw={}
    if g:
        assert sha(g.read_bytes())=='8014a9db5fc09b3957b2b0f187effd97bb3b636eb69b5d9b69a5be8d2c758d01'
        with gzip.open(g,'rb')as f:
            for s in f:
                if not re.search(rb'716988|763546|762399',s):continue
                item=json.loads(s)
                if int(item['tid']) in threads:
                    raw.update({(int(item['tid']),int(q['pid'])):q for q in item['posts']})
    who=[['北朝主题','发文号','署名','时间','发言头','非引用行','依据','非引用行SHA256','出处']]
    for tid,pid,i,idx,note,keys in facts:
        ls=threads[tid]
        tm=re.fullmatch('duyiqun0203 于 (.+) 发表了：',ls[i])[1]
        assert all(not ls[j].startswith('>')for j in idx)
        txt='\n'.join(ls[j]for j in idx)
        assert all(t in txt for t in keys.split())
        if g:
            q=raw[tid,pid]
            assert q['post_time']==tm and q['uid']==raw[716988,10515951]['uid']
        who.append([tid,pid,'duyiqun0203',tm,i,'、'.join(map(str,idx)),note,sha(txt),f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/{tid}.md#L{i}-L{max(idx)}'])
    for title,author,num in [('杭州站的新元老','duyiqun12345','4660914019'),('选择性的招揽名人','duyiqun123456','4939351011'),('灭绝濒危动物的引进和保护同人','duyiqun0203','762399')]:
        lines=git(o,O,'data/wikitext/'+title+'.txt').decode().splitlines()
        j=7 if num=='762399'else 10
        assert lines[j-1].split('=')[-1].strip()==author and num in lines[j]
    wk,=[x for x in rows(git(p,P,'sources/cloud/wiki-rights-120.csv')) if x['编号']=='S0724']
    assert wk['贴吧署名']=='duyiqun123456'and wk['贴吧原帖'].endswith('/5114796089')and wk['旧页修订号']=='14756'
    assert 'duyiqun123456' in (v/'cloud/120/S0724/原页/题署与全文.txt').read_text().splitlines()[3]
    catalog={r['编号']:r for r in rows(git(p,P,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in rows(git(p,P,'production/list.csv'))}
    assert jobs['2515']['已生成音频']=='是'and '28P'in jobs['2515']['制作范围']
    root=one(v,'*/*/底稿对照.csv').parent
    prod=[r for r in read(root/'八部制作清单.csv')if r['卷号']=='2515']
    backups=[r for r in read(root/'八部备份核验.csv')if r['书名']=='杭州站的新元老']
    assert [int(r['分集'])for r in prod]==list(range(1,29))
    assert all(r['作者']=='duyiqun12345' for r in prod)
    assert sorted(int(r['集号'])for r in backups)==list(range(1,29))
    assert len({r['底稿SHA256']for r in prod[:27]})==1 and prod[-1]['底稿SHA256']!=prod[0]['底稿SHA256']
    files={z[1]:v/'library'/f for f,z in json.loads((v/'inventory/library.json').read_text()).items()if f.endswith('.txt')and z[2]=='plain'}
    data={}
    for label,r in [('2515第1至27集所据稿',prod[0]),('2515第28集所据稿',prod[-1])]:
        b=files[r['底稿SHA256']].read_bytes()
        assert sha(b)==r['底稿SHA256']
        data[label]=b
    for key,f in [('2811','011/2811/02 整理正文.txt'),('S0724','120/S0724/00 存本.txt'),('2599','011/2599/02 整理正文.txt'),('S0171','021/S0171/02 整理正文.txt')]:
        data[key]=(v/'cloud'/f).read_bytes()
        assert sha(data[key])==catalog[key]['存本SHA256'] and jobs[key]['已生成音频']=='未见'
    anchors=[['范围','行','核对要点','行SHA256','整件SHA256']]
    for key,at,terms in [
        ('2515第1至27集所据稿',1347,'渡渡鸟 象鸟'),('2515第1至27集所据稿',1409,'警察 衙役'),('2515第1至27集所据稿',3257,'集体婚礼 上海 文化广场'),('2515第1至27集所据稿',3313,'集体婚礼 第二次'),
        ('2811',31,'杜轶斌 宋应升'),('S0724',1,'1635年 集体婚礼'),('S0724',3,'杜易斌 原名杜文武 宋应升'),('S0724',187,'南婉儿 动物园'),('S0724',189,'渡渡鸟 象鸟'),('S0724',333,'警察 伪明 三星'),('S0724',487,'广州 集体婚礼 穿山甲 动物园'),
        ('2599',3,'1636年底 集体婚礼 杜易斌 穿山甲'),('2599',99,'集体婚礼 穿山甲'),('2599',103,'渡渡鸟 象鸟'),('2599',257,'1637年的月 渡渡鸟'),('2599',403,'宋应升 动物园'),('S0171',113,'宋应升 动物园')]:
        text=data[key].decode().splitlines()[at-1]
        assert all(w in text for w in terms.replace('三星','***').split()),(key,at)
        anchors.append([key,at,terms,sha(text),sha(data[key])])
    comparisons=[['范围甲','范围乙','甲SHA256','乙SHA256','最长连续归一同文']]
    z={k:norm(b.decode())for k,b in data.items()}
    for x,y in itertools.combinations(data,2):
        val=longest(z[x],z[y])
        comparisons.append([x,y,sha(data[x]),sha(data[y]),val])
    return {'bylines':who,'character':anchors,'overlap-du':comparisons}

if __name__=='__main__':
    for name,rows1 in verify(*map(Path,sys.argv[1:])).items():
        assert list(csv.reader(Path(__file__).with_name(name+'-195.csv').open(encoding='utf-8-sig')))==[list(map(str,r))for r in rows1]
    print('七次发言、五书六件十五组比对通过')
