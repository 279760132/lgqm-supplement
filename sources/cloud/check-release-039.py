"""按顺序传入 beichao、lgqm-sjk、lgqm 的 Git 目录。可选 --texts 核验2646、2767、2852三个编号.txt和2767-003.txt附录。"""
from pathlib import Path
from urllib.parse import unquote
from functools import lru_cache
import argparse
import csv
import hashlib
import subprocess
import unicodedata

REFS = ('d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa',
        'd739be8b7104ac65f39880cc9f0e01a2737dcb7a',
        'a4f7b3385a6ddd115abd1633f8e205a67c60076f')


def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC', s).casefold() if c.isalnum())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('beichao', 'sjk', 'wiki'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--cloud', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--texts', type=Path)
    args = parser.parse_args()
    c = args.cloud
    repositories = (args.beichao, args.sjk, args.wiki)

    @lru_cache(None)
    def read(idx, path):
        raw = subprocess.check_output(['git', '-C', str(repositories[idx]), 'show', REFS[idx] + ':' + path])
        return raw.decode('utf-8-sig').splitlines()

    evidence = rows(c / 'release-039.csv')
    books = {r['编号']: r for r in rows(c / 'ready.csv')}
    claims = [
        ('2646', 702523, ('WIKI', '新的百韧城图纸', '互换')),
        ('2646', 703604, ('百仞城东西写反了', '先发个草图', '正式的图')),
        ('2646', 759885, ('实体书下册425页', '50公顷以内', '4.76公顷')),
        ('2646', 794484, ('百仞城用地规划', '2015左右画的')),
        ('2767', 5812, ('有意者可以续写',)),
        ('2767', 5812, ('GPL', '标有出处', '是不是要列出和正文的区别')),
    ]
    check(len(evidence) == 7 and evidence[-1]['编号'] == '2852', '证据数')
    for r in evidence:
        b = books[r['编号']]
        check(b['作品'] == r['作品'] and b['存本SHA256'] == r['选本SHA256'], r['编号'])
    for row, (key, tid, phrases) in zip(evidence, claims):
        check(row['编号'] == key, key)
        for idx, field in enumerate(('出处', '对照')):
            path = f'content/9025/{tid:06}.md' if idx else f'content/beichao/{tid}.md'
            url, rng = row[field].split('#')
            check(url.endswith('/blob/' + REFS[idx] + '/' + path), tid)
            lo, hi = map(int, rng[1:].split('-L'))
            t = read(idx, path)
            text = norm(''.join(t[lo - 1:hi]))
            check(all(norm(term) in text for term in phrases), (tid, rng))
            check(norm(row['证据署名']) in norm(t[4] + ''.join(t[lo - 1:hi])), tid)
    old = {key: read(2, 'data/wikitext/' + books[key]['作品'] + '.txt') for key in ('2646', '2767', '2852')}
    check(all(x in old['2646'][44] for x in ('XXX', '4.76', '5.97', '0.4', '11.13')), '2646')
    check('可以续写' in old['2767'][630], '2767')
    for i, term, field in [(74, '应诗达', '出处'), (78, '昏迷时间', '对照')]:
        check(term in old['2852'][i-1] and unquote(evidence[-1][field]).endswith(
              REFS[2] + '/data/wikitext/' + books['2852']['作品'] + '.txt#L' + str(i)), '2852')
    check('/topic/21457449' in old['2852'][75], '讨论编号')
    for key, batch, count in [('2646', '038', 1), ('2767', '014', 6), ('2852', '022', 3)]:
        parts = [p for p in rows(c / f'chapters-{batch}.csv') if p['编号'] == key]
        check(len(parts) == count, key)
        if args.texts:
            data = (args.texts / (key + '.txt')).read_bytes()
            check(sha(data) == books[key]['存本SHA256'], key)
            lines = data.decode().splitlines(keepends=True)
            for p in parts:
                part = ''.join(lines[int(p['起行'])-1:int(p['止行'])])
                check(sha(part.encode()) == p['SHA256'], (key, p['顺序']))
            if key == '2852':
                check('21457449' not in data.decode(), key)
            for selected, source in {'2646': [(9, 45), (15, 51)], '2852': [(49, 74), (51, 78)]}.get(key, []):
                check(norm(lines[selected-1]) == norm(old[key][source-1]), (key, source))
    annex = next(p for p in rows(c / 'annex-014.csv') if p['编号'] == '2767' and p['顺序'] == '3')
    check(annex['分件名'] == '外传说明和参考', '附录')
    if args.texts:
        data = (args.texts / '2767-003.txt').read_bytes()
        check(sha(data) == annex['SHA256'] and '可以续写' in data.decode().splitlines()[4], '2767附录')
        print('整稿、10个分件与外传说明核对通过')
    print('三部选本、7项出处、双备份与旧页核对通过')


if __name__ == '__main__':
    main()
