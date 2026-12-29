"""第050批旧页、北朝回帖和第013批分段复验。仅用批前存档，不假设批次结束后的达标数量。"""
import argparse
import csv
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import unquote

here = Path(__file__).resolve().parent
refs = {'lzjluzijie/lgqm':'a4f7b3385a6ddd115abd1633f8e205a67c60076f',
        'lzjluzijie/beichao':'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'}
counts = {'2759':7,'2033':3,'2679':3,'2858':4,'2359':2,'2456':3,'2658':3,'2754':1,'2228':1}
def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(s):
    return sha256(s.encode()).hexdigest()

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())

def clean(s):
    return norm(re.sub('<[^>]*>|https?://[^ ]+ ', '', s).replace('{{Quote|','').replace('}}',''))

def span(ls, a, b):
    check(1<=a<=b<=len(ls),'行段越界')
    return '\n'.join(ls[a-1:b])+'\n'

@lru_cache(None)
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))

@lru_cache(None)
def source(root, rev, filename):
    raw = subprocess.check_output(['git','-C',root,'show',rev+':'+filename])
    return raw.decode().splitlines()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud', type=Path, default=here)
    parser.add_argument('--sources',nargs=2,metavar=('LGQM','BEICHAO'))
    parser.add_argument('--library',type=Path,help='获准读取的历史书库根目录')
    args = parser.parse_args()
    cloud = args.cloud
    roots = dict(zip(refs,args.sources or ()))
    verified = 0
    @lru_cache(None)
    def verify(link,digest):
        nonlocal verified
        m = re.fullmatch(r'https://github\.com/([^/]+/[^/]+)/blob/([0-9a-f]{40})/([^#]+)#L(\d+)-L(\d+)',link)
        check(m and re.fullmatch('[0-9a-f]{64}',digest),link)
        repo,rev,path,a,b = m.groups()
        a,b = int(a),int(b)
        check(refs.get(repo)==rev and 0<a<=b,link)
        if roots:
            data = source(roots[repo],rev,unquote(path))
        else:
            return None
        text = span(data,a,b)
        check(sha(text)==digest,link)
        verified += 1
        return text

    prior = {x['编号']:x for x in rows(cloud/'release-033.csv')}
    evidence = rows(here/'release-050.csv')
    check(len(evidence)==len(counts) and {x['编号'] for x in evidence}==set(counts),'证据范围')
    raw = {}
    for item in evidence:
        k = item['编号']
        old = prior[k]
        check(item['批前选本SHA256']==old['选本SHA256'] and item['作品']==old['作品'] and
              item['批前署名']==old['署名'] and old['核稿批次']=='013',k+'书目')
        check(old['公开范围']=='仅公开书目' and not old['正文入口'] and item['公开核定']=='仅书目，未核得整篇异站转载许可',k+'公开范围')
        for col in '一二三四五六':
            link,h = item['证据'+col],item['行段'+col+'SHA256']
            if link or h:
                raw[k,col] = verify(link,h)
    check(len(raw)==42,'定位数')
    pieces = defaultdict(list)
    for item in rows(cloud/'ready-parts-013.csv'):
        pieces[item['编号']].append(item)
    appendix = defaultdict(list)
    for item in rows(cloud/'ready-annex-013.csv'):
        appendix[item['编号']].append(item)
    @lru_cache(None)
    def history(k,n):
        f, = args.library.glob('*续校/*/'+k+' */0'+str(n)+'*.txt')
        return f.read_bytes()
    skips = defaultdict(set)
    supplements = rows(here/'notes-050.csv')
    check(len(supplements)==10,'附记数量')
    coverage = set()
    for item in supplements:
        k,n = item['编号'],int(item['历史件'])
        a,b = int(item['历史起行']),int(item['历史止行'])
        check(k in counts and n in (1,2,3) and 0<a<=b and item['定位'],k+'附记')
        coverage.add((k,n,a,b))
        for col in ('历史件SHA256','历史行段SHA256','归一SHA256'):
            check(re.fullmatch('[0-9a-f]{64}',item[col]),k+col)
        text = verify(item['旧页定位'],item['旧页行段SHA256'])
        if roots:
            check(sha(clean(text))==item['归一SHA256'],k+'附记归一')
        if n==3:
            check(len(appendix[k])==1 and item['历史件SHA256']==appendix[k][0]['SHA256'],k+'原附录')
        if n==2:
            skips[k].update(range(a,b+1))
        if args.library:
            body = history(k,n)
            check(sha256(body).hexdigest()==item['历史件SHA256'],k+'历史件')
            excerpt = span(body.decode().splitlines(),a,b)
            check(sha(excerpt)==item['历史行段SHA256'] and sha(norm(excerpt))==item['归一SHA256'] and
                  len(''.join(excerpt.split()))==int(item['非空白字符']),k+'附记原稿')
    check(coverage=={('2759',2,1,1),('2033',2,147,147),('2679',2,1,9),('2679',2,51,55),
                     ('2679',2,109,115),('2359',3,1,1),('2754',1,1,3),('2228',1,1,1),
                     ('2228',2,39,41),('2228',3,1,1)},'附记覆盖')
    groups = defaultdict(list)
    for item in rows(here/'boundaries-050.csv'):
        groups[item['编号']].append(item)
    check(set(groups)==set(counts),'分段范围')
    for k,parts in groups.items():
        old = prior[k]
        check(len(pieces[k])==1 and old['选本SHA256']==pieces[k][0]['SHA256'],k+'013选本')
        check(len(appendix[k])==int(old['附录复验数'])==int(k in ('2359','2228')),k+'原附录')
        if args.library:
            src = history(k,2).decode().splitlines()
            manuscript = '\n\n'.join(x for i,x in enumerate(src,1) if x and i not in skips[k])+'\n'
            if k=='2228':
                status, = [x for x in rows(cloud/'quotes-013.csv') if x['编号']==k]
                check(sha(manuscript)==status['基线SHA256'] and old['选本SHA256']==status['整理SHA256'],k+'引号校前')
            else:
                check(sha(manuscript)==old['选本SHA256'],k+'还原选本')
        pos = 1
        seq = Counter()
        for item in parts:
            category = item['类别']
            seq[category] += 1
            check(seq[category]==int(item['序号']) and item['013选本SHA256']==old['选本SHA256'],k)
            left,right = int(item['013起行']),int(item['013止行'])
            check(left==pos and left<=right and item['署名'].startswith(old['署名']),k+'行序')
            pos = right+2
            check(re.fullmatch('[a-f0-9]{64}',item['归一SHA256']) and re.fullmatch('[a-f0-9]{64}',item['行段SHA256']),k+'指纹')
            url = item['旧页定位']
            check(url.endswith('#L'+item['旧页起行']+'-L'+item['旧页止行']),k+'旧页')
            check(url.split('#')[0]==pieces[k][0]['来源'].split('#')[0],k+'来源')
            section = verify(url,item['旧页行段SHA256'])
            if roots:
                if k=='2679' and left==39:
                    ls = section.splitlines()
                    section = span(ls,1,1)+span(ls,13,63)
                check(len(clean(section))==int(item['归一字符']) and sha(clean(section))==item['归一SHA256'],k+'旧页归一')
            if args.library:
                excerpt = span(manuscript.splitlines(),left,right)
                if k!='2228':
                    check(len(''.join(excerpt.split()))==int(item['非空白字符']) and sha(excerpt)==item['行段SHA256'],k+'行段')
                else:
                    check(item['行段SHA256']==old['选本SHA256'],k+'校后指纹')
                check(len(norm(excerpt))==int(item['归一字符']) and sha(norm(excerpt))==item['归一SHA256'],k+'归一')
        check(seq=={'正文':counts[k], '附录':3 if k=='2658' else 0} or
              (k!='2658' and seq=={'正文':counts[k]}),k+'分类')
        check(pos-2==int(pieces[k][0]['止行']),k+'013篇末')
        check(sum(int(x['非空白字符']) for x in parts)==int(pieces[k][0]['非空白字符']),k+'字数')
    if roots:
        a,b = raw['2228','三'].splitlines(),raw['2228','四'].splitlines()
        check([a[i].strip("'") for i in (3,5,7)]==[b[i] for i in (4,6,8)],'2228作者补设定')
        check(raw['2033','二'].splitlines()[-1]==raw['2033','三'].splitlines()[-1],'2033完结说明')
        check('WIKI' in raw['2033','五'] and 'liutom2' in raw['2033','五'],'2033授权对象')
        check(all(name in raw['2658',col] for name,col in zip(('Zefyros','Andrewhl','汉家天子使'),'二三四')),'2658引帖署名')
    print('050复核9项42处来源、013旧稿30段、附记10处。'+
          (f'实核{verified}个不同来源行段。' if roots else '已检查公库元数据。')+
          ('另核九份历史原稿及相关卷首、附录。' if args.library else ''))

if __name__=='__main__':
    main()
