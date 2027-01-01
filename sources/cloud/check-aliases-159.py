"""离线核对第158批后的原始线索、异题目录和六件新收稿。"""
from pathlib import Path
import hashlib,io,csv,subprocess,sys,re
from lxml import html
if not __debug__:raise SystemExit('请启用断言')
BASE='94a80e4b1f5f0851976d68510df19b4484354e0d'
ORG='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def git(p,h,f):return subprocess.check_output(['git','-C',p,'show',h+':'+f]).decode('utf-8-sig')
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
cases=[
('S0073',1248,'正题加副题','核2749首楼及唱片公司线，不能凭目录字数认定正文'),
('S0465',1245,'正题加副题','核5875与2153旧址3097的章节、附图及第13、20至22节'),
('S0556',1254,'同署同系列，子题待定位','核3273和目录中是否实收儋州万人坑'),
('S0571',1363,'同署同地区，可能另作','核6400首尾、人物与时间线，保留1359和S0725的区别'),
('S0587',1396,'同署，题含续字','比5340和大龄剩男剩女篇的起止，另辨2789异署本'),
('S0203',1378,'同署近题，官坛标AI创作或辅助','比20163和已制1041所指5220，分清工厂名称、原稿与改写'),
('S0581',1348,'原线索已列全称，122无快照','核2719正文，保留内参名'),
('S0633',1261,'已收外传对照，141无快照','仅核2562现稿第29、127行，不代替S0255主线')]
def verify(p,v,o):
    def rows(f):return list(csv.DictReader(io.StringIO(git(p,BASE,'sources/'+f+'.csv'))))
    def tab(f):return {x['编号']:x for x in rows('cloud/'+f)}
    cat=tab('catalog')
    allkeys=set(tab('coverage'))
    leads={k for k in allkeys if cat[k]['分类']in ('E','H')and not cat[k]['存本SHA256']}
    assert len(allkeys)==506 and len(leads)==492
    links=rows('links')
    assert len([z for z in links if z['编号']in leads])==515
    assert {z['编号']for z in links if z['编号']in leads}==leads
    a=(v/'cloud/135/directory.tmp').read_bytes()
    assert sha(a)=='08b5febc59c7850d09e8dabadba79aaa4d3e38e0b5727728230d7cf938e6cecf' and b'"wgRevisionId":32087'in a
    tr={int(r[0].text_content().strip()):r for r in html.fromstring(a.decode()).get_element_by_id('mw-content-text').xpath('.//tr')if len(r)>=10 and r[0].text_content().strip().isdigit()}
    assert set(tr)==set(range(1442))
    result=[['编号','官坛题名','官坛账号','官坛入口','links行','灰机序','修订32087源行','目录题名','目录署名','主题','起更','末更','目录状态','目录千字','旧页入口','关系待核','下一步','目录题名行SHA256']]
    for k,i,note,action in cases:
        c=cat[k]
        assert k in leads if k!='S0633'else c['分类']=='B'
        (line,x),=[(n,s)for n,s in enumerate(links,2)if s['编号']==k and s['来源组']=='论坛']
        t=[u.text_content().strip()for u in tr[i]]
        link,=tr[i][1].xpath('.//a[@href]')
        url=link.get('href').split('/web/20221203213306/')[1]
        assert c['署名']==x['署名或账号']==t[2] and c['来源'].split('#')[0]==x['入口']
        assert link.text_content().strip()==t[1] and url.startswith('https://lgqm.huijiwiki.com/wiki/')
        assert x['原题']==c['作品']
        if k=='S0203':assert 'AI 创作或辅助'in x['依据']
        if k=='S0581':
            r=tab('wayback-leads-122')[k]
            assert r['查询网址']==url and not r['历史快照']
        if k=='S0633':
            r=tab('recheck-141')[k]
            assert r['原址']==url and not r['历史页']
        if k=='S0571':assert tab('directory-135')[k]['目录序号']=='1359'
        result.append([k,x['原题'],x['署名或账号'],x['入口'],line,i,link.sourceline,*t[1:4],*t[5:8],t[9],url,note,action,sha(a.decode().splitlines()[link.sourceline-1])])
    a=git(o,ORG,'content/1041/_index.md').splitlines()
    b=git(o,ORG,'content/1041/0006.md').splitlines()
    assert '镭射'in a[3]and 'thread-5220-'in a[8] and '前身'in b[7]and '临高动力机械总厂'in b[7]
    a=git(o,WIKI,'data/wikitext/从矢车菊到郁金香——澳宋迫击炮小传.txt').splitlines()
    assert 'opteron'in a[14]and'thread-3097-'in a[15]and cat['2153']['分类']=='C'
    assert 'thread-4224-'in cat['S0607']['来源']and cat['S0607']['署名']=='gwg5201314'
    assert '赓少'==cat['N0005-01']['署名']and '31509393'in cat['N0005-01']['复核说明']
    posted={k:r['原发号']for k,r in tab('witness-153').items()}
    posted['N0005-01']='31509393'
    posted['S0908']=tab('witness-156')['S0908']['原发号']
    assert len(posted)==6 and posted['S0908']=='5090762247'
    comp=[['编号','作品','署名','原发平台','原发号','存本SHA256','492条同平台原发号命中数','同号线索']]
    for k,number in posted.items():
        site='tieba.baidu.com'if k.startswith('S0907-')or k=='S0908'else'zhuanlan.zhihu.com'
        if k.startswith('S09'):
            batch='156'if k=='S0908'else'153'
            raw=(v/'cloud'/batch/k/'原页.json').read_bytes()
            assert sha(raw)==tab('witness-'+batch)[k]['归档SHA256']
            assert 'https://'+site+'/p/'+number in raw.decode()
        else:
            assert 'https://'+site+'/p/'+number in git(p,BASE,'sources/cloud/dream-155.md')
        same={z['编号']for z in links if z['编号']in leads and re.search(re.escape(site+'/p/'+number)+r'(?!\d)',z['入口'])}
        c=cat[k]
        assert c['存本SHA256']and not same
        comp.append([k,c['作品'],c['署名'],site,number,c['存本SHA256'],len(same),'、'.join(sorted(same))])
    return {'aliases':result,'post-audit':comp}
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('参数依次为公开库 私存根 原始书库')
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        fn=Path(__file__).with_name(name+'-159.csv')
        assert [list(map(str,r))for r in table]==list(csv.reader(fn.open(encoding='utf-8-sig'))),name
        print(name,len(table)-1)
