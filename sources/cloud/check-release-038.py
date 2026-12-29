"""依次传入 beichao、lgqm-sjk、lgqm 三个 Git 目录。可选 --texts 读取本地 编号.txt。"""
from pathlib import Path
import argparse
import csv
import hashlib
import re
import subprocess
import unicodedata
from urllib.parse import unquote

BASE = ('d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa',
        'd739be8b7104ac65f39880cc9f0e01a2737dcb7a',
        'a4f7b3385a6ddd115abd1633f8e205a67c60076f')


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC', s).casefold() if c.isalnum())


def verify(test, name):
    if not test:
        raise ValueError(name)


def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def git(repo, ref, path):
    data = subprocess.check_output(['git', '-C', str(repo), 'show', ref + ':' + path])
    return data.decode('utf-8-sig').splitlines()


def clean(s):
    s = re.sub('<[^>]+>', '', s)
    return norm(s.replace(chr(92), '').replace('{:5_128:}', ''))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('beichao', 'sjk', 'wiki'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--cloud', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--texts', type=Path)
    args = parser.parse_args()
    c = args.cloud
    evidence = rows(c / 'release-038.csv')
    base = {r['编号']: r for r in rows(c / 'release-033.csv')}
    works = {'2108': [3, 50], '2491': [7, 7, 64, 7], '2591': [10, 61],
             '2879': [33, 47, 60, 84, 95, 33, 118]}
    verify(len(evidence) == 15, '署名段数')
    for k, bylines in works.items():
        prior = base[k]
        path = unquote(prior['证据位置']).split(BASE[2] + '/')[1].split('#')[0]
        wiki = git(args.wiki, BASE[2], path)
        group = [r for r in evidence if r['编号'] == k]
        verify(len(group) == len(bylines), k)
        if args.texts:
            raw = (args.texts / (k + '.txt')).read_bytes()
            verify(hashlib.sha256(raw).hexdigest() == prior['选本SHA256'], k)
            lines = raw.decode().splitlines(keepends=True)
        end = 0
        for i, (item, attribution) in enumerate(zip(group, bylines), 1):
            author = item['该段署名']
            verify(item['作品'] == prior['作品'] and int(item['署名段序']) == i, k)
            verify(author in wiki[attribution-1], (k, i, author))
            url, anchor = unquote(item['旧页对照']).split('#')
            verify(url.endswith(BASE[2] + '/' + path), k)
            first, last = map(int, anchor[1:].split('-L'))
            source = [wiki[j-1] for j in range(first, last+1) if not (k == '2108' and j == 52)]
            normalized = clean(''.join(source))
            start, stop = int(item['选本起行']), int(item['选本止行'])
            verify(start == end + 1 and stop >= start, (k, i))
            end = stop
            if args.texts:
                block = ''.join(lines[start-1:stop])
                verify(hashlib.sha256(block.encode()).hexdigest() == item['分段SHA256'], (k, i))
                verify(len(''.join(block.split())) == int(item['非空白字符']), (k, i))
                verify(norm(block) == normalized, (k, i, '旧页对照'))
            if k == '2108' and i == 2:
                verify('WIKI编辑的题目' in wiki[51], '侧记拟题')
            if k == '2591':
                verify('续写' in wiki[60] and '4952524652' in wiki[10], k)
            if k == '2879':
                verify('默认作者' in wiki[32] and '2584557997' in wiki[10], k)
            if not item['旧备份']:
                verify(k in ('2591', '2879') or (k == '2108' and i == 2), k)
                continue
            for idx, field, repo in [(0, '发文依据', args.beichao), (1, '旧备份', args.sjk)]:
                post, rng = item[field].split('#')
                loc = post.split(BASE[idx] + '/')[1]
                a, b = map(int, rng[1:].split('-L'))
                t = git(repo, BASE[idx], loc)
                verify(t[a-1].startswith(author + ' 于 '), (k, field))
                if k == '2108':
                    verify('tid=16776' in wiki[8] and 'tid=16776' in t[b-25], k)
                    verify(clean(''.join(t[b-21:b])) == normalized and len(normalized) == 828, k)
                if k == '2491':
                    part = clean(''.join(source[5 if i == 3 else 3:]))
                    verify(len(part) == [217, 115, 150, 206][i-1] and part in clean(''.join(t[a-1:b])), (k, i))
        if args.texts:
            verify(end == len(lines), (k, '末行'))
    meta = next(r for r in rows(c.parent / 'forum-chapters.csv') if r['编号'] == 'S0152')
    verify(meta['署名'] == 'QDD' and meta['章节号或发文号'] == '532286027', 'S0152')
    if args.texts:
        raw = (args.texts / 'S0152.txt').read_bytes()
        verify(hashlib.sha256(raw).hexdigest() == meta['校读分件 SHA-256'], 'S0152')
        lines = raw.decode().splitlines()
        verify('华东锐评' in lines[0] and '知哉' in lines[0] and lines[2].startswith('本刊按')
               and '非商业转载' in lines[2] and '1678年10月01日' in lines[4] and '沈雨晴' in lines[80], 'S0152')
        print('四份整稿和15个署名段指纹、旧页归一比对及S0152上下文通过')
    print('四部15段署名、双存档发文及S0152原帖题录核验通过')


if __name__ == '__main__':
    main()
