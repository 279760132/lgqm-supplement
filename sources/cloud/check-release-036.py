"""按顺序传入 beichao、lgqm-sjk、lgqm 三个 Git 目录。可用 --texts 额外校验六份 编号.txt。"""
from pathlib import Path
from functools import lru_cache
from difflib import SequenceMatcher
import argparse
import csv
import hashlib
import subprocess
import unicodedata

COMMITS = ('d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa',
           'd739be8b7104ac65f39880cc9f0e01a2737dcb7a',
           'a4f7b3385a6ddd115abd1633f8e205a67c60076f')


def table(p):
    with p.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def verify(test, name):
    if not test:
        raise ValueError(name)


def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFKC', text).casefold() if c.isalnum())


def span(lines, start, end):
    return norm(''.join(lines[start-1:end]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('beichao', 'sjk', 'wiki'):
        p.add_argument(name, type=Path)
    p.add_argument('--cloud', type=Path, default=Path(__file__).resolve().parent)
    p.add_argument('--texts', type=Path)
    a = p.parse_args()
    records = table(a.cloud / 'release-036.csv')
    prior = {r['编号']: r['选本SHA256'] for r in table(a.cloud / 'release-033.csv')}
    pending = next(r for r in table(a.cloud / 'pending-027.csv') if r['编号'] == '2378')
    facts = {
        '2060': (779270, 1310, 1338, 1214, 1240, '知乎', '感谢搬运'),
        '2715': (679365, 536, 556, 520, 536, '公众号', '重开再转'),
        '2263': (16956, 1152, 1170, 1050, 1066, 'WIKI', '标个名就行'),
        '2378': (683200, 548, 582, 508, 536, 'WIKI', '中间梁存厚那段就不要收录了'),
        '2905': (793967, 104, 120, 94, 106, '公众号', '好啊'),
    }
    facts['2296'] = facts['2378']
    verify(len(records) == 6 and set(facts) == {r['编号'] for r in records}, '编号')

    @lru_cache(maxsize=24)
    def read(idx, path):
        raw = subprocess.check_output(['git', '-C', str((a.beichao, a.sjk, a.wiki)[idx]),
                                       'show', COMMITS[idx] + ':' + path])
        return raw.decode('utf-8-sig').splitlines()

    def post(n, old=0):
        return read(old, f'content/9025/{n:06}.md' if old else f'content/beichao/{n}.md')

    for r in records:
        key = r['编号']
        sha = r['核查版本SHA256']
        verify(sha in pending.values() if key == '2378' else sha == prior[key], key)
        n, lo, hi, oldlo, oldhi, ask, reply = facts[key]
        for idx, first, end, field in [(0, lo, hi, '原帖证据'), (1, oldlo, oldhi, '旧备份')]:
            t = post(n, idx)
            x = span(t, first, end)
            verify(norm(ask) in x and norm(reply) in x and norm(r['署名']) in x, key)
            verify(COMMITS[idx] in r[field] and r[field].endswith(f'/{n:06}.md#L{first}-L{end}' if idx
                   else f'/{n}.md#L{first}-L{end}'), key)
    verify('转呗' in post(793020)[155] and '公众号' in post(793020)[133], '讲话')
    verify('暂时弃用' in post(683200)[227] and len(span(post(683200), 230, 246)) == 889, '弃段')
    y = post(758549)
    upper, lower = span(y, 846, 896), span(y, 904, 966)
    verify(upper == span(y, 2480, 2530) and len(upper) == 2526, '上篇')
    verify(lower == span(y, 2674, 2736) and len(lower) == 2846, '下篇')
    verify('2018-7-9' in y[841] and '2018-7-10' in y[899], '重开后发文日期')
    w = read(2, 'data/wikitext/一天系列.txt')
    t = post(779270)
    verify('2018-12-18' in t[1309] and '2019-2-5' in t[1455] and '2019-3-3' in t[1645], '日期')
    changed = span(t, 1648, 2036)
    changed = changed[changed.index('4流浪的终点'):]
    for source, other in [(754, 1668), (1084, 1998)]:
        old, new = norm(t[other-1]), norm(w[source-1])
        verify(old != new and changed.count(old) == 1, source)
        changed = changed.replace(old, new)
    verify(len(changed) == 9959, '第四篇')
    print('六项答复、重开版、两处异文和弃段证据通过')
    if not a.texts:
        return
    for r in records:
        k = r['编号']
        raw = (a.texts / (k + '.txt')).read_bytes()
        verify(hashlib.sha256(raw).hexdigest() == r['核查版本SHA256'], k)
        lines = raw.decode('utf-8-sig').splitlines()
        if k == '2060':
            verify(changed == span(lines, 549, 938), k)
            sixth = span(lines, 939, 1033)
            verify(len(sixth) == 3261 and sixth in span(t, 1466, 1560), k)
        elif k == '2715':
            verify(upper == span(lines, 1, 52) and lower == span(lines, 53, 115), k)
        elif k == '2378':
            verify(span(lines, 101, 119) == span(post(683200), 228, 246), k)
        else:
            x = norm(''.join(lines))
            z = norm(''.join(post(facts[k][0])))
            match = SequenceMatcher(None, x, z, autojunk=False).find_longest_match()
            verify(match.size == {'2263': 3, '2296': 5, '2905': 9}[k], k)
    print('六份存本指纹与归一文本比对通过')


if __name__ == '__main__':
    main()
