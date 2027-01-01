"""S0054 离线复验。参数依次为私存、补遗。可传 --candidate 分书目录、--html 存页、--receipt 回执、--older 旧入口回执。"""
import argparse,csv,json,hashlib,re,sys,subprocess,io,unicodedata
from pathlib import Path
if not __debug__: raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
NAME='刘明传123456'
TITLE='髡事志异之《澳洲尸妓》'
K='S0054'
URL='https://lgqmonline.top/thread-18509-1-1.html'
OLDER='https://lgqmonline.top/thread-17335-1-1.html'
ARCHIVE='http://web.archive.org/web/20260617012756/'+URL
PID=532582952
BASE='61a702b7ca786ac82bd4b8dc733af7a13d9739bf'
DIGEST='30634d6efe083b736d1520c4725186e4acfffc336d16f0e783b1721f3f8b130c'
PAGE='dc2f63db6247b7e0f57f2186255d1d5a350d80db8ec7e916b8b6dcd1ccd68c99'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def count(s):return len(''.join(s.split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(p):return parse(p.read_bytes())
def git(p,f):return parse(subprocess.check_output(['git','-C',p,'show',BASE+':'+f]))
def one(l):x,=l;return x
def longest(x,y):
    def shared(n):
        t={x[i:i+n]for i in range(len(x)-n+1)}
        return any(y[i:i+n]in t for i in range(len(y)-n+1))
    a,b=0,min(len(x),len(y))+1
    while b>a+1:
        m=(a+b)//2
        if shared(m):a=m
        else:b=m
    return a
def verify(v,p,d=None,page=None,receipt=None,older=None):
    if d is None:d=v/'cloud/206'/K
    if receipt:
        r=json.loads(receipt.read_text())
        assert r['url']==URL
        z=r['archived_snapshots']['closest']
        assert z['available'] and z['url']==ARCHIVE and z['timestamp']=='20260617012756' and str(z['status'])=='200'
    if older:
        z=json.loads(older.read_text())
        assert z['url']==OLDER and z['archived_snapshots']=={}
    original=read(d/'原件/532582952.csv')
    assert [int(r['原段'])for r in original]==list(range(1,38))
    src=['']+[r['保留原段']for r in original]
    assert [i for i,x in enumerate(src)if i and not x]==list(range(29,37))
    for r in original:
        if r['保留原段']:assert sha(r['保留原段'])==r['原行SHA256']
    replies=[(d/f'附录/{n:03}.txt').read_bytes()for n in (1,2)]
    assert [sha(b)for b in replies]==['cac2acb44d10d42dbc1405190c258de9287dedb856428e9aa4b140f35a17737c','79dcaca3b5b20c7dfaf711455660f553745f955a9c8ca7619933345c60c261b4']
    assert '原创' in replies[0].decode() and '另一个号' in replies[0].decode() and '就这一文' in replies[1].decode()
    annex=read(d/'附录目录.csv')
    assert len(annex)==2
    for r,b,pid in zip(annex,replies,[532587317,532587796]):
        assert r['SHA256']==sha(b) and int(r['非空白字符'])==count(b.decode()) and r['来源']==URL+'#pid'+str(pid)
    if not page:
        assert sha((HERE/'zhiyi-posts-206.csv').read_bytes())=='7c3ce899ad9e0b820e058b73ed03a7b69a0dcb7eb5e9018da34eaf820fa15b5b'
    posts=read(HERE/'zhiyi-posts-206.csv') if not page else []
    if page:
        from lxml import html
        data=page.read_bytes()
        assert sha(data)==PAGE,'原始回放字节已变化，请分存新快照'
        doc=html.fromstring(data.decode())
        assert doc.xpath('string(//*[@id="thread_subject"])')==TITLE
        boxes=[x for x in doc.xpath('//*[@id]') if re.fullmatch(r'post_[0-9]+',x.get('id'))]
        assert len(boxes)==17 and doc.xpath('//span[@class="xi1"]')[1].text_content()=='16'
        assert not doc.xpath('//*[@class="pg"]//a')
        assert '登录' in boxes[0].xpath('string(.//*[contains(@class,"attach_nopermission")])')
        for j,item in enumerate(boxes,1):
            pid=int(item.get('id')[5:])
            who=item.xpath('.//div[@class="authi"]/a[1]')[0]
            author=who.get('href','').endswith('space-uid-3726.html')
            assert author==(who.text_content().strip()==NAME)==(j in (1,11,13))
            date=doc.get_element_by_id(f'authorposton{pid}').text_content().strip().removeprefix('发表于 ')
            msg=doc.get_element_by_id(f'postmessage_{pid}')
            what={1:'作者主帖',11:'作者确认另号重发及配图',13:'作者说明单篇并推荐另作'}.get(j,'其他回复，不入正文')
            posts.append(dict(zip(['存页序','发文号','时间','正文节点HTML行','处理','固定地址'],map(str,[j,pid,date,msg.sourceline,what,URL+'#pid'+str(pid)]))))
            if j==1:
                assert pid==PID and msg.xpath('string(.//i[@class="pstatus"])').strip()=='本帖最后由 刘明传123456 于 2024-6-10 21:42 编辑'
                assert not msg.xpath('.//img|.//a')
                blocks=[e for e in msg.xpath('./br')if (e.tail or '').strip()]
                assert len(blocks)==37
                for i,e in enumerate(blocks,1):
                    assert e.sourceline==(345+i if i<=36 else 383)
                    assert sha(e.tail.strip())==original[i-1]['原行SHA256']
            if j in (11,13):
                assert len(msg.xpath('./div[@class="quote"]'))==1
                reply='\n'.join((e.tail or '').strip() for e in msg.xpath('./br')).strip()+'\n'
                assert reply.encode()==replies[{11:0,13:1}[j]]
    assert len(posts)==17 and len({x['发文号']for x in posts})==17
    assert [posts[j-1]['发文号']for j in (1,11,13)]==[str(PID),'532587317','532587796']
    assert len(src[28])==25 and src[28][19:21]=='有歌' and src[28][21:]=='，词曰：'
    assert src[37].count('携此文')==2 and len(src[37])==61
    assert src[19].endswith('诗曰：') and src[24].endswith('诗曰：')
    keep=src[1:29]+[src[37]]
    assert not any(re.search(r'[*×□█�]|[Xx]{2}|\?\?',x)for x in keep)
    raw='\n\n'.join(keep)+'\n'
    assert sha(raw)=='3752234b4f65e2257b6bfb676fe1b1499eae7851d7e03e3d18d278d402297557' and raw.encode()==(d/'00 存本.txt').read_bytes()
    pieces=['\n\n'.join(src[1:28]+[src[28][:21]+'。'])+'\n',src[37]+'\n']
    full=''.join(pieces)
    assert sha(full)==DIGEST and count(full)==1866 and full.encode()==(d/'02 整理正文.txt').read_bytes()
    manifest=read(d/'目录.csv')
    assert len(manifest)==2
    for i,t in enumerate(pieces,1):
        assert t.encode()==(d/f'分章/{i:03}.txt').read_bytes()
        r=manifest[i-1]
        assert [r[k]for k in ['编号','顺序','起行','止行','非空白字符','SHA256','来源']]==[K,str(i),'1'if i==1 else'56','55'if i==1 else'56',str(count(t)),sha(t),URL+'#pid'+str(PID)]
    loc=[['编号','发文号','原非空段序','前置换行标签HTML行','原段SHA256','选本行','整理行SHA256','处理']]
    for i,r in enumerate(original,1):
        line=2*i-1 if i<29 else 56 if i==37 else 0
        act=('故事' if i<=18 else '第一首题诗' if i<=23 else '第二首题诗' if i<=26 else '叙事评语' if i==27 else '保留前21位，第22至25位收句' if i==28 else '引唱只留位置与指纹' if i<37 else '篇末告示原段全收')
        loc.append([K,PID,i,i+345 if i<37 else 383,r['原行SHA256'],line or '',sha(full.splitlines()[line-1]) if line else '',act])
    jobs={x['编号']:x for x in git(p,'production/list.csv')}
    catalog={x['编号']:x for x in git(p,'sources/cloud/catalog.csv')}
    assert catalog[K]['分类']=='E' and catalog[K]['署名']==NAME and jobs[K]['作品']==TITLE
    assert one(x for x in git(p,'sources/parts.csv')if x['编号']==K)['定位']==OLDER
    names=['澳洲尸妓','澳洲屍妓','澳洲尸伎','髡事志异','髡事誌異','刘明传123456','thread18509','thread17335',DIGEST[:12]]
    def hit(x):
        a=norm(str(x))
        return any(t in a for t in names)
    assert [k for k,r in jobs.items()if hit(r['作品'])]==[K]
    root=v/'records/audio'
    tables={f.name:read(f)for f in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(v.glob('*/*复核/成品排重.csv')))
    tables['旧排除']=read(one(v.glob('*/*十四辑/已制核查.csv')))
    tables['制作候选与排除']=[x for x in read(one(v.glob('*/*复核/制作候选与排除.csv'))) if x['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    audit=[['编号','项目记录或选本','条目数','命中数','最长归一同文','说明']]
    for name,a in sorted(tables.items()):
        matched=[x for x in a if hit(x)]
        assert not matched,name
        audit.append([K,name,len(a),0,'','按题名、异体、作者账号、发文入口及选本指纹'])
    idx=one(v.glob('library/*总集/底稿索引.csv'))
    variant=one(x for x in read(idx.parent/'核对/待核.csv')if x['题名']=='髡事志异——澳洲尸妓')
    assert 'huijiwiki.com' in variant['地址']
    z=norm(full)
    lens=[]
    for r in read(idx):
        if r['卷号']!='2014':continue
        f=idx.parent/r['文件']
        if not f.is_file():continue
        b=f.read_bytes()
        assert sha(b)==r['SHA256']
        lens.append(longest(z,norm(b.decode('utf-8-sig'))))
    assert lens and max(lens)<15
    audit.append([K,'2014《髡事指录》实存分件',len(lens),0,max(lens),'另题，缺目录89不以本篇替补'])
    same=(p/'sources/cloud/text/S0043/manuscript.txt').read_bytes()
    assert sha(same)==catalog['S0043']['存本SHA256']
    size=longest(z,norm(same.decode()))
    assert size<15
    audit.append([K,'S0043 同署推荐作品',1,0,size,'作者另荐，不是本篇续文'])
    posttab=[list(posts[0])]+[list(r.values())for r in posts]
    return {'zhiyi-posts':posttab,'zhiyi-lines':loc,'zhiyi-project':audit}
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ('private','public','--candidate','--html','--receipt','--older'):
        a.add_argument(k,type=Path)
    q=a.parse_args()
    for name,table in verify(q.private,q.public,q.candidate,q.html,q.receipt,q.older).items():
        with (HERE/(name+'-206.csv')).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,row))for row in table]
    print('S0054 两件1866字，37处原段、17个发文号、2则作者回复及项目排重核合')
    if q.html:print('原始归档页面字节及发文节点核合')
