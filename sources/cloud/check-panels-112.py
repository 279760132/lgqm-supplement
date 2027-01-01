"""2178 原序78、84 的图注、脚注和试校。离线运行，默认不写文件。"""
import argparse
import csv
import hashlib
import html
import re
from pathlib import Path

CARDS = [
    (78,391,427,988,427,'该研究并不存','该研究并不存在',
     '3f53bbe29b3443785fc60858ed8ceb43902543198277acc9c6efe143de771863',
     'a5015217868837fd219575b4479c84b49fb73db5686e6ec33b23efad0f918c3d',
     '20160529002739/https://regimental-standard.com/2016/05/25/the-emperor-protects/',
     '0e4c62439dcab83d5da1010475a76b9cff0f29cfd9d2a64b27dfb54d32b108f5',
     '第4段与14段第三注，存末单音亦可解释，另列试校'),
    (84,459,523,1068,465,'舞用短句','鼓舞用短句',
     '651b64a91f58f08569bfea252b72af8798107f0a90bf48ba36915048b7dbadef',
     '63da07a0ee3e815a6aa7ed36ec247f43dc8e9f7474f7da6902017c5e2bf142ab',
     '20160809172943/https://regimental-standard.com/2016/07/07/inspirational-quotes-an-officers-guide/',
     '73eb63fcc989549878b602019e8f39048688a1c25f5da868d84f6f00655bb727',
     '原题及第4段，003稿第471行鼓舞人心，题首试补一字'),
]
IMAGES = [
    ('2016/05/flak-annotated.jpg','3d935a1645d34e262403be506f13295caa2c00c55542a2d97e354215a95cff7c'),
    ('2016/07/group-1-copy-31.png','74f7ff50a33772dc97b3af3769a4bc02405326772cd645a4d5a69403c9139e5c'),
    ('2016/07/group-1-copy-41.png','5a7eb3aac592cc6ed044085799e11d4106280469e86f52d2c6d31bb26674d40c'),
]


def sha(x):
    return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()


def verify_en(file,num,checksum):
    s=Path(file).read_text(encoding='utf-8')
    pid,date={78:(348,'2016-05-25'),84:(504,'2016-07-07')}[num]
    assert f'article id="post-{pid}"' in s and f'datetime="{date}T' in s
    z=re.search('<section class="entry entry-single">(.*?)<div id="jp-post-flair"',s,re.S)[1]
    a=['']
    for m in re.finditer(r'<(p|li|h\d)\b[^>]*>(.*?)</\1>',z,re.S):
        t=' '.join(html.unescape(re.sub('<[^>]+>','',m[2])).split())
        if t:
            a.append(t)
    assert sha('\n'.join(a[1:]))==checksum
    src=re.findall('<img [^>]*? src="([^"]+)"',z)
    if num==78:
        assert 'The Emperor Protects' in s and len(a)==15
        assert len(src)==2 and IMAGES[0][0] in src[1]
        assert 'study***' in a[4] and '40' in a[11]
        assert a[13].endswith('****') and '***Study fictional. ****' in a[14]
    else:
        assert 'Inspirational Quotes' in s and len(a)==25
        assert len(src)==8 and all(IMAGES[i][0] in src[i+2] for i in [1,2])
        assert 'inspirational' in a[4] and 'oratory' in a[4]
        assert a[16].startswith('***') and a[18].startswith('****')
        assert 'xenos' in a[19] and 'traitors' in a[20]


def build(pri,pages=None,images=None):
    base=Path(pri)/'cloud/003/2178'
    raw=(base/'01 原页.txt').read_bytes()
    full=(base/'02 整理正文.txt').read_bytes()
    assert sha(raw)=='4c7384386290447039efebfb0cc9c91acbcd6642458704d0d28f9aeac4afd8e7'
    assert sha(full)=='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'
    w=['']+raw.decode().splitlines()
    l=['']+full.decode().splitlines()
    assert '224团的防弹护甲' in w[953] and '224团的防弹护甲' in l[395]
    assert all(x in l[i] for i,x in [(397,'下颌系带'),(399,'肩膀'),(401,'背部'),(403,'手臂'),(419,'40度')])
    assert '调查*' in l[405] and l[425].endswith('****') and l[427].startswith('注*：')
    assert l[467].startswith('**警告') and l[467].endswith('**') and '鼓舞人心' in l[471]
    assert l[497].endswith('”*') and l[499].startswith('注*：')
    assert l[503].endswith('”**') and l[505].startswith('注**：')
    assert l[507].endswith('叛徒时 ＃＃＃')
    assert l[459]=='黑历史八十四' and l[525]=='黑历史八十六' and not any('黑历史八十五' in s for s in l[460:525])
    out={}
    rows=[['母号','原题号','003范围','旧页行','003行','003起列','原字','试校','性质','原题SHA256','试校题SHA256','原典网页','英文段序列SHA256']]
    for idx,(n,a,b,p,i,x,y,u,v,url,h,why) in enumerate(CARDS):
        if pages:
            verify_en(pages[idx],n,h)
        src='\n'.join(l[a:b+1])+'\n'
        assert x in w[p] and x in l[i] and src.count(x)==1 and sha(src)==u
        trial=src.replace(x,y)
        assert sha(trial)==v and trial.replace(y,x)==src
        out[n]=trial
        rows.append([2178,n,f'{a}–{b}',p,i,l[i].index(x)+1,x,y,why,u,v,'https://web.archive.org/web/'+url,h])
    if images:
        assert len(images)==3
        for (_,h),f in zip(IMAGES,images):
            assert sha(Path(f).read_bytes())==h
    return out,rows


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pri',type=Path)
    p.add_argument('--html',type=Path,nargs=2,help='护甲页、军官指南页的存档 HTML')
    p.add_argument('--images',type=Path,nargs=3,help='英文护甲标注图及指南第4、5图')
    a=p.parse_args()
    out,rows=build(a.pri,a.html,a.images)
    with Path(__file__).with_name('panels-112.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))==[list(map(str,r)) for r in rows]
    print('2178 第78、84题逆校一致，试校非空白字符', [len(''.join(s.split())) for s in out.values()], '已核原典',bool(a.html),'已核三图',bool(a.images))
