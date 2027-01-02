"""2599 人名与先岛外传线索。补遗库 私存根 [北朝库 [回放文件 [原帖压缩档]]]。"""
import unicodedata,csv,sys,io,re,gzip,hashlib,json,html,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('需要开启断言')
BASE='736967cebb75580498ff1748cf36c70b68cee5a0'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='2599'
T='2621'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def git(d,ref,f):return subprocess.check_output(['git','-C',str(d),'show',ref+':'+f])
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def rawcheck(f,dates):
    assert sha(f.read_bytes())=='8014a9db5fc09b3957b2b0f187effd97bb3b636eb69b5d9b69a5be8d2c758d01'
    found=set();count=0;verified=set()
    with gzip.open(f,'rb')as stream:
        for line in stream:
            if b'72451'not in line and b'12008010'not in line:continue
            obj=json.loads(line)
            for r in obj['posts']:
                pid=int(r['pid']);uid=int(r['uid'])
                if pid in dates:
                    tid,time=dates[pid]
                    assert int(obj['tid'])==tid and r['post_time']==time and uid==(105526 if tid==762399 else 72451)
                    verified.add(pid)
                if uid!=72451:continue
                count+=1
                text=html.unescape(re.sub('<[^>]+>','',r['content'] or ''))
                if re.search('先岛|先島|嘟嘟鸟|渡渡|渡鸟|毛里求斯|赵岩昊',text):found.add(pid)
    assert count==436 and found==set(dates)-{12008010}and verified==set(dates)
def build(p,v,n=None,snap=None,archive=None):
    def tab(a):return parse(git(p,BASE,a+'.csv'))
    def cloud(a):return [x for x in tab('sources/cloud/'+a)if x['编号']==K]
    jobs={r['编号']:r for r in tab('production/list')}
    c,=cloud('catalog')
    assert c['分类']=='B'and c['署名']=='duyiqun0203'and jobs[K]['可开始制作']=='待核'and jobs[T]['制作范围']=='全书 34P'
    for col in ('已生成音频','已制成视频','已上传B站'):assert jobs[K][col]=='未见'and jobs[T][col]=='是'
    r=v/'records/audio'
    checks=[f for f in r.glob('*')if f.suffix in ('.csv','.json')]
    assert len(checks)==7
    for f in checks:
        text=f.read_text(encoding='utf-8-sig')
        assert not any(w in text for w in ('灭绝濒危动物','duyiqun0203','762399',jobs[K]['版本指纹'],'先岛','渡渡鸟'))
    eps=[z for z in parse((r/'八部制作清单.csv').read_bytes())if z['卷号']==T]
    assert [int(e['分集'])for e in eps]==list(range(1,35))and all(e['作者']=='赵学浩'and e['书名']=='琉球之风'for e in eps)
    d=v/'cloud/011'/K;b=(d/'02 整理正文.txt').read_bytes()
    assert sha(b)==c['存本SHA256'] and sha(b)[:12]==jobs[K]['版本指纹']=='bbb792073cb1'
    pieces=[q.read_bytes()for q in sorted((d/'分章').glob('*.txt'))]
    ch=cloud('chapters-011')
    assert [sha(x)for x in pieces]==[e['整理SHA256']for e in ch] and len(pieces)==11 and b'\n'.join(pieces)==b
    s=b.decode().splitlines()[174]
    assert b.decode().count('赵岩昊')==1 and '赵彦昊'not in b.decode()
    assert s[47:50]=='赵岩昊'and pieces[3].decode().splitlines()[2]==s
    assert b.decode().splitlines()[256][179:186]=='1637年的月'
    old=(d/'来源/旧Wiki.txt').read_bytes()
    assert sha(old)==next(z['SHA256']for z in cloud('witnesses-011')if z['文件']=='旧页')
    assert old.decode().splitlines()[190]==s
    post=(d/'北朝分帖/008.txt').read_bytes()
    assert sha(post)==cloud('posts-011')[7]['去编辑提示后SHA256']and post.decode().splitlines()[0]==s
    q=tab('sources/cloud/zoo-posts-379')[7]
    assert q['发文号']=='12008010'and q['选本起行']=='175'
    inv,=v.glob('library/*总集/底稿索引.csv')
    e,=[r for r in parse(inv.read_bytes())if r['卷号']==T and r['分类']=='历史底稿']
    y=(inv.parent/e['文件']).read_bytes()
    assert sha(y)==e['SHA256'] and e['作者']=='赵学浩'
    first=y.decode().splitlines()[20]
    assert y.decode().count('赵彦昊')==571 and '赵岩昊'not in y.decode()
    assert first[21:24]=='赵彦昊' and first[42:45]=='渡渡鸟'
    addr,=cloud('wayback-121')
    assert addr['修订号']=='20187'
    trial=b.replace('赵岩昊'.encode(),'赵彦昊'.encode(),1)
    assert trial.replace('赵彦昊'.encode(),'赵岩昊'.encode(),1)==b
    pro,=v.glob('library/*续校/*/2621 */02 正文.txt')
    z=pro.read_bytes()
    assert sha(z)==eps[1]['底稿SHA256'] and eps[1]['分集名']=='第一章 琉球之风'
    assert z.decode().splitlines()[12]==first
    def norm(x):return ''.join(c for c in unicodedata.normalize('NFKC',x.decode())if c.isalnum()).casefold()
    def common(x,y,size):
        grams={x[i:i+size]for i in range(len(x)-size+1)}
        return any(y[i:i+size]in grams for i in range(len(y)-size+1))
    for x in (b,trial):
        assert common(norm(x),norm(z),9) and not common(norm(x),norm(z),10)
    test=[['编号','选本行','起位','旧页行','北朝行','回放HTML行','讨论区编号','讨论HTML行','原字','试校','原行SHA256','试校行SHA256','试校第四件SHA256','试校全稿SHA256','存页']]
    test.append([K,175,48,191,1364,554,537,789,'赵岩昊','赵彦昊',sha(s),sha(trial.splitlines()[174]),sha(pieces[3].replace('赵岩昊'.encode(),'赵彦昊'.encode(),1)),sha(trial),addr['历史地址']+'#comment-537'])
    events=[
      (647222,8448886,'2016-5-24 23:08:25',10,30,'赵彦昊','首帖将姓名与引进渡渡鸟提案直接相连'),
      (647222,8473873,'2016-5-30 22:16:33',348,350,'渡渡鸟','作者表示将来想写'),
      (647222,10379064,'2017-8-6 16:44:55',4626,4640,'先岛考察','计划写返程外传，另提琉球风暴'),
      (647222,10623620,'2017-9-24 21:40:50',5906,5912,'先岛群岛考察','琉球之风完结后再提计划'),
      (720794,10651618,'2017-9-30 20:57:50',168,176,'先岛的同人才写了一点','先岛已动笔，另有渡渡鸟题材构思，未附正文'),
      (720794,10653433,'2017-10-1 14:56:48',228,236,'渡渡鸟','饮食话题回应，未成篇'),
      (720794,10656107,'2017-10-2 12:22:53',264,272,'渡渡鸟','类别话题回应，未成篇'),
      (762399,12008010,'2018-7-19 09:25:32',1360,1364,'赵岩昊','2599北朝第八帖，原字与旧页相同')]
    table=[['帖号','发文号','署名','发表','署名行','原行','核读','来源']]
    if n:
        docs={tid:['']+git(n,N,'content/beichao/'+str(tid)+'.md').decode().splitlines()for tid in {e[0]for e in events}}
        assert docs[762399][1364].strip()==s and docs[647222][30]==first
        assert '赵彦昊'in docs[647222][22] and '渡渡鸟'in docs[720794][176]
    for tid,pid,time,start,i,w,note in events:
        by='赵学浩'if tid!=762399 else 'duyiqun0203'
        if n:
            assert docs[tid][start].startswith(by+' 于 '+time)
            assert w in docs[tid][i]
        table.append([tid,pid,by,time,start,i,note,f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/{tid}.md#L{start}-L{i}'])
    if snap:
        from lxml import html as dom
        raw=snap.read_bytes();assert sha(raw)==addr['页面SHA256']
        doc=dom.fromstring(raw.decode())
        assert s in raw.decode().splitlines()[553]
        e,=doc.xpath('//*[@id="comment-537"]')
        assert e.sourceline==775 and e.xpath('.//a[@title="赵学浩"]')
        msg=e.xpath('.//div[contains(@class,"f-message")]')[0].text_content()
        assert '赵彦昊' in msg and '不是赵岩昊'in msg and '渡渡鸟'in msg
        assert '不是赵岩昊'in raw.decode().splitlines()[788]
    if archive:rawcheck(archive,{pid:(tid,time)for tid,pid,time,*rest in events})
    return {'islands-396':table,'islands-trial-396':test}
if __name__=='__main__':
    assert 3<=len(sys.argv)<=6
    for key,data in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(key+'.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in data]
    print('2599 十一件、2621 三十四集记录、单处回退核合。另验原件数',len(sys.argv)-3)
