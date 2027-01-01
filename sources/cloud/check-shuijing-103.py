"""只读核 S0863 两件及旧页疑点。依次传原书库、北朝备份、资料库、私存库和补遗库根目录。"""
from pathlib import Path
from hashlib import sha256
from difflib import SequenceMatcher
import csv,json,re,subprocess,sys,unicodedata
from urllib.parse import quote

O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
B='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
D='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
T='图片也会删，好智能呀'
PAGE='6440b9301cbbce2bc9695e64e334ce56ac24d169b4b8217882a657a2ef94a2a8'
BOTH='71cf29541ffcdeeb3a94b04826c49bdd8e828d6920aeee3ca0b21f6f40036f2b'
SHA='a36ce9b00a590e962c3844891059c1b40045e7cdb3dae380acd2fd617216cd8c'
TITLES={'2115':'临高棋人棋事','2248':'发电机研制','2348':'崔二白结婚（又名马督工乱点鸳鸯谱）','2354':'巫之祁下山',
        '2580':'澳宋帝国棋院的成立','S0796':'澳宋笑话数则','2237':'南琼旧事','S0863':T}
maxima={'2115':2,'2248':2,'2348':1,'2354':2,'2580':3,'S0796':3,'2237':2}
def digest(b):
    return sha256(b).hexdigest()
def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def show(root,commit,path):
    return subprocess.check_output(['git','-C',str(root),'show',commit+':'+path])
def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def one(root,pattern):
    f,=root.glob(pattern)
    return f
def source(orig,beichao,sjk,pri,pub):
    q=one(pri,'*/102/S0863')
    pages={k:show(orig,O,'data/wikitext/'+t+'.txt')for k,t in TITLES.items()}
    assert digest(pages['S0863'])==PAGE
    assert pages['S0863']==(q/'对照/旧页原档.txt').read_bytes()
    raw={k:b.decode().splitlines()for k,b in pages.items()}
    w=raw['S0863']
    assert '4650096003' in w[10] and 'springwood1987' in w[9]
    assert 'pagebreak' in w[44] and not any(w[45:48])
    assert all('springwood1987' in ''.join(raw[k][:14])for k in ('2115','2248','2348','2354','2580'))
    for r in read(Path(__file__).with_name('shuijing-103.csv')):
        k=r['比对号']
        i,j,n=map(int,[r['原页行'],r['首位'],r['长度']])
        t=raw[k][i-1][j-1:j-1+n]
        assert digest(t.encode())==r['短项SHA256'] and len(t)==n
        assert r['来源'].endswith('/'+quote(TITLES[k])+'.txt#L'+str(i))
    assert [m.start()+1 for m in re.finditer('规划民',raw['2115'][50])]==[96,245]
    assert raw['2248'][58][54:57]==raw['2580'][190][75:78]=='归化民'
    assert w[36].startswith('规划民')and w[42][14:17]=='规划民'
    assert [i for i,x in enumerate(w,1)if '?'in x and 37<=i<=51]==[37,39,41,43]
    assert w[40][83]=='*' and w[48][27:30]=='饮鸡犬'
    b=show(beichao,B,'content/beichao/652460.md').decode().splitlines()
    c=show(sjk,D,'content/9025/652460.md').decode().splitlines()
    assert b[2089]==c[1843] and all(t in b[2089]for t in ('| 590 |',T,'springwood1987','| 完结 |'))
    chapters=[r for r in read(pub/'sources/cloud/chapters-102.csv')if r['编号']=='S0863']
    first=('\n'.join(w[36:44])+'\n').encode()
    second=('\n'.join(w[48:51])+'\n').encode()
    for i,data in enumerate([first,second],1):
        assert data==(q/'分章'/f'{i:03d}.txt').read_bytes()
        assert digest(data)==chapters[i-1]['SHA256']
    body=first+second
    assert body==one(q,'02 *txt').read_bytes()and digest(body)==BOTH
    t=norm(second.decode())
    assert digest(second)==SHA and len(''.join(second.decode().split()))==83 and len(t)==66
    assert not re.search(r'[?*□■�]|https?://|<[^>]+>',second.decode())
    assert second.decode().count('“')==second.decode().count('”')==1
    print('旧页第49、51行等于102第二件',SHA)
    for k,n in maxima.items():
        v=norm(''.join(raw[k]))
        match=SequenceMatcher(None,t,v,autojunk=False).find_longest_match()
        assert match.size==n,k
        if k=='S0796':assert t[match.a:match.a+n]=='水兔子'
    assert '水景' in raw['2237'][122] and '水兔子' in raw['S0796'][117]
    jokes=one(pri,'*/082/S0796/02 *txt').read_bytes()
    assert digest(jokes)=='f05698b43a18b1d17c80fddbaf7aa47316543c5c16a7a5ca7ce1e2a7f082fae5'
    assert jokes.decode().splitlines()[50]==raw['S0796'][117]
    ch,=[r for r in read(pub/'sources/cloud/chapters-082.csv')if r['编号']=='S0796'and int(r['起行'])<=51<=int(r['止行'])]
    assert ch['顺序']=='6'
    print('旧页逐件最长同文',maxima)
    return t

def project(pri,pub,target):
    root=one(pri,'*/*/底稿对照.csv').parent
    tables={p.name:read(p)for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(pri,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(pri,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(pri,'*/*复核/制作候选与排除.csv'))
                       if r['安排'] in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    keys='水景 水兔子 墨氏四兄弟 springwood1987 4650096003 图片也会删 养六畜 六畜饲养 水景小传'.split()+[BOTH[:12],SHA[:12]]
    def hit(r):
        s=norm(' '.join(r.values()))
        return any(q in s for q in keys)
    assert len(tables)==10
    for name,records in tables.items():
        assert not any(hit(r)for r in records),name
    assert {r['卷号']for r in read(pub/'catalog.csv')if hit(r)}=={'2115','2248','2348','2354','2580'}
    idx=one(pri,'*/*总集/底稿索引.csv')
    terms={target[i:i+15]for i in range(len(target)-14)}
    n=0
    for r in read(idx):
        f=idx.parent/r['文件']
        if not f.is_file():continue
        b=f.read_bytes()
        assert digest(b)==r['SHA256']
        n+=1
        s=norm(b.decode('utf-8-sig'))
        assert not any(s[j:j+15]in terms for j in range(len(s)-14)),r['卷号']
    assert n==3523
    print('项目十表未命中，历史总集',n,'件未命中连续15字')

if __name__=='__main__':
    orig,beichao,sjk,pri,pub=map(Path,sys.argv[1:])
    project(pri,pub,source(orig,beichao,sjk,pri,pub))
