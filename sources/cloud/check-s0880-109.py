"""S0880 只读核验。需获授权的稿库与北朝本地 Git 库。附加原始压缩包及报刊存本时核对两处见证。"""
import argparse
import csv
import gzip
import hashlib
import html
import json
import subprocess
import zipfile
from pathlib import Path

SHOW = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa:content/beichao/702436.md'
OLD = 'f629f06e4012dba7846ec9732da090aaae48b7a455d708882edb5777da73c964'
NEW = '69454f8e18cbd874b9a8480a8e245a8788900fac0f4d181341ed4f4dbca2db8a'
QUOTE = '77a6464622cb88af688b43702251cce5e0a0bd96c801d65d61c808d3c8b70036'
EDITS = [(33, 36, '\u00a0 \u00a0 ', '恶鬼'), (43, 48, '\u00a0 \u00a0\u00a0 \u00a0', '霸王')]


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


def check_news(b):
    assert sha(b) == 'a88da04934d3f2e120a5776f77bd4b8cb906ede1b057488a047c13d61085e1bd'
    line = b.decode().splitlines()[40]
    assert sha(line) == 'ca86b8c288ce66def79db72f7148cb0aecafaa73d8fccdefa3bee2724a224053'
    assert sha(line[110:126]) == QUOTE


def check_raw(path, lines):
    def find(rows):
        for b in rows:
            if b'10056600' in b:
                t = json.loads(b)
                if int(t['tid']) == 702436:
                    return t
        raise ValueError('未找到北朝主题 702436')

    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z, z.open('thread.jsonl') as f:
            t = find(f)
    else:
        with (gzip.open if Path(path).suffix == '.gz' else open)(path, 'rb') as f:
            t = find(f)
    assert len(t['posts']) == 15
    for idx, pid, when, digest, target in [
        (9, 10056600, '09:53:24', '671c7e523c6203a8cf5df58c50393f277ee3e2bf55da8d4b17bb549ad9c7c4d1', lines[87:96:2]),
        (13, 10057022, '11:26:26', '8074662fe87662d46b5298f9566edf7fd824ac7a62a49420a5b5f0f087b5203a', lines[131:138:2]),
    ]:
        p = t['posts'][idx]
        assert int(p['pid']) == pid and p['post_time'] == '2017-5-28 ' + when
        s = p['content']
        assert sha(s) == digest
        assert [html.unescape(k).strip() for k in s.split('<br>')] == target
        if idx == 9:
            assert s[274:288] == '&nbsp; &nbsp; ' and s[294:320] == '&nbsp; &nbsp;&nbsp; &nbsp;'
        else:
            assert [s[45:47], s[53:55]] == [v for _, _, _, v in EDITS]


def build(pri, north, news=None, raw=None):
    base = Path(pri) / 'cloud/105/S0880'
    orig = (base / '00 存本.txt').read_bytes()
    assert sha(orig) == OLD and orig == (base / '02 整理正文.txt').read_bytes() == (base / '分章/001.txt').read_bytes()
    md = subprocess.check_output(['git', '-C', str(north), 'show', SHOW])
    assert sha(md) == 'ae4138067a180084c93d260bb14451f614a557b9216928e44f9abdeb6aad038b'
    lines = md.decode().splitlines()
    assert lines[85].startswith('汉家天子使 于 ') and lines[129].startswith('琼府县办刘主任 于 ')
    assert orig == ('\n'.join(lines[87:96]) + '\n').encode()
    if news:
        check_news(Path(news).read_bytes())
    if raw:
        check_raw(raw, lines)
    text = orig.decode().splitlines(keepends=True)
    line = text[8]
    assert '吟诗两句：' in line and line.endswith('让半分。\n')
    for i, j, old, val in reversed(EDITS):
        assert line[i-1:j] == old
        line = line[:i-1] + val + line[j:]
    quote = line.split('吟诗两句：')[1].rstrip('\n')
    assert sha(quote) == QUOTE and lines[135] == quote.replace('让半分', '让寸分')
    text[8] = line
    full = ''.join(text)
    assert sha(full) == NEW and len(''.join(full.split())) == 266
    rows = [['编号','原稿行','原稿起列','原稿止列','原有字符码点','校读','校后起列','校后止列','同帖PID','北朝行','独立旁证行','处理']]
    # 按原始位置从左到右撤销，每次撤销后下一处即回到原始列号。
    delta = 0
    for i, j, old, val in EDITS:
        assert line[i-1:i-1+len(val)] == val
        line = line[:i-1] + old + line[i-1+len(val):]
        rows.append(['S0880',9,i,j,' '.join(f'U+{ord(x):04X}' for x in old),val,i+delta,i+delta+len(val)-1,
                     10057022,136,41,'双据参校，非作者原字确认，句末半分照留'])
        delta += len(val) - len(old)
    assert (''.join(text[:8]) + line).encode() == orig
    return full, [('马萧合流事件',full)], [], rows


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pri', type=Path)
    p.add_argument('north', type=Path)
    p.add_argument('--raw', type=Path, help='北朝原始 thread.jsonl、gzip 文件或 ZIP 包')
    p.add_argument('--news', type=Path, help='报刊存档 Markdown')
    p.add_argument('--result', type=Path, help='待比对的新稿分件目录')
    a = p.parse_args()
    full, _, _, rows = build(a.pri, a.north, a.news, a.raw)
    with Path(__file__).with_name('s0880-109.csv').open(encoding='utf-8-sig', newline='') as f:
        assert list(csv.reader(f)) == [list(map(str,r)) for r in rows]
    if a.result:
        assert full.encode() == (a.result / '02 整理正文.txt').read_bytes() == (a.result / '分章/001.txt').read_bytes()
    print('S0880 262 → 266，逆校一致', sha(full), '原始HTML', bool(a.raw), '报刊存本', bool(a.news), '新分件', bool(a.result))
