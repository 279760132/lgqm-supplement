"""第183批。私存根 北朝库根 旧书库根 [原始压缩发帖备份]。不抄录引唱。"""
from pathlib import Path
import csv, gzip, hashlib, html, json, re, subprocess, sys
if not __debug__: raise SystemExit('请启用断言')
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
R='8014a9db5fc09b3957b2b0f187effd97bb3b636eb69b5d9b69a5be8d2c758d01'
posts={7947689:10,7950048:78,7952678:102,7960976:122,7960981:202,7965522:264}
# 第80行去除帖子编辑栏和空白后，各非空正文段在原始 HTML 中的 br 序号及字数
segments=[(3,106),(4,149),(5,36),(6,71),(7,65),(8,26),(9,23),(10,27),(12,47),(13,36),(14,6),(15,12),(16,19),(17,13),(18,16),(21,6),(22,20),(23,6),(27,44),(28,15),(30,37),(32,10),(33,12),(34,22),(38,65),(39,195),(41,17),(43,100),(44,21),(48,54),(49,215),(50,129),(51,10),(52,34),(56,71),(57,51),(58,95),(59,10),(63,89)]
issues={31:'披与批',39:'营与连',41:'旧分两段且首句句末标点异',51:'对白措辞及长短有别',55:'环视动作描写异',57:'旧多发声提示',75:'历与厉',89:'旧多一个的',111:'转头及挪位写法异',115:'旧分两段，合核同',121:'北朝多色及太',131:'北朝多判断词及人物名等',159:'两本同缺闭引，建议按交替问答校闭',165:'北朝多一个你',169:'北朝多一个你'}
def sha(s):return hashlib.sha256(s.encode()if isinstance(s,str)else s).hexdigest()
def norm(s):return ''.join(s.split())
def get(folder,ref):
    return subprocess.check_output(['git','-C',str(folder),'show',ref])
def fetch(g):
    if not g:return {}
    assert sha(g.read_bytes())==R
    with gzip.open(g,'rb')as f:
        for row in f:
            if b'629941' not in row:continue
            d=json.loads(row)
            if str(d['tid'])=='629941':
                return {int(p['pid']):p for p in d['posts']if int(p['pid']) in posts}
    raise AssertionError('未找到原帖')
def verify(v,n,o,g=None):
    md=get(n,N+':content/beichao/629941.md')
    wiki=get(o,O+':data/wikitext/博铺换乘地.txt')
    assert sha(wiki)=='d67341e73613e3467843aa3779d9ca2e32cfac5e8a725a7edba9e9c11c9e7f6e'
    h,=v.glob('library/*/历史底稿/22xx/2239 *.txt')
    d,=v.glob('library/*续校/未完或缺文/2239 */02 正文.txt')
    assert h.read_bytes()==d.read_bytes() and sha(h.read_bytes())=='00e5e0361b43a524779957d097fa67c5b5206166269e1614887b05b313ac7283'
    a=['']+h.read_text().splitlines()
    b=['']+md.decode().splitlines()
    w=['']+wiki.decode().splitlines()
    assert len(a)==172 and w[4]=='xuelindiao' and '629941' in w[10] and '未完结，部分转正' in w[21]
    raw=fetch(g)
    if g:assert set(raw)==set(posts) and len(set(x['uid'] for x in raw.values()))==1
    dates={}
    for pid,hdr in posts.items():
        m=re.fullmatch('xuelindiao 于 (.+) 发表了：',b[hdr])
        assert m
        dates[pid]=m[1]
        if g:assert raw[pid]['post_time']==m[1]
    dest={}
    for i,j in zip([*range(1,132,2),*range(141,172,2)],[x for x in [*range(34,179,2),*range(246,277,2)]if w[x].strip()],strict=True):
        assert norm(a[i])==norm(w[j])
        dest[i]=j
    assert len(dest)==82 and [i for i in dest if a[i].count('“')!=a[i].count('”')]==[159]
    assert a[159][0]=='“' and a[159][-1]=='。' and len(a[159])==16 and a[161].endswith('？”')
    rows=[['编号','条目','发帖署名','发文号','发帖时间','北朝行','原帖br序','旧稿行','旧书库行','旧稿去空白字数','北朝去空白字数','判别','说明','旧稿归一SHA256','北朝归一SHA256']]
    def add(pid,j,z,i,wline,left,right,result,note):
        rows.append(['2239','对照'if i else '声明','xuelindiao',str(pid),dates[pid],str(j),str(z),i,wline,str(len(left))if left else '',str(len(right)),result,note,sha(left)if left else '',sha(right)])
    flat=norm(b[80].split('编辑',1)[1])
    pos=0
    for pid,start,end,source in [(7947689,1,35,12),(7950048,37,117,80),(7960976,119,131,126),(7960981,141,171,206)]:
        groups=[i for i in range(start,end+1,2)if i not in [43,117]]
        if g:
            ch=raw[pid]['content'].split('<br>')
            if pid==7960976:ch=ch[:9]
            rr={i:norm(html.unescape(re.sub('<[^>]*>','',t)))for i,t in enumerate(ch,1)if i>1}
            assert len([x for x in rr.values()if x])==len(groups)
        for q,i in enumerate(groups):
            pair=[i,i+2] if i in [41,115] else [i]
            x=''.join(norm(a[t])for t in pair)
            if pid==7950048:
                z,size=segments[q]
                j=80
                y=flat[pos:pos+size]
                pos+=size
            else:
                j=source+2*q
                z=(4 if pid==7960981 else 3)+q+(pid==7960981 and i>=167)
                y=norm(b[j].split('编辑',1)[-1]if j==12 else b[j])
            if g:assert rr[z]==y,(pid,z)
            assert (x!=y)==(i in issues and i not in [115,159]),i
            add(pid,j,z,'、'.join(map(str,pair)),'、'.join(str(dest[t])for t in pair),x,y,'同'if x==y else '异',issues.get(i,''))
    assert pos==len(flat) and len(rows)==81
    assert sum(r[11]=='异' for r in rows)==13
    assert '部分改编自怀念步兵' in norm(b[112])and '刺杀部分转正' in b[266]and '基本都用了' in b[270]
    for pid,j,note in [(7952678,112,'部分改编来源'),(7965522,270,'回覆266行刺杀部分转正，外出未能续写')]:
        t=norm(b[j])
        if g:
            text=raw[pid]['content'].split('</blockquote>')[-1]
            assert t in norm(html.unescape(re.sub('<[^>]+>','',text)))
        add(pid,j,'','','','',t,'作者说明',note)
    return rows
if __name__=='__main__':
    rows=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('transfer-183.csv').open(encoding='utf-8-sig')as f:
        assert rows==list(csv.reader(f))
    print('2239 OK 80 + 2', 'HTML verified'if len(sys.argv)==5 else 'selected text and mirrors')
