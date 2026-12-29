"""核对第035批公开证据，参数为 shwdbd/lgqm_story 本地 Git 目录，无需联网。"""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess
import unicodedata
from urllib.parse import unquote

COMMIT = '2df8c88c37830ec5c9fea6211e8dfc9360cfc442'
ORIGIN = f'https://github.com/shwdbd/lgqm_story/blob/{COMMIT}/'


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def normalized(lines):
    text = unicodedata.normalize('NFKC', ''.join(lines)).casefold()
    return ''.join(c for c in text if c.isalnum())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('story', type=Path)
    p.add_argument('--cloud', type=Path, default=Path(__file__).resolve().parent)
    p.add_argument('--texts', type=Path, help='可选的选本目录，文件为 2141.txt 和 S0418.txt')
    args = p.parse_args()
    c = args.cloud
    refs = table(c / 'release-035.csv')
    check(len(refs) == 10 and len({r['证据地址'] for r in refs}) == 10, '证据条目数')
    catalog = {r['编号']: r for r in table(c / 'catalog.csv')}
    old = {r['编号']: r for r in table(c / 'release-033.csv')}
    check(sum(r['署名'] == '邓子睿' for r in old.values()) == 16, '署名数')
    annex = table(c / 'annex-014.csv')
    parts = table(c.parent / 'collection-13-parts.csv') + table(c.parent / 'collection-14-parts.csv')
    ids = {'S0032': '532657696', 'S0079': '532650073', 'S0083': '532648710'}
    git = ['git', '-C', str(args.story)]
    names = subprocess.check_output(git + ['ls-tree', '-rz', '--name-only', COMMIT,
                                    '--', '同人作品/临高医事 By 薛定谔的猫DoA']).decode()
    check({Path(f).name for f in names.split('\0') if f} ==
          {f'临高医事•第{n}章.md' for n in (2, 6, 7, 8)}, '临高医事备份章目')
    seen = {}
    for row in refs:
        k, address, digest = row['编号'], row['证据地址'], row['证据SHA256']
        seen[k] = seen.get(k, 0) + 1
        check(all(row[field] == catalog[k][field] for field in ('作品', '署名')), k)
        if k in ids:
            check(address.endswith('#pid' + ids[k]), k)
            check(any(x['编号'] == k and x['分区'] == '附录' and x['阅读地址'] == address
                      and x['分件 SHA-256'] == digest for x in parts), k)
        elif k in ('2141', 'S0418'):
            check(address.startswith(ORIGIN), k)
            path = unquote(address[len(ORIGIN):])
            raw = subprocess.check_output(git + ['show', f'{COMMIT}:{path}'])
            check(hashlib.sha256(raw).hexdigest() == digest, k)
            lines = raw.decode('utf-8-sig').splitlines()
            if k == '2141':
                check('采集自知乎' in lines[1], k)
                version = normalized(lines[5:886])
                check(len(version) == 22879, k)
            else:
                check('第八章' in lines[0], k)
                version = normalized(lines[2:])
                check(len(version) == 4611, k)
            if args.texts:
                data = (args.texts / f'{k}.txt').read_bytes()
                check(hashlib.sha256(data).hexdigest() == old[k]['选本SHA256'], k)
                lines = data.decode().splitlines()
                check(version == normalized(lines if k == '2141' else lines[1:196]), k)
        else:
            check(any(x['编号'] == k and x['来源'] == address and x['SHA256'] == digest
                      and x['分件名'] == row['证据件'] for x in annex), k)
    check(seen == {'S0032': 1, 'S0079': 1, 'S0083': 1, 'S0080': 2, 'S0072': 1,
                   'S0082': 2, '2141': 1, 'S0418': 1}, '核查范围')
    print('八部作品的公开分件记录、附录记录及备份核验通过')
    if args.texts:
        print('2141、S0418 归一比对通过')


if __name__ == '__main__':
    main()
