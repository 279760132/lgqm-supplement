"""核对《元老院的黑历史》五件异署及另外四稿的原始行证据。"""
import argparse
import csv
import hashlib
import subprocess
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NORTH = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'


def read(name):
    with (HERE / (name + '-064.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', nargs=2, required=True, metavar=('LGQM', 'BEICHAO'))
    wiki, north = parser.parse_args().sources

    @lru_cache(None)
    def fetch(doc):
        if doc.isdigit():
            repo, obj = north, NORTH + ':content/beichao/' + doc + '.md'
        else:
            repo, obj = wiki, OLD + ':data/wikitext/' + doc + '.txt'
        return subprocess.check_output(['git', '-C', repo, 'show', obj]).decode().splitlines()

    page = fetch('元老院的黑历史')
    ids = {'2178-81': [81, 82, 83], '2178-95': [95, 96]}
    loc = read('lines-2178')
    check([i for i,t in enumerate(page, 1) if '作者：' in t] ==
          [int(x['旧页行']) for x in loc if x['用途'] == '署名'], '署名位置')
    selected = {x['编号']: x for x in read('review')}
    for key, nums in ids.items():
        parts = read('parts-2178')
        check([int(x['原序']) for x in parts if x['编号']==key] == nums, key)
        body = []
        for x in loc:
            if x['编号'] != key:
                continue
            line = page[int(x['旧页行'])-1]
            check(digest(line) == x['旧页行SHA256'], x['旧页行'])
            text = line.strip('=') if x['用途']=='题头' else line.replace("'"*3, '') if x['用途']=='署名' else line
            check(digest(text) == x['003行SHA256'], x['003行'])
            if x['用途']=='署名':
                check(text == '作者：'+selected[key]['署名'], key)
            if x['用途']=='说明另列':
                check(digest(text+'\n') == next(y['SHA256'] for y in read('annex') if y['编号']==key), key)
            else:
                body.append(text)
        check(digest('\n\n'.join(body)+'\n') == selected[key]['存本SHA256'], key)
    for x in read('sources'):
        line = fetch(x['北朝帖号或旧页名'])[int(x['行号'])-1]
        check(digest(line) == x['原行SHA256'], x['来源'])
    check('第一版' in fetch('29956')[263] or '计划' in fetch('29956')[263], '六月日记')
    check(fetch('五百废的末日')[228][44]=='*', '词内星号')
    check('432930' in fetch('转帖自SC的恶搞')[16], '转帖编号')
    print('五件异署、原行和两份选本已复原，另外四稿已核20处原始行')


if __name__ == '__main__':
    main()
