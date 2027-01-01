from pathlib import Path
import argparse,csv,gzip,hashlib,html,json,re,subprocess,unicodedata
from bisect import bisect_left
from functools import lru_cache
K='S0736'
S='0ab8cb5afe1ec79fd1428be5c7ae8c231512231b6c77b65c098afaf572539a6c'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def digest(b):return hashlib.sha256(b).hexdigest()
def read(p,w=None):
    if w:assert digest(p.read_bytes())==w,p
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def norm(y):return ''.join(c for c in unicodedata.normalize('NFKC',y).casefold()if c.isalnum())
def compact(y):return ''.join(y.split())
def base(a):return compact(re.sub(r'本帖最后由 bbbullet 于 [0-9 :-]+ 编辑\s*','',a).replace('**',''))
def spans(terms,f):
    from lxml import html as lh
    raw=f.read_bytes()
    assert digest(raw)=='a960da410e5c8e5340307f6d78b1e76ce1783be3cf30d63745fdfc6a52de2ce9'
    assert '730671' in raw.decode().splitlines()[448]
    page=lh.fromstring(raw.decode()).get_element_by_id('mw-content-text')
    out=[];pos=[]
    for z in page.xpath('.//text()'):
        y=norm(str(z));out.append(y);pos.extend([z.getparent().sourceline]*len(y))
    ref=''.join(out)
    assert ref==norm(page.text_content())
    prev=0
    for i,p in enumerate(terms,1):
        x=norm(''.join(p.decode().splitlines()[1:]))
        st=ref.index(x[:28],prev);en=ref.index(x[-30:],st)+30;prev=en;y=ref[st:en]
        diff=''
        if i==2:
            assert x[:58]==y[:58] and x[67:]==y[72:] and x[58:67]!=y[58:72]
            diff='59–67对59–72，岛名注释分置'
        elif i==3:
            assert x[:1185]==y[:1185] and x[1187:]==y[1187:] and (x[1185:1187],y[1185:1187])==('精力','经历')
            diff='1186–1187，精力对经历'
        elif i==21:
            assert x[:1383]+x[1391:]==y and all('ARABIC'in unicodedata.name(c)for c in x[1383:1391])
            diff='1384–1391，保留八个阿拉伯字母'
        else:assert x==y,i
        yield [pos[st],pos[en-1],len(x),len(y),digest(y.encode()),diff or '归一同文']
def project(s,private):
    @lru_cache(maxsize=7)
    def grams(m):return {s[i:i+m]for i in range(len(s)-m+1)}
    def longest(y):
        m=0
        for j in range(len(y)):
            if y[j:j+m+1]in grams(m+1):
                while j+m<len(y)and y[j:j+m+1]in grams(m+1):m+=1
        return m
    lib=private/'library/临高启明同人底稿总集'
    ix=read(lib/'底稿索引.csv')
    vid=read(private/'records/audio/逐集视频.csv')
    for r in vid:
        if not re.search('婆罗洲|采油|炼油|石油|文莱|黑金|南洋|油井|油田',r['标题']):continue
        k,p=r['卷号'],r['分P']
        orig=[z for z in ix if z['卷号']==k and z['原序'].lstrip('0')==p and z['分类']=='正文']
        z,=orig
        b=(lib/z['文件']).read_bytes()
        assert digest(b)==z['SHA256']
        y=norm(b.decode('utf-8-sig'))
        yield [K,k,'项目分P',p,r['标题'],z['原序'],len(y),longest(y),digest(b)]
    for tag,k in [('006','S0727'),('188','2457'),('054','2899'),('081','S0838'),('040','2789'),('043','S0405')]:
        b=(private/'cloud'/tag/k/'02 整理正文.txt').read_bytes()
        y=norm(b.decode('utf-8-sig'))
        yield [K,k,'同题材或片段命中','','',tag,len(y),longest(y),digest(b)]

def verify():
    if not __debug__:raise SystemExit('请勿使用 -O')
    ap=argparse.ArgumentParser(description='离线核 S0736 采油上篇。--before 要求提供 --private。')
    ap.add_argument('root',nargs='?',type=Path,default=Path('.'))
    for o in ['private','north','threads','wiki']:ap.add_argument('--'+o,type=Path)
    ap.add_argument('--before',action='store_true');args=ap.parse_args()
    D=Path(__file__).resolve().parent;C=args.root/'sources/cloud'
    rows=read(D/'oil-233.csv','39818e8f31fcef2b20c6713c0d6961ede908aac5614e3bc5cb070691be9896ac')
    comp=read(D/'oil-project-233.csv','0b5f37750d2ddeb2aa4f0b02ea995cacb75dc8782e6828420261632601a99373')
    def by(path,key=K):return [r for r in read(path) if r['编号']==key]
    def pick(path,key=K):
        r,=by(path,key);return r
    prod=pick(args.root/'production/list.csv');cat=pick(C/'catalog.csv')
    assert prod['版本指纹']==S[:12] and cat['存本SHA256']==S and cat['署名']=='bbbullet'
    wk=pick(C/'wiki-rights-122.csv','S0343')
    assert wk['旧页署名']=='bbbullet' and wk['旧页修订号']=='20350'
    assert len(rows)==len({r['PID']for r in rows})==52 and sum(bool(r['重贴PID'])for r in rows)==7
    assert len(comp)==12 and len({(r['对照号'],r['分P'])for r in comp if r['分P']})==6
    ch=by(C/'chapters-006.csv');rp=by(C/'reposts-006.csv');an=by(C/'annex-006.csv')
    e=pick(C/'editions-006.csv')
    assert len(ch)==52 and len(an)==6 and len(rp)==7 and e['整理SHA256']==S
    if args.private:
        d=args.private/'cloud/006/S0736'
        old=(d/'00 旧合稿.txt').read_bytes()
        assert digest(old)==e['基线SHA256']
        oldlines=['']+old.decode().splitlines()
        oldparts=[(d/'分章'/f'{i:03}.txt').read_bytes()for i in range(1,53)]
        assert b'\n'.join(oldparts)==(d/'02 整理正文.txt').read_bytes()
        for i,z in enumerate(an,1):
            u=(d/'附录'/f'{i:02}.txt').read_bytes()
            assert digest(u)==z['SHA256'] and len(compact(u.decode()))==int(z['字符'])
    if args.before:
        assert args.private
        pub=[(b'\n'if i else b'')+x for i,x in enumerate(oldparts)]
    else:
        assert prod['可开始制作']=='是' and cat['分类']=='A'
        assert pick(C/'ready.csv')['存本SHA256']==pick(C/'text/index.csv')['选本SHA256']==S
        pub=[(C/'text/S0736/chapters'/f'{i:03}.txt').read_bytes()for i in range(1,53)]
        assert b''.join(pub)==(C/'text/S0736/manuscript.txt').read_bytes()
    body=b''.join(pub)
    assert digest(body)==S
    t=body.decode();assert len(compact(t))==83335 and digest(norm(t).encode())==e['归一SHA256']
    ls=['']+t.splitlines()
    assert len(ls)==796 and '唱起双簧'in ls[81] and '主题曲'in ls[647]
    assert digest(ls[535][270:281].encode())=='e514cfad0f605a1badf41f7bf71afd6b9b362be9efe945443bcd5f5d08617398'
    parts=[v[1:]if i else v for i,v in enumerate(pub)]
    assert b'\n'.join(parts)==body
    if args.private:assert parts==oldparts
    if args.north:
        b=subprocess.check_output(['git','-C',args.north,'show',NR+':content/beichao/730671.md'])
        assert digest(b)=='6f14ca86efc7050e559d0e13d6c772ece98371c5cdf4504fd0b9ad9569e6cd3f'
        n=['']+b.decode().splitlines()
        hdr=[i for i,v in enumerate(n)if '发表了：'in v and '于 'in v]
        def post(line):return hdr[bisect_left(hdr,line)-1]
        def excerpt(url):
            lo,*hi=map(int,re.findall('L([0-9]+)',url.split('#')[-1]))
            return '\n'.join(n[lo:(hi or [lo])[0]+1])
        assert [post(j)for j in [2406,5036,5064,5320]]==[2396,5026,5054,5312]
        assert all(n[j].startswith('bbbullet 于 ')for j in [2396,5026,5054,5312])
        assert '力与火之歌'in n[2402]and '是的'in n[2406]
        assert '继续炼油'in n[5036]and '写完开采出文莱石油'in n[5064]and '有空再开'in n[5320]
        if args.private:
            for i,lines in enumerate([n[12:77],[n[1872]],[n[5036],n[5064]]],1):
                assert (d/'附录'/f'{i:02}.txt').read_text().splitlines()==lines
        if args.threads:
            with gzip.open(args.threads,'rb')as f:
                doc=next(obj for line in f if b'730671'in line and str((obj:=json.loads(line))['tid'])=='730671')
            posts=dict(zip(hdr,doc['posts'],strict=True));assert len(posts)==478
            assert all(z['post_time']in n[j]for j,z in posts.items())
            assert [int(posts[h]['pid'])for h in [2396,5026,5054,5312]]==[11555799,12566964,12582310,13036794]
    if args.threads:assert args.north
    for i,(p,r,z,u) in enumerate(zip(parts,rows,ch,pub,strict=True),1):
        assert i==int(r['节'])==int(z['章序'])and r['原题']==z['题目'] and r['北朝正文']==z['来源']
        assert digest(p)==r['006分章SHA256']==z['SHA256']and digest(u)==r['公开分章SHA256']
        x=p.decode();a=int(r['合本题行']);b=int(r['合本止行'])
        assert ls[a]==r['原题'] and ls[a:b+1]==x.splitlines()
        assert len(compact(x))==int(r['非空白字符'])==int(z['非空白字符'])
        assert x.count('“')==x.count('”')
        if args.private:
            draft='\n'.join(oldlines[int(z['存本起行']):int(z['存本止行'])+1])+'\n'
            assert digest(draft.encode())==z['存本分件SHA256']
            orig=(d/'原段'/f'{i:03}.md').read_text();assert digest(orig.encode())==z['原段SHA256']
            if 7<=i<=13:
                y=(d/'重贴'/f'{i:03}.md').read_text()
                assert digest(y.encode())==rp[i-7]['重贴原段SHA256'] and base(y)==base(orig)
            a0=base(orig)
            if i==1:a0=a0.lstrip('=')
            if i in [42,45,48]:a0=compact(z['题目'])+a0
            if i in [2,10,15]:
                appendix=compact((d/'附录'/f'{[2,10,15].index(i)+4:02}.txt').read_text())
                assert a0.endswith(appendix);a0=a0[:-len(appendix)]
                if i==15:
                    assert a0.count(chr(92))==3
                    a0=a0.replace(chr(92),'')
            if i==18:a0=a0.replace('就地组装。在对当前','就地组装。”在对当前')
            assert a0==compact(x),i
        if args.north:
            lo=int(r['北朝正文'].split('#L')[-1].split('-')[0]);h=post(lo)
            assert h==int(r['发文行'])and n[h].startswith('bbbullet 于 '+r['发文时间'])
            assert str(i)+compact(z['题目'])+z['目录楼号']+'楼'in compact(n[int(r['目录行'])])
            assert digest(excerpt(r['北朝正文']).encode())==z['原段SHA256']
            if args.threads:assert str(posts[h]['pid'])==r['PID']
            if 7<=i<=13:
                dup=rp[i-7]
                assert r['重贴原位']==dup['重贴']and digest(excerpt(dup['重贴']).encode())==dup['重贴原段SHA256']
                assert base(excerpt(dup['重贴']))==base(excerpt(z['来源']))
                if args.threads:assert str(posts[post(int(dup['重贴'].split('#L')[1]))]['pid'])==r['重贴PID']
    if args.wiki:
        for r,z in zip(rows,spans(parts,args.wiki),strict=True):
            assert list(r.values())[-6:]==list(map(str,z))
    if args.private:
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            m=(args.private/'records/audio'/name).read_text().casefold()
            assert not any(v in m for v in '力与火之歌 南洋的风 石油 文莱 采油 婆罗洲 油田 九曲通洋 bbbullet 波布尔特 炼油'.split()),name
        assert [list(map(str,z))for z in project(norm(t),args.private)]==[list(r.values())for r in comp]
    print('S0736 52节，83335字，合本、006分件、公开分件指纹通过。已核',*[k for k,v in vars(args).items()if v])
if __name__=='__main__':verify()
