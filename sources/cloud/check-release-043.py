"""核验第043批来源定位。默认核对公开索引，另传 --sources LGQM BEICHAO 和 --archive 分批存稿根目录可比对原件。"""
import argparse
import csv
import hashlib
import re
import subprocess
import unicodedata
from collections import defaultdict, Counter
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

base=Path(__file__).resolve().parent
refs={'lgqm':'a4f7b3385a6ddd115abd1633f8e205a67c60076f',
      'beichao':'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'}


def check(ok,k):
    if not ok:
        raise ValueError(k)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def norm(s):
    return ''.join(x for x in unicodedata.normalize('NFKC',s).casefold() if x.isalnum())


@lru_cache(None)
def load(name):
    with (base/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def key(r):
    return r['编号'],r['类别'],int(r['顺序'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--archive',type=Path)
    args=p.parse_args()
    repos=dict(zip(refs,args.sources or []))

    @lru_cache(12)
    def fetch(name,path):
        raw=subprocess.check_output(['git','-C',repos[name],'show',refs[name]+':'+path])
        t=raw.decode().splitlines()
        offsets=[0]
        pieces=[]
        for line in t:
            z=norm(line)
            pieces.append(z)
            offsets.append(offsets[-1]+len(z))
        return t,''.join(pieces),offsets

    old={key(r) for r in load('anchors-042.csv')}
    entries=defaultdict(list)
    for r in load('anchors-043.csv'):
        entries[key(r)].append(r)
    check(len(entries)==213 and not entries.keys() & old,'重复编号或定位数')
    ready={r['编号']:r for r in load('ready.csv')}
    gaps=0
    for (k,kind,i),group in entries.items():
        tag=group[0]['核稿批次']
        if kind=='整稿':
            original=ready[k]
        else:
            filename=(('ready-parts-' if kind=='分章' else 'ready-annex-') if tag=='013'
                      else ('chapters-' if kind=='分章' else 'annex-'))+tag+'.csv'
            original,=[x for x in load(filename) if x['编号']==k and int(x['顺序'])==i]
        fingerprint=original.get('SHA256') or original['存本SHA256']
        if args.archive:
            d=(args.archive/tag/'开工' if tag=='013' else args.archive/tag)/k
            if kind=='整稿':
                part=d/('整理正文.txt' if tag=='013' else '02 整理正文.txt')
            else:
                part=sorted((d/kind).glob('*.txt'))[i-1]
            raw=part.read_bytes()
            check(sha(raw)==fingerprint,k)
            body=raw.decode().splitlines()
        incomplete=False
        nextline=1
        for row in group:
            check(row['原件SHA256']==fingerprint and tag==row['核稿批次'],k)
            first,last=int(row['选本起行']),int(row['选本止行'])
            check(first==nextline and last>=first,k)
            nextline=last+1
            m=re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([a-f0-9]{40})/(.+)#L(\d+)-L(\d+)',row['固定行段'])
            check(m and m[2]==refs[m[1]],k)
            lo,hi=int(m[4]),int(m[5])
            check(0<lo<=hi,k)
            size=int(row['归一字数'])
            if args.archive:
                z=norm(''.join(body[first-1:last]))
                check(len(z)==size and sha(z.encode())==row['归一SHA256'],k)
            if repos:
                lines,s,offset=fetch(m[1],unquote(m[3]))
                check(hi<=len(lines) and sha(('\n'.join(lines[lo-1:hi])+'\n').encode())==row['行段SHA256'],k)
            count=0
            end=0
            for code in row['匹配片段'].split():
                x,y,n=map(int,code.split('/'))
                check(end<x and y>0 and n>0 and x+n-1<=size,k)
                end=x+n-1
                count+=n
                if repos:
                    check(offset[lo-1]<y and y+n-1<=offset[hi],k)
                    if args.archive:
                        check(s[y-1:y-1+n]==z[x-1:x-1+n],(k,kind,i,x))
            check(0<count==int(row['命中字数'])<=size,k)
            incomplete |= count<size
        if args.archive:
            check(nextline==len(body)+1,k)
        gaps+=incomplete
    check(gaps==48 and len(set(k for k,_,_ in entries))==123,'对照统计')
    check(Counter(k[1] for k in entries)=={'整稿':88,'分章':84,'附录':41},'原件类别')
    print('123部，213项，归一全覆盖165项，局部定位48项，回验来源',bool(repos),'回验存稿',bool(args.archive))


if __name__=='__main__':
    main()
