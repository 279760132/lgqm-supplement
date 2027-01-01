"""只读复核旧域名回执、两次网页和底本。可附当次原页重新提取摘要。"""
from pathlib import Path
from urllib.parse import unquote
import csv, json, runpy, io, argparse, re, subprocess

if not __debug__:
    raise SystemExit("请打开断言")
HOME = Path(__file__).resolve().parent
BATCH = 'd96248b76708f6cc6ce7c3ee99bc7c12abb709c4'
IDS = '2916 2381 2640 2267 2314 2395 2218 2378 2370 2776 2599 2632'.split()
HITS = ('2381','2632')
TIMES = {'2381': ('20161118095144','20161118095144','5548'),
         '2632': ('20161118065054','20161016161526','5653')}
# 两次存页均按第121批网页抽取行，从1计数。
PLACES = {
    '2381': [(58,75,61,23),(223,177,148,173),(827,573,460,693),(829,574,461,695),
             (839,580,467,705),(1158,779,631,1007)],
    '2632': [(71,66,39,41),(93,77,50,63),(97,79,52,67)]
}

def setup(pub):
    global base, sha
    base = runpy.run_path(str(pub / 'sources/cloud/check-wayback-121.py'))
    sha = base['sha']

def historical(pub, name):
    data = subprocess.check_output(['git','-C',str(pub),'show',BATCH+':'+name])
    return {r['编号']:r for r in csv.DictReader(io.StringIO(data.decode('utf-8-sig')))}

def compact(x):
    return ''.join(x.split())

def sections(k, lines, heads, early):
    if k=='2632':
        pairs = [(46,90)] if early else [(19,63)]
    else:
        assert len(heads)==20
        pos=[next(i for i,x in enumerate(lines,1) if x.strip()==t.strip()) for t in heads]
        pos.append(next(i for i,x in enumerate(lines,1) if x.strip()=='第二十章完，全文完。')+1)
        pairs=[(a+1,b-1) for a,b in zip(pos,pos[1:])]
    return [(i,j,compact(''.join(lines[i-1:j]))) for i,j in pairs]

def read_raw(path,k,early):
    from lxml import html
    raw=path.read_bytes()
    text=raw.decode()
    lines,_,rev=base['parse'](raw)
    link,stamp=re.search(r'__wm\.wombat\("([^"]+)","(\d{14})"',text).groups()
    node=html.fromstring(text).get_element_by_id('mw-content-text')
    heads=[a.text_content() for a in node.xpath('.//*[contains(@class,"mw-headline")]')
           if a.getparent().tag==('h3' if early else 'h2')] if k=='2381' else []
    key='4012044427' if k=='2381' else 'tid=3746'
    src,=[h for h in node.xpath('.//a/@href') if key in h]
    assert ('wanf06' if k=='2381' else 'dby250') in lines[({'2381':46,'2632':16} if early else {'2381':8,'2632':6})[k]-1]
    if k=='2381':
        li=[x.text_content().strip() for x in node.xpath('.//ul/li/ul/li')]
        assert all(lines[j-1] in li for j in ([177,580] if early else [148,467]))
    return dict(时标=stamp,原址=link,修订=rev,页面SHA256=sha(raw),原帖链接=src,
                题名=heads,区间=[[i,j,len(x),sha(x)] for i,j,x in sections(k,lines,heads,early)],
                行证={str(p[1 if early else 2]):sha(lines[p[1 if early else 2]-1]) for p in PLACES[k]})

def extract(folder,previous):
    docs={}
    for k in IDS:
        raw=(folder/(k+'.json')).read_bytes()
        d=docs[k]=dict(回执=json.loads(raw),回执SHA256=sha(raw))
        if k in HITS:
            d['早页']=read_raw(folder/(k+'.html'),k,True)
            d['后页']=read_raw(previous/(k+'.tmp'),k,False)
    return docs

def compare(k,d,w,stored,prior):
    first,later=d['早页'],d['后页']
    assert later['页面SHA256']==prior['页面SHA256'] and later['修订']==prior['修订号']
    assert prior['历史地址']==f"https://web.archive.org/web/{later['时标']}/{later['原址']}"
    if k=='2381':
        ids=[i for i,x in enumerate(w,1) if re.match(r'^==[^=]',x)]+[1293]
        assert len(ids)==21 and w[1291]=='第二十章完，全文完。'
        assert [x.removeprefix('广西剿匪记之') for x in first['题名']]==later['题名']==[w[i-1].strip('=') for i in ids[:-1]]
        assert [i for i,x in enumerate(w,1) if '*' in x]==[223,827,829,839]
        assert '4012044427?see_lz=1' in first['原帖链接']
    else:
        assert w[30:119:2]==stored[::2] and len(stored)==89
        ids=[30,120]
        assert all('tid=3746' in x['原帖链接'] for x in (first,later))
    assert len(first['区间'])==len(later['区间'])==len(ids)-1
    for idx,(a,b) in enumerate(zip(ids,ids[1:]),1):
        one,two=first['区间'][idx-1],later['区间'][idx-1]
        # 第五章小题保留标题文字，仅去等号。嵌套列表只在渲染比对中还原。
        text=compact(''.join(x[2:] if k=='2381' and n in (223,839) else
                             x.replace('===','') if k=='2381' and n==277 else x
                             for n,x in enumerate(w[a:b-1],a+1)))
        early=text
        if k=='2381' and idx==19:
            assert text[2399]=='。'
            early=text[:2399]+'.'+text[2400:]
        assert one[2:]==[len(early),sha(early)] and two[2:]==[len(text),sha(text)]
        yield dict(编号=k,顺序=idx,旧页起=a+1,旧页止=b-1,早页起=one[0],早页止=one[1],
                   后页起=two[0],后页止=two[1],非空白字符=len(text),早页SHA256=one[3],后页SHA256=two[3],
                   比对='相同' if early==text else '第2400位 U+002E 对 U+3002')
    for n,i,j,s in PLACES[k]:
        x=w[n-1]
        assert x==stored[s-1]
        y=x[2:] if k=='2381' and n in (223,839) else x
        z=y
        if k=='2381' and n==58:
            assert x[93:97]=='????' and x.count('出る”')==1
            z=x.replace('出る”','出る ”')
            assert z[94:98]=='????'
        if k=='2381' and n==1158:
            assert x[161]=='。'
            z=x[:161]+'.'+x[162:]
            z=z[:156]+' '+z[156:]
        assert sha(y)==later['行证'][str(j)],(k,n,'后')
        assert sha(z)==first['行证'][str(i)],(k,n,'早')

def outputs(pub,private,orig,data):
    jobs=historical(pub,'production/list.csv')
    cat=historical(pub,'sources/cloud/catalog.csv')
    prior=(private/'cloud/121/wayback-121.json').read_bytes()
    assert sha(prior)=='af3b26277db5cfc67243e6171242e7aed2877ce7e872bf8a8db58f17e06fba26'
    refs=list(base['rows'](json.loads(prior),orig))
    assert refs==list(csv.DictReader((pub/'sources/cloud/wayback-121.csv').open(encoding='utf-8-sig')))
    assert list(data)==IDS
    assert {k for k,r in jobs.items() if re.search('广西剿匪记|病患的长龙|十三州县的医疗|实在不会起名字',r['作品'])}==set(HITS)
    parts,points,summary=[],[],[]
    for k,d in data.items():
        assert jobs[k]['已生成音频']=='未见' and jobs[k]['可开始制作']=='待核' and cat[k]['分类']=='B'
        prev=[r for r in refs if r['编号']==k]
        name=prev[0]['页面']
        q=d['回执']
        assert q['url']==prev[0]['检索地址'].replace('lgqm.huijiwiki.com','lgqm.huiji.wiki')
        assert sha(json.dumps(q,ensure_ascii=False,indent=1)+'\n')==d['回执SHA256']
        request=landed=dest=url=rev=hashval=src=''
        if k in HITS:
            hit=q['archived_snapshots']['closest']
            assert hit['available'] and hit['status']=='200'
            request=hit['timestamp']
            url=hit['url'].replace('http://web.archive.org','https://web.archive.org')
            first=d['早页']
            landed,rev,hashval,src=first['时标'],first['修订'],first['页面SHA256'],first['原帖链接']
            assert (request,landed,rev)==TIMES[k]
            assert url==f"https://web.archive.org/web/{request}/{first['原址']}"
            dest=f"https://web.archive.org/web/{landed}/"+first['原址'].replace(':80/','/' if k=='2632' else ':80/')
            assert unquote(first['原址'].split('/wiki/')[-1])==name
            if k=='2381':
                index=json.loads((private/'inventory/library.json').read_text())
                path=next(private/'library'/n for n,v in index.items() if v[1]==cat[k]['存本SHA256'] and v[2]=='plain' and '/2381 ' in n and n.endswith('/02 正文.txt') and (private/'library'/n).is_file())
            else:
                path=private/'cloud/027/2632/00 存本.txt'
            raw=path.read_bytes()
            assert sha(raw)==cat[k]['存本SHA256'] and sha(raw).startswith(jobs[k]['版本指纹'])
            w=base['orig'](orig,name)
            parts.extend(compare(k,d,w,raw.decode().splitlines(),prev[0]))
        else:
            assert q['archived_snapshots']=={}
        summary.append(dict(编号=k,页面=name,检索地址=q['url'],回执SHA256=d['回执SHA256'],回执时间=request,回执快照=url,
                            落地时间=landed,落地快照=dest,早页修订号=rev,早页SHA256=hashval,早页所链原帖=src,后页修订号=prev[0]['修订号'],
                            核查点数=len(prev),结果='未返回快照' if not request else '同刻落地' if request==landed else '转至更早快照'))
        for r in prev:
            i=p=s=h=''
            if k in HITS:
                n,i,j,s=next(x for x in PLACES[k] if str(x[0])==r['旧页行'])
                p=int(r['快照位'])+(k=='2381')
                assert j==int(r['快照行']) and d['后页']['行证'][str(j)]==r['快照行SHA256']
                h=d['早页']['行证'][str(i)]
            points.append(dict(编号=k,旧页行=r['旧页行'],原位=r['原位'],宽度=r['宽度'],旧存行=s,早页行=i,早页位=p,
                               后页行=r['快照行'],后页位=r['快照位'],早页行SHA256=h,后页行SHA256=r['快照行SHA256'],
                               第121批断点=r['结论'],本次核实='未返回快照，未对字' if not i else '多一空格，四问号未变' if k=='2381' else '整行相同，双星未变'))
    assert len(summary)==12 and len(points)==16 and len(parts)==21
    return {'early-306.csv':summary,'early-points-306.csv':points,'early-chapters-306.csv':parts}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('private',type=Path)
    p.add_argument('public',type=Path)
    p.add_argument('original',type=Path)
    p.add_argument('--receipt',type=Path,help='另指定本批回执摘要')
    p.add_argument('--html',type=Path,nargs=2,help='可选，本批原页目录和121批原页目录')
    a=p.parse_args()
    setup(a.public)
    blob=(a.receipt or a.private/'cloud/306/early-306.json').read_bytes()
    assert sha(blob)=='b65f3b3f6bb845fb5ab3e388522d28e80a2fdd419ff66513295a5da5de65be5c'
    data=json.loads(blob)
    if a.html:
        assert extract(*a.html)==data
    for name,rows in outputs(a.public,a.private,a.original,data).items():
        expected=list(csv.DictReader((HOME/name).open(encoding='utf-8-sig')))
        assert expected==[{k:str(x) for k,x in r.items()} for r in rows],name
        print(name,len(rows),'行一致')
