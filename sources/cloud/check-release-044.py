"""第044批，核对第043批全部未定位区间。可选 --sources LGQM BEICHAO 及 --archive 分批存档。"""
import argparse
import csv
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import unquote

root = Path(__file__).resolve().parent
refs = {'lgqm': 'a4f7b3385a6ddd115abd1633f8e205a67c60076f',
        'beichao': 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    with (root/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def key(r):
    return (r['编号'], r['类别'], int(r['顺序']))


def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFKC',text).casefold() if c.isalnum())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', type=Path)
    p.add_argument('--sources', type=Path, nargs=2, metavar=('LGQM', 'BEICHAO'))
    args = p.parse_args()
    repos = dict(zip(refs, args.sources or []))
    prior = {key(r):r for r in read('anchors-043.csv') if r['归一字数'] != r['命中字数']}
    now = defaultdict(list)
    for r in read('anchors-044.csv'):
        now[key(r)].append(r)
    check(prior.keys() == now.keys() and len(now) == 48, '043余差与044编号')
    stats = Counter()
    corrections = Counter()

    @lru_cache(10)
    def source(repo, path):
        raw = subprocess.check_output(['git','-C',repos[repo],'show',refs[repo]+':'+path])
        lines = raw.decode('utf-8').splitlines()
        text = [norm(x) for x in lines]
        pos = [0]
        for x in text:
            pos.append(pos[-1]+len(x))
        return lines, ''.join(text), pos

    if repos:
        t, _, _ = source('beichao','content/beichao/717918.md')
        check('默问苍天' in t[3857] and '勘误' in t[3861], '作者勘误帖')
        erratum = norm(t[3861])

    for (k,kind,i), old in prior.items():
        tag = old['核稿批次']
        if args.archive:
            d = (args.archive/tag/'开工' if tag=='013' else args.archive/tag)/k
            if kind == '整稿':
                file = d/('整理正文.txt' if tag=='013' else '02 整理正文.txt')
            else:
                file = sorted((d/kind).glob('*.txt'))[i-1]
            raw = file.read_bytes()
            check(sha(raw)==old['原件SHA256'], k)
            z = norm(raw.decode())
            check(sha(z.encode()) == old['归一SHA256'], k)
        needed = set(range(1,int(old['归一字数'])+1))
        for part in old['匹配片段'].split():
            a, _, n = map(int,part.split('/'))
            needed.difference_update(range(a,a+n))
        check(len(needed) == int(old['归一字数'])-int(old['命中字数']), k)
        for r in now[(k,kind,i)]:
            a,b = int(r['选本归一起点']),int(r['选本归一终点'])
            span = set(range(a,b+1))
            check(span and span <= needed, (k,a,b))
            needed -= span
            method = r['方式']
            stats[method] += len(span)
            x,y = int(r['来源归一起点']),int(r['来源归一终点'])
            m = re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([a-f0-9]{40})/(.+)#L(\d+)-L(\d+)', r['固定行段'])
            check(m and refs[m[1]]==m[2] and 0<int(m[4])<=int(m[5]), k)
            check(re.fullmatch('[a-f0-9]{64}',r['行段SHA256']), k)
            if method=='异本实证':
                check(m[1]=='beichao',k)
            else:
                check(r['固定行段'].split('#')[0]==old['固定行段'].split('#')[0],k)
            if method=='图注提示':
                check(x==y==0 and b==a+1 and (not args.archive or z[a-1:b]=='图注'),k)
            else:
                check(0<x<=y and y-x==b-a,k)
            if not repos:
                continue
            t, s, pos = source(m[1],unquote(m[3]))
            lo, hi = int(m[4]),int(m[5])
            check(hi<=len(t) and sha(('\n'.join(t[lo-1:hi])+'\n').encode())==r['行段SHA256'],k)
            if method=='图注提示':
                check(re.search(r'\[\[(image|file):',t[lo-1],re.I),k)
                continue
            check(pos[lo-1] < x <= pos[lo] and pos[hi-1] < y <= pos[hi],(k,x,y))
            if method=='作者勘误':
                check(k=='2771' and lo==hi==1262 and norm(t[lo-1])==erratum,k)
                corrections[s[x-1:y]]+=1
            if args.archive:
                check(s[x-1:y]==z[a-1:b], (k,a,b))
                if method=='异本实证':
                    n=re.search(r'各(\d+)字',r['复核说明'])
                    if k=='2932':
                        check(a==1 and s[y:y+10]==z[b:b+10],k)
                    elif n:
                        q=int(n[1])
                        check(s[x-1-q:y+q]==z[a-1-q:b+q],(k,a,b))
                    else:
                        check(s.count(z[a-1:b])==1,k)
        check(not needed,k)
    if repos:
        check(corrections=={'绥靖':13,'奇良':15,'旅':2},'勘误次数')
    check(stats=={'同页定位':1290,'异本实证':113,'间隔字':22,'图注提示':62,'作者勘误':58},'逐类计数')
    print('37部48项，1545个归一字符全部分类，核来源',bool(repos),'核存稿',bool(args.archive))


if __name__ == '__main__':
    main()
