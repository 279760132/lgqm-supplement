"""第124批离线核验两位阿贵的史料和另五页的双星位置。"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import unquote

if not __debug__:
    raise SystemExit('请打开断言')
HERE=Path(__file__).resolve().parent
REF='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PROD='f69b20bccbc73d7c3b8bc80e777605636ef9942d'
KEYS=('2804','2804-02','2846')
MORE=('2889','2818','2324','2665','2318')
IMG='e90d2da6575156cbeeb0b08985a2533e9400137c94cc98e72d9a9f05636daae0'
TARGETS={'2804':[2,11,91,92,97,130,136,138,139,158],'2804-02':[2,10,18,26],'2846':[4,16,24,30,37,38,43]}
AGAINST={'2804':'a060008e666ea55f441bd476c377517a8ff8730fe1d318255726a9396faeff32',
         '2846':'cf3fbda194a8577ada1158575bd2dc78e0df8d8835a15ad1d5b928c46ea68122'}


def sha(s):
    return hashlib.sha256(s if isinstance(s,bytes)else s.encode()).hexdigest()


def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())


def wiki_title(d):
    assert d['回执']['url'].startswith('https://lgqm.huijiwiki.com/wiki/')
    return unquote(d['回执']['url'].split('/wiki/')[1]).replace('_',' ')


def old(repo,d):
    p='data/wikitext/'+wiki_title(d)+'.txt'
    return subprocess.check_output(['git','-C',str(repo),'show',REF+':'+p]).decode().splitlines()


def archive(row):
    hit=row['回执']['archived_snapshots']['closest']
    assert hit['available'] and hit['status']=='200'
    url=hit['url'].replace('http://web.archive.org/','https://web.archive.org/')
    assert url.startswith('https://web.archive.org/web/'+hit['timestamp']+'/')
    return url


def extract(k,raw):
    from lxml import html
    s=raw.decode()
    outer=html.fromstring(s).get_element_by_id('mw-content-text')
    nodes=outer.xpath('.//*[@class="mw-parser-output"]')
    b=nodes[0] if nodes else outer
    v=b.text_content().splitlines()
    addr,=[t.get('href').split('/',5)[5].split('#')[0] for t in b.xpath('.//a[starts-with(@href,"http")]') if 'tieba.baidu.com'in t.get('href','')]
    result=dict(页面SHA256=sha(raw),修订=re.search(r'"wgRevisionId":(\d+)',s)[1],
                贴吧=addr,选行={str(i):v[i-1]for i in TARGETS[k]})
    if k=='2846':
        result['段落SHA256']=[sha(x)for x in v[45:132]]
        assert not ''.join(v[132:]).strip()
        return result
    meta=[]
    for j,tag in enumerate(b.xpath('.//*[@class="thumbcaption"]'),1):
        image,=tag.getparent().xpath('.//img')
        marker='@@'+str(j)+'@@'
        image.text=marker
        pos,=[i for i,x in enumerate(b.text_content().splitlines(),1)if marker in x]
        meta.append([j,pos,tag.text_content().strip(),image.get('src'),image.get('width'),image.get('height')])
    result['图注']=meta
    return result


def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:
        return list(csv.DictReader(f))


def main(docs,repo,orig,pri):
    prior={r['编号']:r for r in csv.DictReader(io.StringIO(subprocess.check_output(['git','-C',str(repo),'show',PROD+':production/list.csv']).decode('utf-8-sig')))}
    for k in ('2804','2846')+MORE:
        assert prior[k]['可开始制作']=='待核'
    for k in KEYS:
        m=docs[k]
        assert m['贴吧']==m['贴吧回执']['url'] and m['贴吧回执']['archived_snapshots']=={}
        assert '版权归《临高启明》版权方和同人作者所有'in m['选行'][str(TARGETS[k][0])]
    z=(pri/'cloud/088/2804/02 整理正文.txt').read_bytes()
    page,=pri.glob('*/*补收/分书/2846 */02 *.txt')
    a=page.read_bytes()
    assert sha(z)==AGAINST['2804'] and sha(a)==AGAINST['2846']
    assert all(s.startswith(prior[k]['版本指纹'])for k,s in AGAINST.items())
    z,a=z.decode().splitlines(),a.decode().splitlines()
    d=docs['2804']['选行']
    assert d['91']==z[102].replace('广“','广‘') and d['92']==z[104]
    assert docs['2804-02']['选行']['26']==z[176]
    assert d['136']==z[142] and d['139']==z[144] and d['138'].strip()=='内容'
    assert '吞楼'in d['158']
    overview=[]
    for k in KEYS+MORE:
        row=docs[k]
        overview.append(dict(编号=k.split('-')[0],题名=wiki_title(row),修订号=row['修订'],页面SHA256=row['页面SHA256'],快照=archive(row),
                             贴吧来源=row.get('贴吧',''),原帖检索='快照所链原址未返回存档' if k in KEYS else '本批只核Wiki'))
    figures=[]
    prior_figs=read(repo/'sources/cloud/pending-images2804-088.csv')
    assert len(prior_figs)==27
    for k,season,n in [('2804',1,10),('2804-02',2,17)]:
        img=docs[k]['图注']
        assert len(img)==n
        for j,pos,caption,url,w,h in img:
            r,=[q for q in prior_figs if q['季次']==str(season) and q['章内图序']==str(j)]
            dest=r['拟校行']
            label='本批未取图'
            digest=''
            if dest:
                assert norm(caption)==norm(z[int(dest)-1][4:-1])
                check='原题归一同'
            elif season==1:
                assert j==5 and pos==138 and caption=='内容' and (w,h)==('391','220')
                check='题注为模板占位，实图为影视画面'
                label='200，实得JPEG'
                digest=IMG
            else:
                assert j in (11,12,13) and not caption
                check='原题空'
                label='HTTP 404，未取图'
            figures.append(dict(编号='2804',季=season,图序=j,旧页行=r['旧页起行'],快照行=pos,选本行=dest,核文=check,回读=label,图标宽=w,图标高=h,图片SHA256=digest,存档图址=url))
    d=docs['2846']
    first=old(orig,d)
    early=[]
    for i,digest in enumerate(d['段落SHA256']):
        p,q,s=36+i*2,46+i,3+i*2
        x,y=first[p-1],a[s-1]
        assert sha(x)==digest
        state='逐字同' if x==y else '仅归一同' if norm(x)==norm(y) else '异文'
        early.append(dict(编号='2846',旧页行=p,快照行=q,官坛行=s,处理=state,快照行SHA256=digest,官坛行SHA256=sha(y)))
    assert [sum(r['处理']==s for r in early)for s in ('逐字同','仅归一同','异文')]==[70,8,9]
    assert a[176].startswith('第二节') and d['选行']['38'].endswith('2015-10-1')
    for pos in (313,543,565):
        l,r=a[pos-1].split('**')
        assert norm(l)[-8:] not in norm(''.join(first[35:208:2]))
        assert norm(r)[:8] not in norm(''.join(first[35:208:2]))
    marks=[]
    for k in MORE:
        d=docs[k]
        assert d['未对上']==[]
        src=old(orig,d)
        for i,j,oldsha,newsha,places in d['同句']:
            x=src[i-1]
            assert sha(x)==oldsha and sha(x.replace("'''",''))==newsha
            assert places==[m.start()+1 for m in re.finditer(r'(?<!\*)\*\*(?!\*)',x)]
            marks.append(dict(编号=k,旧页行=i,历史页行=j,旧页双星起列='、'.join(map(str,places)),旧行SHA256=oldsha,快照行SHA256=newsha,结论='同位仍双星'))
    return dict(huijipages=overview,zhaogui=figures,agui=early,masked=marks)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('private',type=Path)
    p.add_argument('--public',type=Path,default=HERE.parents[1])
    p.add_argument('--batch',type=Path)
    p.add_argument('--html',type=Path,help='可选，当批2804、2804-02和2846页面缓存所在目录')
    args=p.parse_args()
    batch=args.batch or args.private/'cloud/124'
    buf=(batch/'zhaogui-124.json').read_bytes()
    assert sha(buf)=='6993df2e4ec584e28a57dd966d632511357d1f2ed1e109118999e31bcbe64a95'
    docs=json.loads(buf)
    img=(batch/'2804/对照/第一季第五图.jpg').read_bytes()
    assert sha(img)==IMG and len(img)==13125 and img.startswith(bytes.fromhex('ffd8'))
    if args.html:
        for k in KEYS:
            payload=extract(k,(args.html/(k+'.tmp')).read_bytes())
            assert all(docs[k][name]==value for name,value in payload.items())
    results=main(docs,args.public,args.original,args.private)
    for name,records in results.items():
        assert read(HERE/(name+'-124.csv'))==[{k:str(v)for k,v in r.items()} for r in records]
    print('8页、27图位、1张实图、87段异文及',len(results['masked']),'行遮字复验通过')
