"""核验公开读本、目录及正文分件。只需公开库与 Python 标准库。"""
import hashlib
import re
from pathlib import Path

import publish


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    root = Path(__file__).resolve().parent / 'text'
    ready = {r['编号']: r for r in publish.load('ready.csv')}
    index = publish.load('text/index.csv')
    ids = {r['编号'] for r in index}
    check = publish.check
    check(len(ids) == len(index), '正文索引编号重复')
    check(ids == {k for k, row in ready.items() if row['云端存档'].startswith('公开选本及分章')}, '核对存档列')
    check(ids == {p.name for p in root.iterdir() if p.is_dir()}, '核对正文目录')
    chapters = {}
    for path in sorted(root.parent.glob('chapters-[0-9][0-9][0-9].csv')):
        batch = path.stem[-3:]
        if batch >= '013':
            chapters.update(publish.group('ready-parts-013.csv' if batch == '013' else path.name))
    total = count = 0
    listing = (root / 'README.md').read_text(encoding='utf-8')
    for row in index:
        key = row['编号']
        check(re.fullmatch(r'[A-Za-z0-9_-]+', key), key)
        book = ready[key]
        for field in ('作品', '署名', '非空白字符', '来源'):
            check(row[field] == book[field], key + field)
        folder = root / key
        for field, name in [('正文', 'manuscript.txt'), ('目录', 'README.md')]:
            check(row[field] == f'{key}/{name}' and f"({row[field]})" in listing, key + field)
        full = (folder / 'manuscript.txt').read_bytes()
        check(digest(full) == row['选本SHA256'] == book['存本SHA256'], key + '全文')
        chars = len(''.join(full.decode('utf-8').split()))
        check(chars == int(row['非空白字符']), key + '字数')
        files = sorted((folder / 'chapters').glob('*.txt'))
        check(len(files) == int(row['正文分件']) == len(chapters[key]), key + '分件数')
        toc = (folder / 'README.md').read_text(encoding='utf-8')
        expected = {'manuscript.txt': digest(full), 'README.md': digest(toc.encode())}
        parts = []
        for i, (file, part) in enumerate(zip(files, chapters[key]), 1):
            name = f'chapters/{i:03d}.txt'
            check(file == folder / name and i == int(part['顺序']) and f'({name})' in toc, key + name)
            data = file.read_bytes()
            check(digest(data) == part['SHA256'], key + name)
            expected[name] = part['SHA256']
            parts.append(data)
        check(b''.join(parts) == full, key + '拼接')
        if key in ('S0484', 'S0553', '2285', '2296', '2828', '2044', 'N0051'):
            records = publish.load(f'text/{key}/bonus/index.csv')
            check(len(records) == (2 if key == 'S0553' else 1), key + '附页数')
            expected['bonus/index.csv'] = digest((folder / 'bonus/index.csv').read_bytes())
            check('(bonus/index.csv)' in toc, key + '附页索引')
            joint = parts.copy()
            for i, item in enumerate(records, 1):
                name = f'bonus/{i:03d}.txt'
                text = (folder / name).read_bytes()
                after = int(item['接在正文章后'])
                check(item['编号'] == key and item['文件'] == name[6:] and digest(text) == item['SHA256'], key + name)
                check(after + i == int(item['合读次序']) and f'({name})' in toc, key + '附页位置')
                check(len(''.join(text.decode().split())) == int(item['非空白字符']), key + '附页字数')
                joint.insert(after+i-1, text)
                expected[name] = item['SHA256']
            joined = b'\n'.join(x.rstrip(b'\n') + b'\n' for x in joint)
            proof = publish.load('bonus-018.csv')[0]['合读SHA256'] if key == 'S0484' else publish.load('sequence-017.csv')[0]['合读本SHA256']
            if key in ('2285', '2296', '2828'):
                proof = next(x['合读SHA256'] for x in publish.load('bonus-399.csv') if x['编号'] == key)
            if key in ('2044', 'N0051'):
                proof = next(x['合读SHA256'] for x in publish.load('bonus-403.csv') if x['编号'] == key)
            check(digest(joined) == proof, key + '含附页合读本')
        if key == '2931':
            appendix, = publish.load('annex-460.csv')
            name = 'annex/001.txt'
            data = (folder / name).read_bytes()
            check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
            check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
            expected[name] = digest(data)
        if key == 'N0005-01':
            appendix, = publish.load('annex-463.csv')
            name = 'annex/001.txt'
            data = (folder / name).read_bytes()
            check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
            check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
            expected[name] = digest(data)
        if key == '2830':
            appendix, = publish.load('annex-467.csv')
            name = 'annex/001.txt'
            data = (folder / name).read_bytes()
            check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
            check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
            expected[name] = digest(data)
        if key == '2618':
            appendix, = publish.load('annex-475.csv')
            name = 'annex/001.txt'
            data = (folder / name).read_bytes()
            check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
            check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
            expected[name] = digest(data)
        if key == '2370':
            appendix, = publish.load('annex-480.csv')
            name = 'annex/001.txt'
            data = (folder / name).read_bytes()
            check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
            check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
            expected[name] = digest(data)
        if key == 'S0777-01':
            appendix, = publish.load('annex-495.csv')
            name = 'annex/001.txt'
            data = (folder / name).read_bytes()
            check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
            check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
            expected[name] = digest(data)
        if key == 'S0224-01':
            aa = publish.load('annex-498.csv')
            check(len(aa) == 2, key + '附录件数')
            for ix, appendix in enumerate(aa, 1):
                name = f'annex/{ix:03}.txt'
                data = (folder / name).read_bytes()
                check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
                check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
                expected[name] = digest(data)
        if key == '2661':
            aa = publish.load('annex-499.csv')
            check(len(aa) == 1, key + '附录件数')
            for ix, appendix in enumerate(aa, 1):
                name = f'annex/{ix:03}.txt'
                data = (folder / name).read_bytes()
                check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
                check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
                expected[name] = digest(data)
        if key == 'S0508':
            aa = publish.load('annex-503.csv')
            check(len(aa) == 2, key + '附录件数')
            for ix, appendix in enumerate(aa, 1):
                name = f'annex/{ix:03}.txt'
                data = (folder / name).read_bytes()
                check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
                check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
                expected[name] = digest(data)
        if key == 'S0508':
            aa = publish.load('annex-503.csv')
            check(len(aa) == 2, key + '附录件数')
            for ix, appendix in enumerate(aa, 1):
                name = f'annex/{ix:03}.txt'
                data = (folder / name).read_bytes()
                check(appendix['编号'] == key and f'({name})' in toc, key + '附录链接')
                check(digest(data) == appendix['SHA256'] and len(''.join(data.decode().split())) == int(appendix['非空白字符']), key + '附录正文')
                expected[name] = digest(data)
        sums = (folder / 'SHA256SUMS').read_text(encoding='utf-8').splitlines()
        check({f'{sha}  {name}' for name, sha in expected.items()} ==
              {s for s in sums if not s.startswith('#')}, key + '校验清单')
        check({str(p.relative_to(folder)) for p in folder.rglob('*') if p.is_file()} ==
              set(expected) | {'SHA256SUMS'} | ({'.gitattributes'} if key == '2390' else set()), key + '文件清单')
        count += len(parts)
        total += chars
    print(f'核验通过　{len(ids)} 项　{count:,} 个正文分件　{total:,} 个非空白字符')


if __name__ == '__main__':
    main()
