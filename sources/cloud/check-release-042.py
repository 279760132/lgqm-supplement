"""核对报刊归属、历史目录和新增行号。可指定 --archive，以及 --sources 旧页仓库 北朝仓库。"""
import argparse
import csv
import hashlib
import re
import subprocess
import unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

root = Path(__file__).resolve().parent


def check(ok, label):
    if not ok:
        raise ValueError(label)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def norm(s):
    return ''.join(x for x in unicodedata.normalize('NFKC', s).casefold() if x.isalnum())


@lru_cache(None)
def records(name):
    with (root/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def indexed(name):
    return {x['编号']: x for x in records(name)}


def parts(key, tag, annex):
    if tag == '013':
        filename = 'ready-annex-013.csv' if annex else 'ready-parts-013.csv'
    else:
        filename = ('annex-' if annex else 'chapters-')+tag+'.csv'
    return [x for x in records(filename) if x['编号']==key]


def folder(archive, tag, key):
    return (archive/tag/'开工' if tag == '013' else archive/tag)/key


def check_links():
    original = indexed('release-033.csv')
    for key in ['2108','2591','2879','2491']:
        old, marker = original[key]['目录'].split('#')
        previous = (root/old).read_text()
        check(f'### {marker}\n' in previous and f'(038.md#{key})' in previous, key)
        check(f'## {key}\n' in (root/'ready/038.md').read_text(), key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--sources', type=Path, nargs=2, metavar=('LGQM','BEICHAO'))
    args = parser.parse_args()
    current = indexed('ready.csv')
    old = indexed('review-025.csv')
    press = indexed('press-025.csv')
    news = indexed('release-042.csv')
    check(set(news)=={'S0786','S0787','S0788','S0789'}, '日报编号')
    check_links()

    @lru_cache(None)
    def source(link):
        m = re.fullmatch(r'https://github.com/([^/]+)/([^/]+)/blob/([0-9a-f]{40})/(.+)',link)
        check(m and (m[1],m[2]) in {('lzjluzijie','lgqm'), ('lzjluzijie','beichao'), ('lispc','lgqm')}, link)
        if m[1]=='lispc':
            if not args.archive:
                return None
            data = (folder(args.archive,'038','S0728')/'对照'/'作者仓五节.txt').read_bytes()
            check(sha(data)=='746994594e5b33220a31d219239c456d7d005a3caa385707ce9d788df3f73023','S0728')
        else:
            repo = args.sources[0 if m[2]=='lgqm' else 1]
            data = subprocess.check_output(['git','-C',repo,'show',m[3]+':'+unquote(m[4])])
        return data.decode('utf-8').splitlines()

    def excerpt(url):
        link, fragment = url.split('#')
        m = re.fullmatch(r'L(\d+)-L(\d+)', fragment)
        check(m and 0 < int(m[1]) <= int(m[2]), fragment)
        a, b = int(m[1]), int(m[2])
        t = source(link) if args.sources else None
        if t is None:
            return a, None
        check(b <= len(t),url)
        return a, t[a-1:b]

    count = 0
    for k,n in news.items():
        check(old[k]['署名']==n['原署名'] and current[k]['署名']==n['现署名'],k)
        check(n['作品']==current[k]['作品'] and n['旧帖号']==press[k]['旧帖号'],k)
        check(old[k]['存本SHA256']==n['选本SHA256']==current[k]['存本SHA256'],k)
        total=int(n['正文段数'])
        if args.archive:
            f=folder(args.archive,'025',k)
            lines=(f/'02 整理正文.txt').read_bytes()
            check(sha(lines)==n['选本SHA256'] and indexed(f/'来源与校记.csv')[k]['署名']==n['原署名'],k)
            check(sha(norm(lines.decode()).encode())==n['归一SHA256'], k)
        if args.sources:
            _,byline=excerpt(n['日报署名定位'])
            check('gwg5201314' in byline[0] and 'thread-4409-' in byline[1],k)
            groups=[]
            for name in ('启明社','日报','路边社'):
                url=n[name+'定位']
                if not url:
                    check(name=='路边社' and k=='S0786', k)
                    continue
                start,t=excerpt(url)
                check(any('thread-'+n['旧帖号']+'-' in x for x in t),k)
                check(any(n['作品'] in x for x in t), k)
                by=[x.split('=',1)[-1].strip() for x in t if x.startswith('| 署名')]
                check(by==(['芒果日报<br/>广州大世界报道'] if k=='S0786' else ['']),k)
                i=int(n[name+'段首'])-start
                group=[norm(re.sub(r'^\|\s*内容\s*=\s*','',t[j])) for j in range(i,i+2*total,2)]
                z=''.join(group)
                check(len(z)==int(n['归一字数']) and sha(z.encode())==n['归一SHA256'],k)
                groups.append(group)
            if args.archive:
                groups.append([norm(x) for x in lines.decode().splitlines() if x.strip()])
            check(all(g==groups[0] for g in groups), k)

    pointers=records('anchors-042.csv')
    check(len(pointers)==201,'新增定位数')
    for x in pointers:
        key,kind,tag=x['编号'],x['类别'],x['核稿批次']
        idx=int(x['顺序'])-1
        if kind!='整稿':
            r=parts(key,tag,kind=='附录')[idx]
        elif tag=='013':
            first=indexed('release-033.csv')[key]
            check(first['核稿批次']==tag,key)
            r={'存本SHA256':first['选本SHA256'],'来源':first['证据位置']}
        else:
            r=indexed(f'review-{tag}.csv')[key]
        check(x['原件SHA256']==(r.get('SHA256') or r['存本SHA256']),key)
        check(x['固定行段'].split('#')[0]==r['来源'].split('#')[0],key)
        _,q=excerpt(x['固定行段'])
        if q is not None:
            check(sha(('\n'.join(q)+'\n').encode())==x['行段SHA256'], key)
            count+=1
        if args.archive:
            d=folder(args.archive,tag,key)
            if kind=='整稿':
                file=d/('整理正文.txt' if tag=='013' else '02 整理正文.txt')
            else:
                file=sorted((d/kind).glob('*.txt'))[idx]
            raw=file.read_bytes()
            z=norm(raw.decode())
            check(sha(raw)==x['原件SHA256'] and sha(z.encode())==x['归一SHA256'] and len(z)==int(x['归一字数']),key)
            if q is not None:
                check(z in norm(''.join(q)),key)
                t=source(x['固定行段'].split('#')[0])
                source_text=norm(''.join(t))
                check(source_text.find(z)==source_text.rfind(z)>=0,key)
    print('四项署名、四条目录迁移及201项来源定位已核对，回验快照行段',count,
          '核授权存本',bool(args.archive))


if __name__=='__main__':
    main()
