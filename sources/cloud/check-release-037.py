"""按顺序传入 beichao、lgqm-sjk、lgqm 三个本地 Git 目录。可选 --text 额外验证2136的整理正文。"""
from pathlib import Path
from collections import Counter
from urllib.parse import unquote
import argparse
import csv
import hashlib
import re
import subprocess
import unicodedata

COMMIT = ('d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa',
          'd739be8b7104ac65f39880cc9f0e01a2737dcb7a',
          'a4f7b3385a6ddd115abd1633f8e205a67c60076f')


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC', s).casefold() if c.isalnum())


def check(condition, what):
    if not condition:
        raise ValueError(what)


def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def git(repo, version, path):
    data = subprocess.check_output(['git', '-C', str(repo), 'show', version + ':' + path])
    return data.decode('utf-8-sig').splitlines()


def section(link, version, path, lines):
    main, anchor = unquote(link).split('#')
    check(main.endswith('/blob/' + version + '/' + path), path)
    match = re.fullmatch('L([0-9]+)-L([0-9]+)', anchor)
    check(match, anchor)
    lo, hi = map(int, match.groups())
    check(1 <= lo <= hi <= len(lines), anchor)
    return lines[lo-1:hi], lo


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('beichao', 'sjk', 'wiki'):
        p.add_argument(arg, type=Path)
    p.add_argument('--cloud', type=Path, default=Path(__file__).resolve().parent)
    p.add_argument('--text', type=Path)
    args = p.parse_args()
    paths = ['content/beichao/135356.md', 'content/9025/135356.md', 'data/wikitext/临高鬼故事.txt']
    refs = list(zip((args.beichao, args.sjk, args.wiki), COMMIT, paths))
    t, old, wiki = [git(*r) for r in refs]
    evidence = rows(args.cloud / 'release-037.csv')
    parts = [x for x in rows(args.cloud / 'chapters-025.csv') if x['编号'] == '2136']
    check(len(evidence) == len(parts) == 37, '篇数')
    check('公众号转载' in t[865] and '一大半都不是楼主' in t[875] and '可以转' in t[909], '问答')
    check('公众号转载' in old[797] and '可以转' in old[835], '旧备份')
    check('2017-11-21' in t[901] and '2017-11-26' in t[925], '发文日期')
    other = git(args.beichao, COMMIT[0], 'content/beichao/641433.md')
    check('国民兄弟连' in other[3] and 'WIKI' in other[1435] and '好哇' in other[1461], '2274')
    if args.text:
        data = args.text.read_bytes()
        baseline = next(r for r in rows(args.cloud / 'release-033.csv') if r['编号'] == '2136')
        check(hashlib.sha256(data).hexdigest() == baseline['选本SHA256'], '选本')
        sel = data.decode().splitlines(keepends=True)
    counts = Counter()
    for j, (r, q) in enumerate(zip(evidence, parts), 1):
        check(r['编号'] == '2136' and r['顺序'] == q['顺序'] == str(j), j)
        check(r['选本分件SHA256'] == q['SHA256'] and
              q['分件名'] == r['篇名'] + ' · ' + r['署名'], j)
        lo, hi = int(q['起行']), int(q['止行'])
        check(r['选本行'] == f'{lo}–{hi}', j)
        w, first = section(r['旧页'], COMMIT[2], paths[2], wiki)
        check(norm(w[0]) == norm(r['篇名']) and q['来源'].endswith('#L' + str(first)), j)
        if j < 37:
            check(norm(w[1]) == norm('作者' + r['署名']), j)
        text = norm(''.join(w[3 if j < 37 else 2:]))
        check(len(text) == int(r['去题署归一字数']), j)
        if args.text:
            s = ''.join(sel[lo-1:hi])
            check(hashlib.sha256(s.encode()).hexdigest() == q['SHA256'], j)
            check(text == norm(''.join(sel[lo + (3 if j < 37 else 1):hi])), j)
        if j == 37:
            check(r['署名'] == '未署名' and not any(r[k] for k in ('发帖账号', '北朝发帖日', '北朝发文', '旧备份')), j)
            check(text not in norm(''.join(t)) and text not in norm(''.join(old)), j)
            continue
        post, first = section(r['北朝发文'], COMMIT[0], paths[0], t)
        earlier, _ = section(r['旧备份'], COMMIT[1], paths[1], old)
        speaker = next(x for x in reversed(t[:first]) if ' 发表了' in x and ' 于 ' in x)
        check(speaker.startswith(r['发帖账号'] + ' 于 ' + r['北朝发帖日'] + ' '), j)
        if r['发帖账号'] == 'xuelindiao':
            check('贴吧交流' in t[577] and norm(post[0]) == norm('作者' + r['署名']), j)
            counts['转引'] += 1
        else:
            check(r['发帖账号'] == r['署名'], j)
            counts['原署'] += 1
        if j == 18:
            for n in [1173, 1525]:
                check(text[n] == '么', n)
                text = text[:n] + '幺' + text[n+1:]
        check(text in norm(''.join(post)) and text in norm(''.join(earlier)), j)
    check(counts == {'原署': 29, '转引': 7}, '归属')
    print('2136共37则，29则原署、7则转引、1则旧页未署名。已验两处异文及公众号答复范围。')
    if args.text:
        print('整稿与37个分件指纹、去题署归一文本通过。')


if __name__ == '__main__':
    main()
