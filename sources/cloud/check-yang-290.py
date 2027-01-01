"""python3 check-yang-290.py 私存根 补遗根 原书库根 [yang-290.json]，只读离线。"""
import csv,datetime,hashlib,io,json,re,subprocess,sys
from pathlib import Path

BASE='5bb649fcb24c7d4559c0d876a1b256a20b9ceb81'
ORIG='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
Z='https://zhuanlan.zhihu.com/'
U='https://www.zhihu.com/people/yang-jing-bo-61'
T='澳宋外传——顺天人在广州（合集）'

def hs(x):
    return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()

def at(repo,commit,path):
    return subprocess.check_output(['git','-C',str(repo),'show',commit+':'+path]).decode('utf-8-sig')

def verify(v,p,o,receipt=None):
    if not __debug__:raise SystemExit('请启用断言')
    buf=(receipt or v/'cloud/290/yang-290.json').read_bytes()
    assert hs(buf)=='488c5281bdb03e18b6e17038a1dc3b5f75e5aaafd4835042c221f9755dd4e858'
    d=json.loads(buf)
    jobs={r['编号']:r for r in csv.DictReader(io.StringIO(at(p,BASE,'production/list.csv')))}
    assert jobs['2575']['可开始制作']=='待核'
    assert all(jobs[k]['可开始制作']=='是'for k in ('2573','2577','2586'))
    assert all(jobs[k][x]=='未见'for k in ('2573','2575')for x in ['已生成音频','已制成视频','已上传B站'])
    raw={}
    for k,seq in [('2573','044'),('2575','029')]:
        w=at(o,ORIG,'data/wikitext/'+jobs[k]['作品']+'.txt').splitlines()
        assert '杨静波'in w[15]
        raw[k]=['']+w
        b=(v/'cloud'/seq/k/'02 整理正文.txt').read_bytes()
        assert hs(b)[:12]==jobs[k]['版本指纹']
        if k=='2573':s=['']+b.decode().splitlines()
        else:t=['']+b.decode().splitlines()
    w=raw['2573']
    assert d[0]['article']['title'] in w[18] and Z+'p/38211735'in w[18]
    assert w[203]=='==第三章 做戏==' and w[322]=='==第四章 回忆=='
    assert w[272]==s[193] and s[193].endswith('（真实情况见：'+T+'）')
    assert 'href='not in w[272]and '34144475'not in w[272]
    assert d[0]['anchor']==f'<a href="{Z}p/34144475" class="internal">{T}</a>'
    assert d[0]['archiveAnchor']==d[0]['anchor'].replace(Z,'https://web.archive.org/web/20200806163538/'+Z)
    assert d[0]['column']=='幻想国'and d[0]['columnUrl']==Z+'c_170223101'
    ids=re.findall('zhuanlan.zhihu.com/p/([0-9]+)','\n'.join(raw['2575'][17:27]))
    assert len(set(ids))==10 and '34144475'not in ids and ids[7:9]==['29856574','29914533']
    assert t[733]=='第八章 暗涌' and t[803]=='第十章 春忙'and not any(l.startswith('第九章')for l in t)
    assert d[3]['postsUrl']==U+'/posts'and d[4]['pages']==list('1234')
    urls=[Z+'p/38211735',Z+'p/34144475',Z+'c_170223101',U,U+'/posts']+[U+'/posts?page='+n for n in '234']+[U+'/posts']
    assert [r['receipt']['url']for r in d]==urls
    assert d[-1]['receipt']['timestamp']=='20180615'
    assert d[-1]['receipt']['archived_snapshots']==d[4]['receipt']['archived_snapshots']
    look=[['序号','查档对象','目标原址','指定日期','回执快照时间','存页链接','本次实取页面SHA256','规范回执SHA256']]
    labels=['同署第二、三章','回引合集','专栏','作者页','文章目录','页码2查询','页码3查询','页码4查询','早期目录查询']
    for i,a in enumerate(d):
        r=a['receipt']
        c=r['archived_snapshots'].get('closest')
        assert bool(c)==(i in [0,3,4,8])
        if c:
            assert c['available'] and c['status']=='200' and c['url'].endswith(r['url'])
        look.append([i+1,labels[i],r['url'],r.get('timestamp',''),c['timestamp']if c else '未返回',c['url'].replace('http://web.archive','https://web.archive')if c else '',a.get('snapshotSHA256',''),hs(json.dumps(r,sort_keys=True,separators=(',',':')))])
    pairs=[['编号','044行','来源标签','标签内序','核对结果','原页文字SHA256','选本行SHA256']]
    assert len(d[0]['lineProof'])==67
    for i,(tag,idx,digest)in enumerate(d[0]['lineProof']):
        n=99+2*i
        l=s[n].strip()
        a='"'+l[1:] if n==113 else l
        assert hs(a)==digest
        if n==113:assert l[0]=='“'
        if n==193:assert tag=='p'and idx==59
        if 149<=n<=165:assert tag=='blockquote'and idx==(n-147)//2
        else:assert tag=='p'
        pairs.append(['2573',n,tag,idx,'首位半角双引号，选本为中文开引'if n==113 else '同字',digest,hs(l)])
    assert len(''.join(l.strip()for l in s[99:232]))==3304
    catalog=[['回执序号','文章号','题名','存页署名','旧号对照','文章原址','创建时间UTC','站内转载字段','原文节点含标签字符','原文节点SHA256']]
    items=[d[0]['article']]+d[4]['articles']
    assert [r['id']for r in items]==[38211735,38474071,38474288,43839157,49880727,82342928,82365944,82579736,88363102,116885668,146763384]
    for i,a in enumerate(items):
        assert a['displayName']=='潘建龙' and a['copyrightPermission']=='need_review'
        k=['2573','2573','2573','2577','','2586','2586','2586','','',''][i]
        if k:assert jobs[k]['作品']in a['title']
        utc=datetime.datetime.fromtimestamp(a['created'],datetime.timezone.utc).isoformat()
        catalog.append([1 if not i else 5,a['id'],a['title'],a['displayName'],k,Z+'p/'+str(a['id']),utc,a['copyrightPermission'],a['chars'],a['nodeSHA256']])
    return {'yang-archive-290.csv':look,'yang-lines-290.csv':pairs,'yang-articles-290.csv':catalog}

if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
    print('2575新回引、2573第2及3章67行、9次回执与11个文章节点通过。')
