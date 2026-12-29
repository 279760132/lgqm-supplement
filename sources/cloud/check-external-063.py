"""按固定 Git 提交只读复核 2226 卷目及 2785 配图。"""
import argparse
import csv
import hashlib
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NORTH = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'


def read(name):
    with (HERE / (name + '-063.csv')).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def get(repo, commit, path):
    return subprocess.check_output(['git', '-C', repo, 'show', commit + ':' + path])


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', nargs=2, required=True, metavar=('LGQM', 'BEICHAO'))
    wiki, north = parser.parse_args().sources
    old = get(wiki, OLD, 'data/wikitext/十里髡场传奇.txt').decode().splitlines()
    forum = get(north, NORTH, 'content/beichao/721989.md').decode().splitlines()
    heads = [i for i, line in enumerate(old, 1) if line.startswith('==')]
    volume = read('volume')
    check(len(heads) == len(volume) == 57, '全部题名')
    for number, (row, line) in enumerate(zip(volume, heads), 1):
        title = old[line - 1]
        check(row['旧页起'] == str(line) and row['题号'] == str(number), number)
        check(row['题名'] == title.strip('= ').split('.', 1)[1].strip(), number)
        check(digest(title.encode()) == row['旧页题行SHA256'], number)
        if number <= 45:
            ref = forum[int(row['北朝题行']) - 1]
            check(digest(ref.encode()) == row['北朝题行SHA256'], number)
            if number == 27:
                check(ref.strip() == '**27.**', number)
            else:
                check(row['题名'] in ref, number)
        else:
            check(not row['北朝题行'] and not row['北朝题行SHA256'], number)
    for row in read('lines-2226'):
        for source, lines in [('旧页', old), ('北朝', forum)]:
            line = lines[int(row[source]) - 1]
            check(digest(line.encode()) == row[source + '行SHA256'], row[source])
    check('第一部完' in old[924] and '第一部完' in forum[1681], '首部卷界')
    check('允许' in forum[11] and '转发北朝' in forum[11], '转帖')
    check(old[382].strip() == forum[689].strip(), '原引声位置')
    check(old[746].strip() + old[748].strip() == forum[1379].strip(), '连续发言')
    west = get(wiki, OLD, 'data/wikitext/西加勒比公司.txt').decode().splitlines()
    count = 0
    for thread, field, url in [('759985', '北朝759985行', '原图'), ('787287', '另发787287行', '另图')]:
        lines = get(north, NORTH, 'content/beichao/' + thread + '.md').decode().splitlines()
        for row in read('pictures-2785'):
            check('[[image:' in west[int(row['旧页行']) - 1].lower(), row['旧页行'])
            if not row[field]:
                check(not row[url], url)
                continue
            path = row[url].split('/blob/' + NORTH + '/')[1]
            check(path.startswith('img/') and path in lines[int(row[field]) - 1], path)
            image = get(north, NORTH, path)
            check(str(len(image)) == row['字节'] and digest(image) == row['北朝图SHA256'], path)
            count += 1
    check(count == 12, '八个图位和四个另发图')
    print('57题、首部卷界与校读定位、两帖12个图像文件已复验')


if __name__ == '__main__':
    main()
