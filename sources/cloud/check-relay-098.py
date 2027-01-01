"""F19 只读复核。依次传入原书库、北朝库、私存库、补遗库根目录。"""
import csv, hashlib, json, re, subprocess, sys, unicodedata
from pathlib import Path

W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
SHA='793f326b2d625537c81c7a7cb4f13468dd298e6e072cb5ac28256cd620f5e007'
TITLE='转帖自SC的恶搞'
OTHER='凶残的临高众，以及更凶残的苟二'

def show(repo,rev,name):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+name]).decode().splitlines()

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())

def digest(b):
    return hashlib.sha256(b).hexdigest()

def single(p,pat):
    f,=p.glob(pat)
    return f

def project(pri,pub,story):
    prod=single(pri,'*/*/底稿对照.csv').parent
    tables={p.name:rows(p) for p in prod.glob('*.csv')}
    tables['投稿记录']=json.loads((prod/'投稿记录.json').read_text())
    tables['成品排重']=rows(single(pri,'*/*复核/成品排重.csv'))
    tables['旧排除']=rows(single(pri,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in rows(single(pri,'*/*复核/制作候选与排除.csv')) if r['安排'] in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    tables['补遗']=rows(pub/'catalog.csv')
    terms=next(r['复核用语'] for r in rows(pub/'sources/cloud/f19-keys-077.csv') if r['编号']=='F19').split('、')
    terms+='轉帖自SC的惡搞 轉貼自SC的惡搞 土著閒聊 五次傳話 五則傳話 五则传话 五次傳言 恶搞临高相关 大夫与剪刀 听说了么'.split()
    terms.append(SHA[:12])
    words={norm(t) for t in terms}
    matches=set()
    for name,rs in tables.items():
        for r in rs:
            s=norm(' '.join(r.values()))
            key=r.get('编号',r.get('卷号',''))
            if key=='F19' or any(q in s for q in words):
                matches.add((name,key))
    assert matches=={('底稿对照.csv','2014'),('逐集视频.csv','2014'),('补遗','2014'),('补遗','2203')}
    for name,field in [('底稿对照.csv','原序'),('逐集视频.csv','分P')]:
        assert any(r['卷号']=='2014' and r[field]=='67' and '游老虎澄迈城铳毙守将' in r['标题'] for r in tables[name])
    ids={r['编号'] for r in rows(pub/'production/list.csv') if any(q in norm(' '.join(r.values())) for q in words)}
    assert {'F19','F20'}<=ids<= {'F19','F20','2203'},ids
    print('项目表',len(tables),'制作总表相关编号',sorted(ids))
    idx=single(pri,'*/*总集/底稿索引.csv')
    needle=norm(story)
    assert len(needle)==334
    parts={needle[i:i+15] for i in range(len(needle)-14)}
    n=0
    for r in rows(idx):
        p=idx.parent/r['文件']
        if not p.is_file():continue
        n+=1
        b=p.read_bytes()
        assert digest(b)==r['SHA256']
        t=norm(b.decode('utf-8-sig'))
        assert not any(t[i:i+15] in parts for i in range(len(t)-14)),r['卷号']
        if r['卷号']=='2014' and r['原序']=='67':
            assert '游老虎' in t and '游老虎' in needle
            assert not any(t[i:i+4] in needle for i in range(len(t)-3))
    print('总集逐件',n,'异号连续15字命中0')
    assert n==3523

def verify(original,north,private,public):
    pri,pub=Path(private),Path(public)
    w=show(original,W,'data/wikitext/'+TITLE+'.txt')
    other=show(original,W,'data/wikitext/'+OTHER+'.txt')
    n=show(north,N,'content/beichao/652460.md')
    assert w[0]=='{{同人作品版权声明}}'
    templates=subprocess.check_output(['git','-C',original,'grep','-Flz',w[0],W,'--','data/wikitext'])
    assert templates.count(b'\0')==1145
    names=subprocess.check_output(['git','-C',original,'ls-tree','-rz','--name-only',W,'data/wikitext']).decode().split('\0')
    assert not any('同人作品版权声明' in name for name in names)
    assert not any(re.search('授权|严禁|不得|禁止|未经|有声|付费|商用|演绎',s) for s in w)
    assert all(not w[j-1].split('=',1)[1].strip() for j in (13,14))
    assert 'Hrdley' in w[15] and '432930' in w[16] and TITLE in w[16]
    assert '2011-06-10' in w[18] and w[25].endswith('= 完结')
    assert '一则' in w[77] and '黑岛人' in w[80]
    assert '3658694' in other[13] and 'Hrdley' in other[15] and '436405 SCZT' in other[16]
    assert '最初讨论' in other[90] and '马前卒' in other[92]
    for pos,title,date in [(1942,OTHER,'2011/6/16'),(1944,TITLE,'2011/6/10')]:
        line=n[pos-1]
        assert all(t in line for t in [title,'Hrdley',date,'完结'])
    folder=single(pri,'*/019/F19')
    assert single(folder,'对照/*txt').read_text().splitlines()==w
    assert w[70].endswith('<!-- 作者开篇语或 说明 -->')
    keep=[(j,s.strip('=').split('<!--')[0]) for j,s in enumerate(w,1) if 34<=j<=71 and s and not s.startswith('<')]
    assert [i for i,s in keep]==[34,37,41,43,47,50,54,57,61,64,71]
    story='\n\n'.join(s for i,s in keep)+'\n'
    b=story.encode()
    assert digest(b)==SHA and len(''.join(story.split()))==373
    assert story.count('JJ')==4 and story.count('听说了么')==5 and '事实是' in keep[-1][1]
    assert not re.search(r'[*□■�]|[?？]{2,}',story)
    for path in [single(pri,'*/*续校/*/F19 *.txt'),single(folder,'00 *.txt'),single(folder,'02 *.txt')]:
        assert path.read_bytes()==b
    chapter=[r for r in rows(pub/'sources/cloud/chapters-019.csv') if r['编号']=='F19']
    files=sorted((folder/'分章').glob('*.txt'))
    assert len(chapter)==len(files)==5
    for j,(r,f) in enumerate(zip(chapter,files),1):
        assert int(r['顺序'])==int(f.stem)==j
        s,t=int(r['起行']),int(r['止行'])
        piece=f.read_bytes()
        assert ''.join(story.splitlines(True)[s-1:t]).encode()==piece
        assert digest(piece)==r['SHA256'] and len(''.join(piece.decode().split()))==int(r['非空白字符'])
    assert b''.join(f.read_bytes() for f in files)==b
    print('F19 五件11段373字',SHA)
    project(pri,pub,story)

if __name__=='__main__':
    verify(*sys.argv[1:])
