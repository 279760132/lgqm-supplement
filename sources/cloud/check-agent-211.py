"""S0060 离线复核。批目录为分书目录的上一级，可再传存页目录和私存根目录。"""
import csv,hashlib,io,json,re,sys,unicodedata
from pathlib import Path
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
K='S0060'
NAME='城管中的城管'
TITLE='临高生产力高度发展后杀手和他的女情报员的孽缘'
SUBJECT='AI刘备，'+TITLE
URL='https://lgqmonline.top/thread-22112-1-1.html'
ARCHIVE='https://web.archive.org/web/20260519032045/'+URL
PAGE='ea2a97ec3f9c271b1682f4019a83ed59eb08285882513003df58ae7359338bd1'
TEXT='a6d098c926ce436f77d946e23bac088b1e39d32958b1bff6fabbec8be4c2e015'
IDS={1:532652350,5:532652429,7:532652438,9:532652918,11:532652974}
REF={5:532652421,7:532652433,9:532652771,11:532652964}
DATES=['2026-4-29 11:44:24','2026-4-30 12:36:35','2026-4-30 14:42:48','2026-5-6 20:16:55','2026-5-7 14:55:33']
LABEL=['原题与主帖编辑时间','人物分工与影片角色参照','讨论回复','完篇说明及条件性构想','短篇讨论']
HEAD=['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']
POST=['编号','存页序','发文号','作者UID','发文时间','回应发文号','去引述后非空行','脱敏节点SHA256','原段SHA256','原段非空白字符','用途','主帖选本SHA256','原址','存页','整页SHA256']
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def cp(b):return len(''.join(b.decode().split()))
def pack(a):return ('\n'.join(a)+'\n').encode()
def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.reader(f))
def one(xs):x,=xs;return x
def clean(x):
    for y in x.xpath('.//div[@class="quote"]'):y.drop_tree()
    for y in x.iter():
        assert y.tag in ['td','br','font','i']
        y.attrib.clear()
    return html.tostring(x,encoding='utf-8',with_tail=False)
def lines(b):
    x=html.fromstring(b.decode())
    assert clean(x)==b
    for y in x.iter():
        if y.tag in ('br','i'):y.tail='\n'+(y.tail or '')
    return [s.strip()for s in x.text_content().splitlines()if s.strip()]
def nodes(path):
    b=path.read_bytes()
    assert sha(b)==PAGE
    p=html.fromstring(b.decode())
    assert p.xpath('//*[@id="thread_subject"]/text()')==[SUBJECT]
    assert p.xpath('//span[@class="xi1"]/text()')[1]=='11'
    posts=p.xpath('//*[starts-with(@id,"postmessage_")]')
    assert len(posts)==12 and not p.xpath('//a[@class="nxt"]')
    out={}
    for i,x in enumerate(posts,1):
        d=x.xpath('ancestor::div[starts-with(@id,"post_")]')[-1]
        a=d.xpath('.//div[contains(@class,"authi")]/a[contains(@class,"xw1")]')
        if not a or a[0].text!=NAME:continue
        assert one(a).get('href')=='space-uid-17543.html' and x.get('id')=='postmessage_'+str(IDS[i])
        assert one(d.xpath('.//em[starts-with(@id,"authorposton")]/text()'))=='发表于 '+DATES[len(out)]
        quotes=x.xpath('.//div[@class="quote"]//blockquote//a/@href')
        if i==1:assert not quotes
        else:assert one(quotes).endswith('&pid='+str(REF[i])+'&ptid=22112')
        out[i]=clean(x)
    assert list(out)==list(IDS)
    return out
def assemble(data):
    files={};ch=[];ax=[];posts=[];raw=[]
    for j,(i,pid)in enumerate(IDS.items()):
        node=data[i];a=lines(node);original=pack(a);raw.append(original)
        files[f'原帖/{pid}.html']=node
        url=URL+'#pid'+str(pid);arc=ARCHIVE+'#pid'+str(pid)
        if i==1:
            assert a[0]=='本帖最后由 城管中的城管 于 2026-5-15 22:01 编辑'
            assert len(a)==24 and len(set(a))==24
            main=pack(a[1:]);assert sha(main)==TEXT and cp(main)==1579
            assert not re.search(r'[*＊■□�]',main.decode())
            for x in a[1:]:
                for o,c in ('“”','‘’'):assert x.count(o)==x.count(c)
            files['02 整理正文.txt']=files['分章/001.txt']=main
            ch.append([K,1,TITLE,1,len(a)-1,cp(main),TEXT,arc])
            appendix=pack([SUBJECT,a[0]])
        else:
            if i==9:
                assert len(a)==5 and a[0].endswith('2026-5-6 20:31 编辑')
                assert '没有下一章' in a[1] and '完整短篇' in a[1]
                assert a[2].startswith('如果') and 'AI' in a[2] and '临高宇宙' in a[2]
            if i==5:assert '《堕落天使》' in a[0]
            appendix=original
        files[f'附录/{j+1:03}.txt']=appendix
        ax.append([K,j+1,LABEL[j],cp(appendix),sha(appendix),arc])
        posts.append([K,i,pid,17543,DATES[j],REF.get(i,''),len(a),sha(node),sha(original),cp(original),'正文及编辑提示'if not j else LABEL[j],TEXT if not j else '',url,arc,PAGE])
    files['00 存本.txt']=b''.join(raw)
    return files,ch,ax,posts
def build(path):return assemble(nodes(path))
def project(v):
    def rows(p):
        with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
    norm=lambda s:re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
    keys=['杀手和他的女情报员','殺手和他的女情報員','女情报员的孽缘','女情報員的孽緣','城管中的城管','thread22112','pid532652350',TEXT[:12]]
    d=v/'records/audio'
    tables={f.name:rows(f)for f in d.glob('*.csv')}
    tables['投稿记录']=json.loads((d/'投稿记录.json').read_text())
    tables['成品排重']=rows(one(v.glob('*/*复核/成品排重.csv')))
    tables['旧排除']=rows(one(v.glob('*/*十四辑/已制核查.csv')))
    tables['制作候选与排除']=[r for r in rows(one(v.glob('*/*复核/制作候选与排除.csv')))if r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    out=[['编号','项目记录','条目数','候选命中']]
    for name,rs in sorted(tables.items()):
        hit=[s for s in map(lambda r:norm(str(r)),rs) if any(k in s for k in keys)]
        assert not hit,name
        out.append([K,name,len(rs),len(hit)])
    return out
def same(p,rows):assert read(p)==[[str(t)for t in r]for r in rows],p.name
def check(batch,snap=None,v=None):
    d=batch/K
    data={i:(d/f'原帖/{pid}.html').read_bytes()for i,pid in IDS.items()}
    if snap:
        assert nodes(snap/(K+'.tmp'))==data
        receipt=json.loads((snap/(K+'.json')).read_text())
        z=receipt['archived_snapshots']['closest']
        assert receipt['url']==URL and z['available']and str(z['status'])=='200'
        assert z['url'].replace('http://web.archive.org/','https://web.archive.org/')==ARCHIVE and z['timestamp']=='20260519032045'
    files,ch,ax,posts=assemble(data)
    for name,b in files.items():assert (d/name).read_bytes()==b,name
    same(d/'目录.csv',[HEAD]+ch)
    same(d/'附录目录.csv',[HEAD[:3]+HEAD[5:]]+ax)
    same(HERE/'agent-posts-211.csv',[POST]+posts)
    if v:same(HERE/'agent-project-211.csv',project(v))
    print('S0060 已验5个作者节点、主帖23段与5件附录'+('，存页和回执已核'if snap else '')+('，成品记录已核'if v else ''))
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
