"""核三个旧页入口、首发回执、逐段异同及保留主稿的两处试校。"""
from pathlib import Path
from lxml import html
import subprocess,io,csv,json,sys,hashlib,re,unicodedata
if not __debug__: raise SystemExit('请启用断言')
PUB='fecccd068ff59138e03ae13bf941579d7d0896fc'
PRIV='008c76378be861811e1ebad0e573bb374c84447a'
HERE=Path(__file__).parent
PAGES={987:(17062,'a5ce36f46b8fe31595047e78a4f218958b875f163946aa02cc57de31cc544dc6'),1255:(27748,'90e76b9779fd9c7a8e7712611e8924efffb28a3b11a091675a92970d9bc6f786')}
LI=[33,34,36,37,38,39,40,42,44,46]
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def git(p,r,f):return subprocess.check_output(['git','-C',p,'show',r+':'+f])
def nm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def parse(n,b):
    rev,h=PAGES[n];assert sha(b)==h and int(re.search('"wgRevisionId":([0-9]+)',b.decode())[1])==rev
    e=html.fromstring(b.decode()).get_element_by_id('mw-content-text')
    r=(e.xpath('.//*[@class="mw-parser-output"]')or[e])[0]
    u=['']+r.text_content().splitlines()
    links=[[a.text_content().strip(),a.get('href').split('/web/')[-1].split('/',1)[-1]]for a in r.xpath('.//a[@href]')if re.search('zhihu|thread-',a.get('href'))]
    if n==987:
        assert '版权归' in u[4] and not r.xpath('.//img')
        block={'题署':[u[i]for i in [7,8,9,15,16]],'章段':{str(i):sha(u[i])for i in LI+[48]},'卷首':sha(u[27]+u[28])}
    else:
        assert '版权归'in u[2]and not re.search('尚未书写的未来|危楼瀚海落星辰|低矮的云层',''.join(u))
        block={'题署':[u[i]for i in [3,5,6,15,17]],'标题':[a.text_content().strip()for a in r.xpath('.//h2|.//h3')],'末段':sha(u[1424])}
    return {'修订':rev,'页面SHA256':h,'题链':links,**block}
def verify(p,v,data):
    def read(f):return list(csv.DictReader(io.StringIO(git(p,PUB,f).decode('utf-8-sig'))))
    def idx(f):return {r['编号']:r for r in read('sources/cloud/'+f+'.csv')}
    book,queue=idx('catalog'),idx('queue-143')
    d=(v/'cloud/135/directory.tmp').read_bytes()
    assert sha(d)=='08b5febc59c7850d09e8dabadba79aaa4d3e38e0b5727728230d7cf938e6cecf'
    tb={int(r[0].text_content().strip()):r for r in html.fromstring(d.decode()).get_element_by_id('mw-content-text').xpath('.//tr')if len(r)>=10 and r[0].text_content().strip().isdigit()}
    refs=[];texts={}
    for k,n,j in [('S0768',987,'082'),('S0294',1255,'003'),('S0600',1320,'079')]:
        assert queue[k]['143批末']=='待核' and queue[k]['分类']=='B'
        r=tb[n];a=r[1].xpath('.//a[@href]')[0];q=data[str(n)]['查询']
        assert q['url']=='https://lgqm.huijiwiki.com/wiki/'+a.get('href').split('/wiki/')[-1]
        if n in PAGES:
            hit=q['archived_snapshots']['closest'];pg=data[str(n)]['快照']
            assert hit['status']=='200'and hit['available']and (pg['修订'],pg['页面SHA256'])==PAGES[n]
            ext=[hit['url'].replace('http://web.archive.org','https://web.archive.org'),*PAGES[n]]
        else:
            assert q['archived_snapshots']=={}
            ext=['无可用快照','','']
        refs.append([k,n,a.sourceline,r[1].text_content().strip(),r[2].text_content().strip(),q['url'],*ext])
        b=(v/'cloud'/j/k/'02 整理正文.txt').read_bytes()
        assert sha(b)==book[k]['存本SHA256']
        texts[k]=['']+b.decode().splitlines()
    a=data['987']['快照'];t=texts['S0768']
    assert 'bonex'in a['题署'][1]and 'ziming zhang'in a['题署'][2] and a['题署'][3].startswith('完结')
    assert 'thread-722747-'in a['题链'][0][1]and a['题链'][1]==[book['S0768']['作品'],'https://zhuanlan.zhihu.com/p/30121799']
    assert data['首发']=={'url':a['题链'][1][1],'archived_snapshots':{}}
    refs.append(['S0768','','',a['题链'][1][0],'ziming zhang',a['题链'][1][1],'无可用快照','',''])
    out=[]
    for i,j in zip(range(3,22,2),LI):
        assert sha(t[i])==a['章段'][str(j)]
        out.append(['S0768',i,j,sha(t[i]),'第80位注号'if i==17 else '103至106与110至115位仍星'if i==21 else '逐字同'])
    assert t[17][79]=='*'and t[21][102:106]=='****'and t[21][109:115]=='******'
    d=v/'cloud/082/S0768/附录'
    assert sha((d/'001.txt').read_text().strip()[2:])==a['卷首']
    s=(d/'002.txt').read_text().strip();assert s[0]=='*'and sha('××'+s[1:])==a['章段']['48']
    assert '知乎'in(d/'004.txt').read_text()
    assert 'bonex / ziming zhang'==book['2043']['署名']
    inv={x[1]:v/'library'/name for name,x in json.loads((v/'inventory/library.json').read_text()).items()if name.endswith('.txt')and x[2]=='plain'}
    hits=[];n=0
    for k,r in book.items():
        if not re.search(r'bonex\b|ziming zhang',r['署名'],re.I)or k=='S0768':continue
        n+=1;h=r['存本SHA256']
        f=inv.get(h)or next(x for x in (v/'cloud').glob('*/'+k+'/*.txt')if sha(x.read_bytes())==h)
        assert sha(f.read_bytes())==h
        for i,s in enumerate(f.read_text().splitlines(),1):
            if '管天'in s and '管地'in s:hits.append((k,i))
    assert n==16 and hits==[('2424',45)]
    rx=re.compile('zimingzhang|bonex|新生活居民区生活污染物集中处理场|刘市长广州建设成果展|30121799|722747|bfec6e03ed8f|s0768')
    for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
        assert not rx.search(nm(git(v,PRIV,'records/audio/'+f).decode('utf-8-sig')))
    page=data['1255']['快照'];t=texts['S0294']
    assert len(page['标题'])==22 and page['标题'][-1]=='5：仰望灯塔的人偶（其二）'
    assert '红白小菌子'in page['题署'][1] and 'Volvacea'in page['题署'][2]
    assert 'thread-4190-'in page['题链'][1][1]and '1142734653831168000'in page['题链'][2][1]
    y=idx('pending-positions-066')['S0294']
    f=next(v.glob('library/*总集/原卷与补遗/2007 */正文/0029 *.txt'))
    assert sha(f.read_bytes())==y['对照SHA256']
    z=nm(f.read_text().splitlines()[62])
    assert nm(t[185]).replace('薇山','霜月').replace('轰炸','准备')==z and t[251][56:58]=='**'
    t=texts['S0600'];b=(v/'cloud/019/S0605/02 整理正文.txt').read_bytes()
    assert sha(b)==book['S0605']['存本SHA256'] and book['S0605']['作品']==refs[2][3]
    terms=['69学社','六九学社','93学社','96学社']
    assert [''.join(t).count(x)for x in terms]==[30,1,19,6]
    assert [b.decode().count(x)for x in terms]==[0,0,0,52]
    assert [i for i,l in enumerate(t)for word in re.finditer(r'\*\*',l)]==[77,77,99,101,103,121,131,149]
    trials=[]
    for k,part,line,pos,s in [('S0294',3,81,65,'了'),('S0600',27,1,81,'架势')]:
        if k=='S0294':
            row=next(x for x in read('sources/cloud/chapters-003.csv')if x['编号']==k and x['原序位']==str(part))
            url,h=row['固定来源'],row['SHA256']
        else:
            row=next(x for x in read('sources/cloud/punct-parts-079.csv')if x['编号']==k and x['序号']==str(part))
            url,h=row['来源'],row['原分件或原段SHA256']
        src,=v.glob('library/*/分书/'+k+f' */分件/{part:03} *.txt')
        old=texts[k][267]
        assert sha(src.read_bytes())==h and old==src.read_text().splitlines()[line-1]
        i=pos-1;assert old[i-len(s):i+len(s)]==s*2
        new=old[:i]+old[i+len(s):];assert new[:i]+s+new[i:]==old
        trials.append([k,url,part,line,267,pos,s*2,s,h,sha(old),sha(new)])
    return refs,out,trials
if __name__=='__main__':
    p,v,*opts=map(Path,sys.argv[1:])
    loc=opts[0]if opts else v/'cloud/146'
    d=json.loads((loc/'variants-146.json').read_text())
    if len(opts)>1:
        for n in PAGES:assert parse(n,(opts[1]/f'idx{n}.tmp').read_bytes())==d[str(n)]['快照']
    for rs,fn in zip(verify(p,v,d),['variants','bonex','trialwords']):
        with (HERE/(fn+'-146.csv')).open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))[1:]==[list(map(str,r))for r in rs]
    print('三项四址、两页、十段、同署16稿、项目六表和投稿记录、两处原件与可逆试校通过。')
