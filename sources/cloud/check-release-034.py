"""核对第034批转载证据。运行时传入 beichao、lgqm-sjk 两个本地 Git 目录。
可选 --texts 指向含 2451.txt、2506.txt、2706.txt、2827.txt 的选本目录。
仅在本机校验，不联网、不输出或写入正文。
"""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess
import unicodedata
from functools import lru_cache

COMMITS = ('d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa',
           'd739be8b7104ac65f39880cc9f0e01a2737dcb7a')


def normalized(s):
    return ''.join(c for c in unicodedata.normalize('NFKC', s).casefold() if c.isalnum())


def check(test, which):
    if not test:
        raise ValueError(which)


def records(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    out = {r['编号']: r for r in rows}
    check(len(rows) == len(out), f'{path.name} 编号重复')
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('beichao', type=Path)
    p.add_argument('sjk', type=Path)
    p.add_argument('--cloud', type=Path, default=Path(__file__).resolve().parent)
    p.add_argument('--texts', type=Path)
    args = p.parse_args()
    prior = records(args.cloud / 'release-033.csv')
    now = records(args.cloud / 'release-034.csv')
    check(set(now) == {'2245', '2249', '2451', '2506', '2706', '2827'}, '编号不符')

    @lru_cache(maxsize=20)
    def post(tid, old=False):
        repo = args.sjk if old else args.beichao
        path = f'content/9025/{tid:06}.md' if old else f'content/beichao/{tid}.md'
        raw = subprocess.check_output(['git', '-C', str(repo), 'show', COMMITS[old] + ':' + path])
        return raw.decode().splitlines()

    for tid, new, old, claim in [
        (601568, 3518, 3138, '我的同人随便用'),
        (104615, 1238, 1148, '凡是海盗和scat的同人随便用，不用一个一个问了'),
        (652460, 320, 174, 'Scat（曾用ID:scatfish，海盗）'),
        (136640, 4, 4, '同人原创，可随意使用而无需通告'),
        (136640, 48, 48, '搁置此处不写'),
    ]:
        for idx, line in enumerate((new, old)):
            t = post(tid, idx)
            check(normalized(claim) in normalized(t[line-1]), (tid, line))
            if tid in (601568, 104615):
                check(t[line-9+2*idx].startswith('Scat 于 ') and 'WIKI' in t[line-13+2*idx], (tid, line, '上下文'))
    check('王者之霸' in post(613300)[527], '目录')
    for k, r in now.items():
        for field in ['作品', '署名', '选本SHA256']:
            check(prior[k][field] == r[field], (k, field))
        check(COMMITS[0] + '/content/beichao/104615.md#L1224-L1238' in r['授权证据'], k)
        check(COMMITS[1] + '/content/9025/104615.md#L1136-L1148' in r['旧备份'], k)
    print('六项书目、原帖与旧备份相符')
    if not args.texts:
        return

    def read(k):
        data = (args.texts / (k + '.txt')).read_bytes()
        check(hashlib.sha256(data).hexdigest() == now[k]['选本SHA256'], k)
        return data.decode()

    def segment(tid, a, b):
        return normalized(''.join(post(tid)[a-1:b]))

    check(normalized(read('2451')) == segment(114445, 12, 70), '2451')
    check(normalized(read('2706')) == '1' + segment(601568, 14, 16) + segment(601568, 52, 62), '2706')
    check(normalized(read('2827')) == (segment(513012, 14, 67)
          + normalized(post(513012)[67].split('![]')[0]) + segment(513012, 70, 70)
          + segment(513012, 76, 94)), '2827')
    lines = read('2506').splitlines()
    for a, b, src, count in [(491, 558, 4036, 2892), (559, 605, 4306, 2045)]:
        part = normalized(''.join(lines[a-1:b]))
        check(post(127881)[src-7].startswith('Polonaise 于 '), '续写署名')
        check(len(part) == count and segment(127881, src, src+86).startswith(part), ('2506', src))
    print('三项选本及两段续写归一比对通过')


if __name__ == '__main__':
    main()
