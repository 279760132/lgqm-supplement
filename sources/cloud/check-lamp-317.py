"""离线核对姓名、问句、缺字、引文边界与跨帖遮字实例。"""
from pathlib import Path
from urllib.parse import quote
import argparse,csv,io,subprocess,hashlib,json,re,gzip,html
if not __debug__:raise SystemExit('请打开断言')
HERE=Path(__file__).resolve().parent
P='e0f08817d28af5f29b99f774af0eb1ed440d492b'
O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def git(d,ref,f):return subprocess.check_output(['git','-C',str(d),'show',ref+':'+f])
def tab(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def north(i,j):return f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/{i}.md#L{j}'
def archive(f):
    assert sha(f.read_bytes())=='8014a9db5fc09b3957b2b0f187effd97bb3b636eb69b5d9b69a5be8d2c758d01'
    total=0;hits=[];seen=set()
    with gzip.open(f,'rt',encoding='utf-8')as stream:
        for line in stream:
            if not line.strip():continue
            g=json.loads(line)
            for p in g['posts']:
                s=html.unescape(re.sub('<[^>]+>','',p['content']or''))
                if int(p['uid'])==110056:
                    total+=1
                    for m in re.finditer(r'(?<!\*)\*\*(?!\*)',s):hits.append((int(g['tid']),int(p['pid'])))
                if p['post_time'][:4]>='2016':
                    seen.update(w for w in ('幸免','无恙','幸存','逃过一劫')if w in s)
    assert total==922 and sorted(hits)==[(733303,11042737),(739873,11264539),(739873,11264595)]
    assert len(seen)==4
    print('同署发文',total,'孤立双星',len(hits),'另见明字词例',len(seen))

def tables(p,v,o,n,snap=None):
    def doc(i):return ['']+git(n,N,f'content/beichao/{i}.md').decode().splitlines()
    def pub(f):return git(p,P,'sources/cloud/'+f)
    prod={r['编号']:r for r in tab(git(p,P,'production/list.csv'))}
    assert prod['S0738']['可开始制作']=='待核' and prod['S0738']['已生成音频']=='未见'
    assert prod['S0739']['可开始制作']=='是'
    cat={r['编号']:r for r in tab(pub('catalog.csv'))}
    t={}
    for k,batch in [('S0737',None),('S0738','079'),('S0739',None),('S0601','055'),('S0740','005')]:
        b=(v/'cloud'/batch/k/'02 整理正文.txt').read_bytes()if batch else pub('text/'+k+'/manuscript.txt')
        assert sha(b)==cat[k]['存本SHA256'] and cat[k]['署名']=='晚到的约瑟'
        t[k]=b.decode()
    assert [(x.count('季思退'),x.count('季退思'))for x in t.values()]==[(25,0),(40,1),(4,0),(65,0),(80,0)]
    s=['']+t['S0738'].splitlines()
    b=doc(733303)
    assert '季思退' in s[153] and '季思退' in s[155] and '季思退' in s[157]
    assert '页岩油生产成本高' in s[163] and '价值的衡量' in s[165]
    assert '还有些困难' in s[371] and s[377].startswith('“主要是油页岩的矿石开采方面。')
    assert s[369][79:81]=='**' and s[369][81]=='。'
    assert s[425][19]=='”' and s[425][20:].startswith('边哼着小曲') and s[425][52:55]=='石元老'
    assert s[425][139:142]=='石出由' and '石出由爬上架' in s[429]
    assert s[425][20:] in b[470] and s[429] in b[474]
    assert s[369] in b[410].replace(r'\*','*')
    if snap:
        from lxml import html as h
        raw=snap.read_bytes()
        assert sha(raw)=='1cd7eba34e3a3d00791aa5be65a630b187e80d676c5c92dad3b38d84961e974a'
        node=h.fromstring(raw.decode()).get_element_by_id('mw-content-text')
        w=['']+(node.xpath('.//*[@class="mw-parser-output"]')or[node])[0].text_content().splitlines()
        assert s[165]==w[297] and w[413]==s[369]+s[371] and w[415]==s[375] and w[416]==s[377]
        assert sha(s[425])==sha(w[445])
    review=[]
    for i,j,z,a,prior,new,why in [
        (165,196,297,1,'季退思','季思退','同场人物，照本卷第153、155、157行试校姓名'),
        (369,410,413,80,'**','','同署第三部所据词形不适用，暂缺'),
        (375,416,415,2,'那','哪','第371行提有困难，第377行指明具体方面，试作问词'),
        (425,470,445,1,'','','仅记引唱1至20位，21位起属动作叙述，保留待核')]:
        raw=s[i];trial=''
        if new:
            assert raw in b[j] and raw[a-1:a-1+len(prior)]==prior
            revised=raw[:a-1]+new+raw[a-1+len(prior):]
            assert revised[:a-1]+prior+revised[a-1+len(new):]==raw
            trial=sha(revised)
        review.append(dict(编号='S0738',存本行=i,首位=a,原字=prior,试校=new,北朝行=j,灰机21219行=z,依据=why,原行SHA256=sha(raw),
                           试校行SHA256=trial,北朝行SHA256=sha(b[j]),来源=north(733303,j)))
    old=['']+git(o,O,'data/wikitext/弘光笔记.txt').decode().splitlines()
    m=doc(33847);r=[]
    for i,j in [(48,18),(62,28),(76,40)]:
        x,y=old[i],m[j]
        assert x.count('今上')==1 and y.count(r'\*\*')==1
        v1=y.replace(r'\*\*','今上')
        assert x in v1 and (i==48 or v1==x)
        r.append(dict(关联编号='S0739',旁证编号='2390',原书库行=i,原书库位=x.index('今上')+1,北朝33847行=j,北朝位=y.index(r'\*\*')+1,
                 原书库字='今上',北朝显示='**',校回后同段字数=len(x),北朝内同段首位=v1.index(x)+1,原书库行SHA256=sha(x),
                 北朝行SHA256=sha(y),原书库=f'https://github.com/lzjluzijie/lgqm/blob/{O}/data/wikitext/'+quote('弘光笔记.txt')+f'#L{i}',
                 北朝=north(33847,j)))
    assert r'华亭（\*\*海市松江区）' in doc(619257)[14] and r'乌泥泾(\*\*海旧城九里)' in doc(714516)[24]
    return {'lamp-317.csv':review,'mask-317.csv':r}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('public','private','original','north'):p.add_argument(k,type=Path)
    p.add_argument('--snapshot',type=Path);p.add_argument('--threads',type=Path)
    a=p.parse_args()
    if a.threads:archive(a.threads)
    for name,rows in tables(a.public,a.private,a.original,a.north,a.snapshot).items():
        assert tab((HERE/name).read_bytes())==[{k:str(x)for k,x in r.items()}for r in rows],name
        print(name,len(rows),'行一致')
