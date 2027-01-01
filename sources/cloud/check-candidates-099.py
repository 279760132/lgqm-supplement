"""只读复核四个题录和一个短篇位置。参数为补遗库、原书库、北朝库、同源镜像，另可追加授权存档。"""
from pathlib import Path
import csv,sys,re,subprocess,hashlib,io,difflib
here=Path(__file__).resolve().parent
rev='eb1c02b8c79545877709fcfdd8a5516c9ef077b0'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def raw(root,commit,f):
    return subprocess.check_output(['git','-C',root,'show',commit+':'+f])
def read(root,commit,f):
    return raw(root,commit,f).decode('utf-8-sig')
def digest(b):
    return hashlib.sha256(b).hexdigest()
def clean(s):
    return ''.join(c for c in s if c.isalnum()).casefold()
def sha(lines):
    return digest(('\n'.join(lines)+'\n').encode())
def rows(b):
    return list(csv.reader(io.StringIO(b.decode('utf-8-sig'))))
def create(north,mirror):
    def n(t):return read(north,nr,f'content/beichao/{t}.md').splitlines()
    def m(t):return read(mirror,sr,f'content/9025/{t:06d}.md').splitlines()
    def ref(t,i):return f'https://github.com/lzjluzijie/beichao/blob/{nr}/content/beichao/{t}.md#L{i}'
    d=n(707639);e=n(753128);dd=m(707639);ee=m(753128)
    assert '千字'in d[163]
    a=['原待核行 官坛目录行 题名 辑录署名 官坛帖号 官坛备份入口 Wiki旧址 辑录序 起更 最近更新 历史千字数 辑录定位 镜像辑录行 辑录行SHA256 投票定位 镜像投票行 投票行SHA256'.split()]
    for ln,arc,tid,i,j,p,q in [('85',345,901,420,410,624,608),('92',394,852,320,310,576,560),('95',439,807,242,232,290,274),('',450,795,236,226,300,284)]:
        line=d[i-1]
        seq,title,url,author,start,end,amount=re.fullmatch(r'\| (\d+) \| \[([^\]]+)\]\(([^)]+)\) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|',line).groups()
        assert clean(line)==clean(dd[j-1])
        assert title in e[p-1] and clean(e[p-1])==clean(ee[q-1])
        a.append(list(map(str,[ln,arc,title,author,tid,f'https://lgqmonline.top/thread-{tid}-1-1.html',url,seq,start,end,amount,ref(707639,i),j,sha([line]),ref(753128,p),q,sha([e[p-1]])])))
    return a
def run(pub,book,north,mirror,private=None):
    a=create(north,mirror)
    assert a==rows((here/'candidates-099.csv').read_bytes())
    def n(t):return read(north,nr,f'content/beichao/{t}.md').splitlines()
    def m(t):return read(mirror,sr,f'content/9025/{t:06d}.md').splitlines()
    old=read(book,wr,'data/wikitext/随便写写.txt').splitlines()
    assert '地图制作o囧o'in old[9] and '4975834429'in old[10]
    assert '南京'in old[39] and '江南'in old[60] and '3999242234'in n(613300)[1389]
    assert '前宋覆海遗民'in n(712662)[245] and clean(n(712662)[277])==clean(m(712662)[203])
    assert a[3][2] in n(712662)[277] and a[3][3]==a[4][3]
    t=n(697671);mirrorlines=m(697671)
    assert '东莞义士'in t[9] and '58600449/answer/160208672' in t[13]and '第三条'in t[15]
    assert t[17:32]==mirrorlines[17:32]
    assert len([v for v in t[17:32]if v.strip()])==8
    assert sha(t[17:32])=='b42c5d2d382c59d99718d2f04410a99c74b3aceb7f5695d334ba04a906bb4e19'
    text=''.join(t[17:32]);s=clean(text)
    assert len(''.join(text.split()))==447 and len(s)==391
    def longest(doc):return difflib.SequenceMatcher(None,s,clean(doc),autojunk=False).find_longest_match().size
    assert longest(read(pub,rev,'sources/cloud/text/S0373/manuscript.txt'))==7
    assert longest(read(pub,rev,'content/2025/0510.md'))==4
    x=read(pub,rev,'sources/continued-parts.csv').splitlines()[95]
    assert 'S0092' in x and '532640750'in x and '前言和作者说明'in x
    print('四题辑录、投票、同源镜像及447字转帖行段相符。')
    if private:
        def single(p):
            f,=(private/'library').glob(p)
            return f
        ls=rows(single('*总集/核对/待核.csv').read_bytes())
        full=rows(single('*总集/核对/论坛备份全目.csv').read_bytes())
        for ln,arc,title,author,tid,url,*_ in a[1:]:
            if ln:assert ls[int(ln)-1][:3]==[title,'',url]
            assert full[int(arc)-1][:3]==[tid,title,url]
        f=single('*续收/分书/S0092 */附录/001 *txt')
        assert digest(f.read_bytes())in x and a[1][2]in f.read_text(encoding='utf-8-sig').splitlines()[8]
        assert longest(single('*续校/未完或缺文/2748 */02*txt').read_text(encoding='utf-8-sig'))==3
        print('三处旧待核、四处论坛目录、S0092卷首和2748续校对照相符。')
if __name__=='__main__':
    if not __debug__ or len(sys.argv)not in (5,6):raise SystemExit('python3 check-candidates-099.py 补遗库 原书库 北朝库 同源镜像 [授权存档]')
    run(*map(Path,sys.argv[1:]))
