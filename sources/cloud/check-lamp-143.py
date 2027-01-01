"""核第三部分卷、旧页、分件及项目清单。仅输出元数据。"""
from pathlib import Path
import csv, hashlib, io, json, re, subprocess, sys, unicodedata, tarfile
if not __debug__: raise SystemExit('请启用断言')
HERE=Path(__file__).parent
PUB='efcc2cd1c36e6c3075931cf632cefb961b7c68b1'
PRI='e389ce4463d47a50a574da030976c18617cb27a6'
ORI='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
PAGE='1cd7eba34e3a3d00791aa5be65a630b187e80d676c5c92dad3b38d84961e974a'
K='S0739'
FOLD={'S0737':'035','S0738':'079','S0601':'055','S0740':'005','S0359':'047','S0672':'005','S0838':'081','N0063':'037'}
START=[469,516,545,574,611,656,691,735,773,820,860,890,923]
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def nm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def git(p,rev,f):return subprocess.check_output(['git','-C',p,'show',rev+':'+f])
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def parse(b):
    from lxml import html
    assert sha(b)==PAGE and '"wgRevisionId":21219' in b.decode()
    e=html.fromstring(b.decode()).get_element_by_id('mw-content-text')
    r=(e.xpath('.//*[@class="mw-parser-output"]')or[e])[0]
    u=['']+r.text_content().splitlines()
    links=[[a.text_content().strip(),a.get('href').split('/https://')[-1]]for a in r.xpath('.//a[@href]')if 'bbs.northdy.com/thread-'in a.get('href')]
    assert u[18]==links[2][0] and not u[921].strip()and not u[922].strip()
    assert len(u[920])==206
    headers=[a.text_content().strip()for a in r.xpath('.//h3')]
    assert headers[-42:-30]==[u[i]for i in START[:-1]]
    return {'页面SHA256':PAGE,'修订':21219,'题链':links,'署名栏':u[8],'全书栏':u[20],'卷题':u[465],'番外题':u[923],
            '章题':headers[-42:-30],'番外章题':headers[-30:],'核对段':{str(i):sha(u[i])for i in [541,557,631,684,809,920]},
            '第六章异文行':u[684],'章归一':[sha(nm(''.join(u[a:b])))for a,b in zip(START,START[1:])]}
def index(s):
    n={}
    for j in range(len(s)-14):n.setdefault(s[j:j+15],[]).append(j)
    return n
def match(s,idx,t):
    best=0;union=set()
    for i in range(len(t)-14):
        k=t[i:i+15]
        if k not in idx:continue
        for j in idx[k]:
            if i and j and s[j-1]==t[i-1]:continue
            m=15
            while j+m<len(s)and i+m<len(t)and s[j+m]==t[i+m]:m+=1
            best=max(m,best);union.update(range(j,j+m))
    return best,len(union)
def original(p,s,idx):
    out=[];count=0
    with subprocess.Popen(['git','-C',p,'archive',ORI,'content'],stdout=subprocess.PIPE)as proc:
        with tarfile.open(fileobj=proc.stdout,mode='r|')as f:
            for m in f:
                if not m.isfile()or not m.name.endswith('.md'):continue
                count+=1
                b=f.extractfile(m).read().decode('utf-8-sig')
                t=nm(re.sub(r'\A---\s*\n.*?\n---\s*\n','',b,flags=re.S))
                maxn,n=match(s,idx,t)
                if maxn:out.append([K,m.name,maxn,n,sha(t)])
        assert proc.wait()==0
    assert count==3532
    return out
def check(p,v,doc,o=None):
    assert doc['页面SHA256']==PAGE and doc['修订']==21219
    assert doc['署名栏'].startswith('晚到的约瑟') and doc['全书栏'].startswith('未完结')
    assert doc['卷题']=='（三）许愿神灯' and doc['番外题']=='（番外篇一）【风俗向】那年花开'
    assert doc['题链'][2][0]=='【同人】神灯计划（三）——许愿神灯（完）'
    prod={x['编号']:x for x in rows(git(p,PUB,'production/list.csv'))}
    c={x['编号']:x for x in rows(git(p,PUB,'sources/cloud/catalog.csv'))}
    assert prod[K]['可开始制作']=='否'and c[K]['分类']=='D'
    assert {i for i,x in c.items()if x['署名']=='晚到的约瑟' and x['存本SHA256']}==set(FOLD)|{K}
    for (a,url),tid,k in zip(doc['题链'],['733296','733303','739873','767321'],['S0737','S0738','S0739','S0740'],strict=True):
        assert f'thread-{tid}-'in url and tid in c[k]['来源']
        assert prod[k]['作品'].split('·')[-1] in a and a.endswith('（完）')==(k!='S0740')
    d=v/'cloud/005'/K
    b=(d/'02 整理正文.txt').read_bytes()
    meta=rows(git(p,PUB,'sources/cloud/chapters-005.csv'))
    tab=[r for r in meta if r['编号']==K]
    assert len(tab)==12 and [x['题目']for x in tab]==doc['章题']
    bonus=[r for r in meta if r['编号']=='S0740']
    assert len(bonus)==38 and [x['题目']for x in bonus if int(x['章序'])not in [6,7,8,32,33,34,35,36]]==doc['番外章题']
    assert not set(doc['章题'])&{r['题目']for r in bonus}
    assert sha(b)==c[K]['存本SHA256']and sha(b).startswith(prod[K]['版本指纹'])
    assert sha((d/'00 存本.txt').read_bytes())=='8bf412c513500997626904381e4390ff10ec367b8dd0fc30c4cc79c2a51c82c4'
    assert sha((d/'01 卷首.txt').read_bytes())=='811080562cee557537687e7889e6df029751a42d5abc703e7f95d29f37bbf6b1'
    t=['']+b.decode().splitlines()
    assert len(t)==768 and len(''.join(b.decode().split()))==39127
    assert [(i,m.start()+1)for i,l in enumerate(t)for m in re.finditer(r'\*\*',l)]==[(139,2),(269,3)]
    for i,j in [(139,557),(269,631),(767,920)]:assert sha(t[i])==doc['核对段'][str(j)]
    assert len(t[767])==206
    note=(d/'附录/002 原注.txt').read_text()
    assert sha(note)=='e21c0e5dedaf85e4418894d6c1ff700a3360b552d9eb1de16d1ca13ed3af0cd6'
    pieces=[];out=[]
    for j,x in enumerate(tab,1):
        part=(d/'分章'/f'{j:03}.txt').read_bytes()
        assert sha(part)==x['SHA256']and sha((d/'原段'/f'{j:03}.md').read_bytes())==x['原段SHA256']
        lo,hi=int(x['存本起行']),int(x['存本止行'])
        assert t[lo]==x['题目'] and part.decode().splitlines()==t[lo:hi+1]
        pieces.append(part);a=nm(part.decode());w=doc['章归一'][j-1]
        assert (sha(a)==w)==(j not in [2,6,9])
        if j==2: assert sha(a+nm(note))==w and len(nm(note))==36
        if j==6:
            z=nm(doc['第六章异文行'])
            assert sha(doc['第六章异文行'])==doc['核对段']['684']
            assert sha(a[:2357]+z+a[2383:])==w
        if j==9: assert sha(a[:2473]+a[2509:])==w
        reason={2:'末注005另列',3:'同遮139行第2至3位',5:'同遮269行第3至4位',6:'旧页684行补述铝箔受损，反应有异',9:'005第589行多36个归一字',12:'末段206字逐字同'}.get(j,'归一同')
        out.append([K,j,x['题目'],lo,hi,START[j-1],START[j]-1,x['来源'],sha(part),sha(a),w,reason])
    assert b'\n'.join(pieces)==b
    keys=['许愿神灯','晚到的约瑟','神灯计划','S0739','739873','电炉不锈钢',sha(b)[:12]]+doc['章题']+[sha(u)[:12]for u in pieces]
    rx=re.compile('|'.join(map(nm,keys)))
    for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
        assert not rx.search(nm(git(v,PRI,'records/audio/'+name).decode('utf-8-sig')))
    assert {k for k,x in prod.items()if rx.search(nm(x['作品']+x['版本指纹']))}=={'S0737','S0738','S0739','S0740','S0359','S0601','S0838','N0739-05','N0359-01'}
    s=nm(b.decode());idx=index(s);cross=[]
    for k,f in FOLD.items():
        b2=(v/'cloud'/f/k/'02 整理正文.txt').read_bytes()
        assert sha(b2)==c[k]['存本SHA256']
        other=nm(b2.decode())
        assert other!=s and s not in other
        cross.append([K,k,c[k]['作品'],sha(b2),*match(s,idx,other)])
        if k=='S0740':
            assert cross[-1][-2:]==[21,21]
            assert nm(t[55])[84:105]==nm(b2.decode().splitlines()[2110])[137:158]
        else:assert cross[-1][-2:]==[0,0]
    if o:
        assert not original(o,s,idx)
        print('已核原库 3532 个 Markdown 文件，未见归一连续 15 字命中。')
    return out,cross
if __name__=='__main__':
    p,v,*opt=map(Path,sys.argv[1:])
    loc=opt[0]if opt else v/'cloud/143'
    doc=json.loads((loc/'lamp-143.json').read_text())
    if len(opt)>2:assert parse(opt[2].read_bytes())==doc
    for rs,fn in zip(check(p,v,doc,opt[1]if len(opt)>1 else None),['lamp-143','volumes-143']):
        with (HERE/(fn+'.csv')).open(encoding='utf-8-sig')as f:assert list(csv.reader(f))[1:]==[list(map(str,r))for r in rs]
    print('S0739 十二章、分卷题链、异文、双星定位、项目六表及回执、同署八稿通过。')
