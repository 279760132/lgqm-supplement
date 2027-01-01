"""离线读验。依次传北朝备份、资料库、补遗库、私存库、原书库、四件原始记录JSON。"""
import csv
from difflib import SequenceMatcher
from hashlib import sha256
import html
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

B='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
D='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
P='b1206769b310196eff6f66fba7f2f355d907902d'
O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
TXT='7fc6b2c2bb253ab63c7cef6ed772a786250115e7700d78b2f943b43651b94432'
TITLE='酱油元老的由来'
EXPECTED=[
 (1,10,10902878,'7e7e56c791520f367257e771840ead22b67a8831cbcaec8fdf673b305d7b1ec9'),
 (4,104,10903807,'e891a98480dc85b66e2f9f317c21a39996297248c71d56ab7c892a09259f6285'),
 (5,118,10904671,'390b22561aa6eb74314f405f1abe9cf6badf8384e85721f922ceea89ddab12c2'),
 (6,126,10905518,'55eed2ef53ca8ea357986afa3fd4f78ced0cd86ae6e578f417f922e2e7121629')]

def digest(b):
    return sha256(b).hexdigest()

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())

def show(root,commit,path):
    return subprocess.check_output(['git','-C',str(root),'show',commit+':'+path])

def table(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))

def one(root,pattern):
    f,=root.glob(pattern)
    return f

def original(beichao,sjk,record):
    a=show(beichao,B,'content/beichao/729248.md')
    b=show(sjk,D,'content/9025/729248.md')
    assert digest(a)=='9ce7497d1dc4262548b6a86b2f4679094391cf25bf7d21de2ec0418f2790a384'
    assert digest(b)=='90fb7f2c0a2bc2392dafe9d556a5683e08e840fb97ad88cdd66de804ea795105'
    x,y=a.decode().splitlines(),b.decode().splitlines()
    records=json.loads(record.read_text(encoding='utf-8'))
    for (n,line,pid,sha),r in zip(EXPECTED,records,strict=True):
        assert (r['tid'],r['index'],r['line'],r['pid'],r['author'])==(729248,n,line,pid,'bonex')
        assert digest(r['content'].encode())==r['sha256']==sha
        assert x[line-1]=='bonex 于 '+r['post_time']+' 发表了：'
    assert x[125:144]==y[103:122] and x[127]=='**'+TITLE+'**'
    assert x[123]==x[145]=='---------' and 'bonex' not in x[147]
    assert [i for i in range(130,145)if x[i-1]]==list(range(130,145,2))
    body='\n'.join(x[129:144])+'\n'
    first=re.sub(r'</?strong>|<br>','',records[-1]['content'])
    assert ''.join(html.unescape(first).split())==TITLE+''.join(body.split())
    assert digest(body.encode())==TXT and len(body.encode())==786
    assert len(''.join(body.split()))==257 and len(norm(body))==234
    assert body.count('“')==body.count('”')==2
    assert not re.search(r'[*□■�]|[?？]{2,}|https?://|<[^>]+>',body)
    print('729248 四件原发，末件八段逐字一致',TXT)
    return norm(body)

def compare(pub,pri,old,target):
    cat={r['编号']:r for r in table(show(pub,P,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in table(show(pub,P,'production/list.csv'))}
    assert 'S0861' not in jobs and jobs['N0097']['已生成音频']=='是'
    assert cat['S0345']['分类']=='E' and not cat['S0345']['存本SHA256']
    assert not any(TITLE in r['作品'] or r['版本指纹']==TXT[:12] for r in jobs.values())
    maxima={'2069':6,'2416':5,'2529':4,'2819':5,'2820':4,'2821':4,'2822':4,
            'N0097':4,'2641':4,'2911':4,'S0768':3,'2043':7,'S0674':3,'2741':5}
    for k,m in maxima.items():
        if k=='2819':
            data=show(old,O,'data/wikitext/酱油元老的一天.txt')
            assert digest(data)=='fa5b091eb1f4f200e779fa78d368bf27dd2295372494ca88fc93ac271f6f2188'
        elif k in {'2529','2821'}:
            data=one(pri,'*/*编校/*/'+k+' */02 *txt').read_bytes()
        elif k=='S0768':
            data=one(pri,'*/082/S0768/02 *txt').read_bytes()
            assert '（****）和（******）' in data.decode().splitlines()[20]
        else:
            data=show(pub,P,'sources/cloud/text/'+k+'/manuscript.txt')
        if k!='2819':assert digest(data)==cat[k]['存本SHA256']
        assert SequenceMatcher(None,target,norm(data.decode()),autojunk=False).find_longest_match().size==m,k
    print('同题材、同署及相关十四稿最长连续同文',maxima)

def project(pri,target):
    read=lambda p:table(p.read_bytes())
    root=one(pri,'*/*/底稿对照.csv').parent
    tables={p.name:read(p) for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(pri,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(pri,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(pri,'*/*复核/制作候选与排除.csv'))
                       if r['安排'] in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    words='bonex zimingzhang 酱油元老 克苏鲁 调查员 南海酱醋厂 729248 10905518 白学佳'.split()+[TXT[:12]]
    for name,records in tables.items():
        for r in records:
            s=norm(' '.join(r.values()))
            assert not any(q in s for q in words),name
    assert len(tables)==10
    idx=one(pri,'*/*总集/底稿索引.csv')
    windows={target[i:i+15] for i in range(len(target)-14)}
    n=0
    for r in read(idx):
        p=idx.parent/r['文件']
        if not p.is_file():continue
        data=p.read_bytes()
        assert digest(data)==r['SHA256']
        n+=1
        s=norm(data.decode('utf-8-sig'))
        assert not any(s[j:j+15] in windows for j in range(len(s)-14)),r['卷号']
    assert n==3523
    print('项目历史十表无命中，总集实存',n,'件无连续15字命中')

if __name__=='__main__':
    beichao,sjk,pub,pri,old,record=map(Path,sys.argv[1:])
    t=original(beichao,sjk,record)
    compare(pub,pri,old,t)
    project(pri,t)
