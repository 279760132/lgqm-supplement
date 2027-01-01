"""离线核对第135批灰机目录七个入口及两个旧页的校读位置，不输出引唱。"""
from pathlib import Path
from lxml import html
import re,csv,io,hashlib,sys,json,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).parent
INDEX={'S0638':1252,'S0183':1242,'S0635':1263,'S0585':1307,'S0633':1261,'S0358':1218,'S0601':1017}
REF='44b2cd8908f1a3cf9d10bd6b1caa0885dd3d7221'
PAGES={'S0358':('20752','17240106678954cbaca2e470a3621a913bbe6fd9a6d7ea61eb9068792a35af08'),
       'S0601':('21219','1cd7eba34e3a3d00791aa5be65a630b187e80d676c5c92dad3b38d84961e974a')}
SCOPE={'S0358':[8,12,13,15,37,102,114,115,116,121,133,136],'S0601':[8,17,18,19,20,22,234,236,274,316,349,369,395,413,433,440,445,465,923]}
def sha(v):return hashlib.sha256(v if isinstance(v,bytes)else v.encode()).hexdigest()
def nm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def git(p,rev,f):return subprocess.check_output(['git','-C',p,'show',rev+':'+f])
def parse(k,b):
    rev,sign=PAGES[k]
    assert sha(b)==sign and re.search('"wgRevisionId":([0-9]+)',b.decode())[1]==rev
    e=html.fromstring(b.decode()).get_element_by_id('mw-content-text')
    root=(e.xpath('.//*[@class="mw-parser-output"]')or[e])[0]
    u=['']+root.text_content().splitlines()
    links=[a.get('href').split('/https://')[-1]for a in root.xpath('.//a[@href]')if 'bbs.northdy.com/thread-'in a.get('href')]
    data={'修订':rev,'页SHA256':sign,'北朝链接':links,'行SHA256':{str(i):sha(u[i])for i in SCOPE[k]}}
    if k=='S0601':
        slices=[(236,273),(274,315),(316,348),(349,394),(395,432),(433,464)]
        data['归一章']=[sha(nm(''.join(u[i:j+1])))for i,j in slices]
        data['校勘行']={str(i):u[i]for i in [369,413,440]}
        assert [x.text_content().strip()for x in root.xpath('.//h2')][1:]==['（一）星星之火','（二）点亮神灯','（三）许愿神灯','（番外篇一）【风俗向】那年花开']
        assert not any('你的选择'in a.text_content()for a in root.xpath('.//h2|.//h3'))
        assert '石三”其人' not in ''.join(u[234:465])
    else:
        assert 'panshu'in u[8]and u[133][25:28]=='***'
        data['133前35位SHA256']=sha(u[133][:35])
    return data
def inspect(pub,pri,data):
    old={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,REF,'sources/cloud/queue-136.csv').decode('utf-8-sig')))}
    directory=(pri/'cloud/135/directory.tmp').read_bytes()
    assert sha(directory)=='08b5febc59c7850d09e8dabadba79aaa4d3e38e0b5727728230d7cf938e6cecf'
    rs={int(t[0].text_content().strip()):t for t in html.fromstring(directory.decode()).get_element_by_id('mw-content-text').xpath('.//tr')if len(t)>=10 and t[0].text_content().strip().isdigit()}
    lookup=[]
    for k,i in INDEX.items():
        tr=rs[i];a=tr[1].xpath('.//a[@href]')[0]; url='https://lgqm.huijiwiki.com/wiki/'+a.get('href').split('/wiki/')[-1]
        item=data[k];q=item['查询']
        assert url==q['url']
        targets=[k]if k!='S0601'else['S0738','S0601']
        assert all(old[n]['指定快照待核']=='是'and old[n]['136批末']=='待核'for n in targets)
        if k not in PAGES:
            assert q['archived_snapshots']=={}
            ext=['无可用快照','','','']
        else:
            hit=q['archived_snapshots']['closest']
            assert hit['status']=='200' and hit['available']
            pg=item['核验']
            assert (pg['修订'],pg['页SHA256'])==PAGES[k]
            ext=['取得历史页',pg['修订'],pg['页SHA256'],hit['url'].replace('http://web.archive.org/','https://web.archive.org/')]
        lookup.append(['、'.join(targets),i,a.sourceline,*[tr[j].text_content().strip()for j in [1,2,6,7]],url,*ext])
    def load(k,n):
        b=(pri/'cloud'/n/k/'02 整理正文.txt').read_bytes()
        assert sha(b).startswith(old[k]['版本指纹'])
        return ['']+b.decode().splitlines()
    pg=data['S0358']['核验'];t=load('S0358','081')
    assert any('thread-790612-'in u for u in pg['北朝链接'])
    assert sha(t[211][:35])==pg['133前35位SHA256']and t[211][25:28]=='***'
    flanks=[r for r in csv.DictReader(io.StringIO(git(pub,REF,'sources/cloud/flanks358-087.csv').decode('utf-8-sig')))if r['编号']=='S0358']
    for i,j in [(171,114),(173,116)]:
        row=next(r for r in flanks if r['081现稿行']==str(i))
        assert row['北朝同行SHA256']==pg['行SHA256'][str(j)]
    pg=data['S0601']['核验'];t=load('S0738','079');s=load('S0601','055')
    assert s[151].count('**')==s[473].count('**')==1
    assert any('thread-733303-'in u for u in pg['北朝链接'])
    w={int(k):x for k,x in pg['校勘行'].items()}
    assert t[369]+t[371]==w[413] and w[413][79:81]=='**'
    assert t[425][0]=='“' and t[425][19]=='”' and sha(t[425])==pg['行SHA256']['445']
    assert t[291].replace('清楚残余','清除残余')==w[369]
    assert t[415].replace('放热反映，检测温度，当温度','放热反应，所以检测温度，发现温度')==w[440]
    assert t[415][166:168]=='反应'
    out=[]
    for n,i,a,z,j,txt in [(291,116,'楚','除',369,'同句指清理残余物'),(415,149,'映','应',440,'同段167至168位术语互证')]:
        before=t[n]
        assert before[i-1]==a and w[j][i-1]==z
        after=before[:i-1]+z+before[i:]
        assert after[:i-1]+a+after[i:]==before
        out.append(['S0738',n,i,a,z,j,i,txt,sha(before),sha(after),sha(w[j])])
    match=[]
    for seq,(lo,hi,x,y) in enumerate([(1,65,236,273),(67,119,0,0),(121,193,274,315),(195,249,316,348),(251,333,349,394),(335,401,395,432),(403,461,433,464)],1):
        h=sha(nm(''.join(t[lo:hi+1])))
        who=pg['归一章'][seq-1 if seq==1 else seq-2] if x else ''
        assert (h==who)==(seq in [1,3,4,6])
        match.append(['S0738',seq,lo,hi,x or '',y or '',h,who,'未列该题'if not x else '归一同'if h==who else '有异文'])
    return lookup,out,match
if __name__=='__main__':
    pub,pri,*opts=map(Path,sys.argv[1:])
    root=opts[0]if opts else pri/'cloud/141'
    data=json.loads((root/'recheck-141.json').read_text())
    for items,fn in zip(inspect(pub,pri,data),['recheck-141.csv','trials-141.csv','lamp-141.csv']):
        with (HERE/fn).open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))[1:]==[list(map(str,row))for row in items]
    if len(opts)>1:
        for k in PAGES:
            assert parse(k,(opts[1]/(k+'.tmp')).read_bytes())==data[k]['核验']
    print('7个入口、2页、8个待核号，二部七章、两处试校和引文位置通过。')
