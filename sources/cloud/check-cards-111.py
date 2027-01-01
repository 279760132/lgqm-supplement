"""2178 第86–88题四处可逆试校。只读003稿、公开对照表和可选的三份 HTML 存本。"""
import argparse
import csv
import hashlib
import html
import re
from pathlib import Path

# 原题，起行，止行，题下现稿散列，试校稿散列，英文页，归一段数，英文段序列散列
CARDS = [
    (86,525,587,'282d428ea4071dd9e8982d172f8c2d444dd0bf3d74152a5bf91604a021423e1b',
     '0d55f77f88dd97e76e8aeb71d23220250319725d17582801bdc51cea136ccb94',
     '20160630205313/https://regimental-standard.com/2016/06/29/captain-catachans-jungle-fighting-tips/',
     23,'1746bfadc17f03454796d911142f061c889b7482580aca83144fe2f969ecbb91'),
    (87,589,619,'44f14930cec14968dfb557c6dd3e012b1e8e20e099d89759648168e5a2881142',
     'a868cf0dbd4bbbdeb223c875244a054dd406088bbaab52667d42e8cfe0ed07fc',
     '20160505090553/https://regimental-standard.com/2016/05/04/on-wings-of-victory/',
     11,'245583a06038b816e4c768e619b0d1bae209e7eee69dfe5e2df1aaa6ae6d59bb'),
    (88,621,647,'f29514da4d2433d4ee8d9c247498a5ef1ab657cf4ac5576e06da511fb0673f46',
     '19c5274d5e5ca9ca09568a7b6294aab9d976925cb61e17b0f73da4b0889e43ad',
     '20160420230633/https://regimental-standard.com/2016/04/20/walk-with-giants/',
     10,'054518e74719a348e4c05282c6df645fdb3f041d91e943b03d75b85c81ac618b'),
]
CHANGES = [
 (1179,535,'张军胜长本人','张军胜队长本人',3,'同题529、547、577、579均有队长，原典亦以职衔介绍'),
 (1248,583,'战斗到即是','战斗刀既是',21,'配发刀具及削土豆的双重用途，照应551和本句后半的也是'),
 (1285,611,'可以报告','可疑报告',8,'对应 dubious reports，舰艇及击沉沿用中文改编'),
 (1318,633,'被碾死死或是','被碾死或是',4,'后接弄残，两个并列后果，按中文叠字去重'),
]


def digest(x):
    return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()


def article(b):
    s = re.search('<section class="entry entry-single">(.*?)<div id="jp-post-flair"',b.decode(),re.S)[1]
    for m in re.finditer(r'<(p|li|h\d)\b[^>]*>(.*?)</\1>',s,re.S):
        para = ' '.join(html.unescape(re.sub('<[^>]+>','',m[2])).split())
        if para:
            yield para


def check_en(n,path,count,expected):
    b = Path(path).read_bytes()
    post,when = {86:(470,'2016-06-29'),87:(301,'2016-05-04'),88:(226,'2016-04-20')}[n]
    assert f'article id="post-{post}"' in b.decode() and f'datetime="{when}T' in b.decode()
    a = list(article(b))
    assert len(a)==count and digest('\n'.join(a))==expected
    a.insert(0,'')
    if n==86:
        for k,para in enumerate([5,7,10,11,15],1):
            assert re.findall(r'\*+',a[para])==['*'*k] and re.match(r'\*+',a[18+k])[0]=='*'*k
        assert 'REDACTED BY ORDER' in a[8] and 'MUNITORUM' in a[8]
        assert 'combat blades' in a[21] and 'potato peelers' in a[21] and '18 hours' in a[23]
    elif n==87:
        assert a[2].count('*')==1 and a[6].count('*')==2 and re.findall(r'\*+',a[10])==['*','**']
        assert 'dubious reports' in a[8] and 'Fear' in a[11]
    else:
        assert 'crushed' in a[4] and a[4].endswith('**.')
        assert a[10].startswith('**') and 'flamer' in a[10] and 'biggest guns' in a[8]


def build(pri, witnesses=None):
    base = Path(pri)/'cloud/003/2178'
    raw = (base/'01 原页.txt').read_bytes()
    body = (base/'02 整理正文.txt').read_bytes()
    assert digest(raw)=='4c7384386290447039efebfb0cc9c91acbcd6642458704d0d28f9aeac4afd8e7'
    assert digest(body)=='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'
    old = ['']+raw.decode().splitlines()
    l = ['']+body.decode().splitlines()
    for k,i in enumerate([539,543,551,555,569],1):
        assert re.findall(r'\*+',l[i])==['*'*k] and l[577+2*k].startswith('注'+'*'*k+'：')
    assert '**=按军务部命令已和谐=**' in l[545] and '18小时' in l[587]
    assert all('张军胜队长' in l[i] for i in [529,547,577,579])
    for call,note,k in [(593,595,'一'),(607,609,'二'),(633,641,'一')]:
        assert '（注'+k+'）' in l[call] and l[note].startswith('注'+k+'：')
    result = {}
    rows = [['母号','题号','旧页行','003行','003起列','原字','试校','英文段','依据','原题SHA256','试校题SHA256','英文存档','英文段序列SHA256']]
    for k,(n,a,b,h1,h2,url,count,h3) in enumerate(CARDS):
        if witnesses:
            check_en(n,witnesses[k],count,h3)
        orig = '\n'.join(l[a:b+1])+'\n'
        assert digest(orig)==h1
        trial = orig
        for p,i,x,y,j,why in CHANGES:
            if a<=i<=b:
                assert x in old[p] and x in l[i] and trial.count(x)==1
                rows.append(['2178',n,p,i,l[i].index(x)+1,x,y,j,why,h1,h2,'https://web.archive.org/web/'+url,h3])
                trial = trial.replace(x,y)
        assert digest(trial)==h2
        result[n]=trial
        for _,i,x,y,_,_ in reversed(CHANGES):
            if a<=i<=b:
                assert trial.count(y)==1
                trial=trial.replace(y,x)
        assert trial==orig
    return result,rows


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pri',type=Path)
    p.add_argument('--html',nargs=3,type=Path,help='第86、87、88题所对英文存档依次传入')
    a=p.parse_args()
    result,rows=build(a.pri,a.html)
    with Path(__file__).with_name('cards-111.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))==[list(map(str,r)) for r in rows]
    print('2178 三题、四处逆校一致，试校非空白字符', [len(''.join(x.split())) for x in result.values()], '已核英文存本',bool(a.html))
