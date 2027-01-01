"""2395 卷首五段。只读历史档与指定提交，试校本不覆盖原件。"""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
import unicodedata

PREF='bc991e31c56c43112a0ede18f6d72626c65d6214'
WREF='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PAGE='f828025bf3511026d5d8f8a9e030d48351649075a1683872b65d9220786503b8'
ARCHIVE='e29da0ee2a00b9232385b656fe5d90de4e075d9383cb33e21d08acfbf32296f0'
PART='0fa5b53f8d6b885504754b2955ebc5315f84c971074e54b92b8ba01cb62e1f3c'
TRIAL='a4b5e426b31f54d89977a15298c9fc874ff487c6981ff5e09fb7b305eecbad9c'


def h(b):
    return sha256(b).hexdigest()


def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())


def one(root,pattern):
    file,=root.glob(pattern)
    return file


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def git(root,ref,name):
    return subprocess.check_output(['git','-C',str(root),'show',ref+':'+name])


def public(pub,name):
    return list(csv.DictReader(io.StringIO(git(pub,PREF,name).decode('utf-8-sig'))))


def build(pri,original):
    page=git(original,WREF,'data/wikitext/张计谋选集.txt')
    assert h(page)==PAGE
    w=['']+page.decode().splitlines()
    assert '革命球' in w[10] and '5207933576' in w[11] and '未完结' in w[26]
    assert w[1]=='{{同人作品版权声明}}'
    assert not re.search(r'版权|原创|作者|改编|许可|授权|转载|禁止|本人|注明出处|署名', '\n'.join(w[2:]))
    assert w[37]=='<blockquote>' and w[52]=='</blockquote>'
    assert w[55]=='==《澳宋四百年》==' and w[177]=='==《过明论》=='
    raw=('\n'.join(w[40:49]).replace("'"*3,'')+'\n').encode()
    assert raw==one(Path(pri),'*/*续校/*/2395 */01*.txt').read_bytes() and h(raw)==PART
    assert len(raw)==657 and len(''.join(raw.decode().split()))==216
    assert not re.search(r'[*□■�]|[?？]{2,}|https?://|<[^>]+>',raw.decode())
    assert raw.decode().splitlines()[4][8]=='墊'
    trial=raw.decode().replace('墊','塾')
    assert h(trial.encode())==TRIAL and trial.replace('塾','墊').encode()==raw
    return raw.decode(),trial


def positions(pri,original):
    raw,trial=build(pri,original)
    a=raw.splitlines()
    b=trial.splitlines()
    pages=git(original,WREF,'data/wikitext/张计谋选集.txt').decode().splitlines()
    rows=[['编号','原段','旧页行','卷首行','非空白字符','内容说明','处理','旧页行SHA256','卷首行SHA256','试校行SHA256','原页']]
    url='https://github.com/lzjluzijie/lgqm/blob/'+WREF+'/data/wikitext/张计谋选集.txt#L'
    for j,what in enumerate(['姓名、字、籍贯','时代与身份','家世、落第、赴临高','著述书目','北伐、组团、平乱']):
        n=40+2*j
        note=['仅去姓名粗体标记','原字保留','第9位墊试作塾，原字留存','五题与省略号均保留，题内有歌字，不含引唱','原字保留'][j]
        rows.append(['2395-01',j+1,n,j*2+1,len(''.join(a[j*2].split())),what,note,
                     h(pages[n-1].encode()),h(a[j*2].encode()),h(b[j*2].encode()),url+str(n)])
    return rows


def verify(pri,original,pub):
    raw,trial=build(pri,original)
    with Path(__file__).with_name('zhang-114.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))==[list(map(str,r)) for r in positions(pri,original)]
    nr,=[r for r in public(pub,'sources/cloud/author-081.csv') if r['编号']=='2395']
    assert nr['题署']=='革命球' and nr['同署题数']==nr['同署发言数']=='0'
    rr,=[r for r in public(pub,'sources/cloud/rights-names-100.csv') if r['署名']=='革命球']
    assert rr['发文数']=='0'
    pri=Path(pri)
    source=[r for r in public(pub,'sources/cloud/ranges-039.csv') if r['编号']=='2395']
    assert len(source)==3
    for idx,prefix in enumerate(('01','02','09')):
        b=one(pri,f'*/*续校/*/2395 */{prefix}*.txt').read_bytes()
        assert h(b) in source[idx].values()
    target=norm(raw)
    assert len(target)==175
    hits=[]
    index=one(pri,'*/*总集/底稿索引.csv')
    # 先筛查罕见的15字连续段，按篇核完整归一命中。
    needles=re.compile('|'.join(re.escape(target[i:i+15])for i in range(len(target)-14)))
    n=0
    for r in read(index):
        path=index.parent/r['文件']
        if not path.is_file():
            continue
        n+=1
        data=path.read_bytes()
        assert h(data)==r['SHA256']
        z=norm(data.decode('utf-8-sig'))
        if needles.search(z):
            hits.append((r['卷号'],r['原序'],z.find(target),h(data)))
    assert n==3523 and hits==[('2395','1',0,ARCHIVE)],hits
    root=one(pri,'*/*/底稿对照.csv').parent
    tables={p.name:read(p) for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(pri,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(pri,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=read(one(pri,'*/*复核/制作候选与排除.csv'))
    tables['补遗']=public(pub,'catalog.csv')
    tables['制作总表']=public(pub,'production/list.csv')
    words='张计谋 张树人 澳宋四百年 过明论 福建云霄县人 梦崖山南亡人 械兵武略策 论马恩道人 革命球 5207933576'.split()
    words.extend(z[:12] for z in [PAGE,PART,ARCHIVE,TRIAL])
    matches={}
    for name,records in tables.items():
        for r in records:
            z=norm(' '.join(r.values()))
            k=r.get('编号',r.get('卷号',''))
            if k=='2395' or any(t in z for t in words):
                matches.setdefault(name,set()).add(k)
                if name=='制作总表':
                    assert r['已生成音频']=='未见' and r['可开始制作']=='待核'
    assert matches=={'补遗':{'2395','2667'},'制作总表':{'2395'}},matches
    print('卷首五段216字，逆校一致。11表及制作总表已核。总集实存',n,'件，连续15字匹配仅2395原序1。')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('pri','original','pub'):
        p.add_argument(name,type=Path)
    verify(**vars(p.parse_args()))
