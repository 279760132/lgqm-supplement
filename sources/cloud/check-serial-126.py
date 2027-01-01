"""用私存的两个选本复验第007批与第126批分章、异文和定位。可选用本次快照检查来源。"""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import unicodedata

if not __debug__:
    raise SystemExit('请启用断言')
root = Path(__file__).resolve().parent

def table(name):
    with (root / (name + '.csv')).open(encoding='utf-8-sig') as handle:
        return list(csv.DictReader(handle))

def sha(b):
    return hashlib.sha256(b).hexdigest()

def core(b):
    s = b.decode().splitlines()[1:]
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC', ''.join(s)).casefold())

def check(private, snapshot):
    a, b = (private / 'cloud' / n / 'S0726' for n in ('007','126'))
    ed, = table('editions-126')
    for d, field in ((a,'基线'),(b,'整理')):
        assert sha((d/'02 整理正文.txt').read_bytes()) == ed[field+'SHA256']
    ch = table('chapters-126')
    assert len(ch) == 50 and [x['分件名'] for x in ch[22:]] == [x['题名'] for x in table('gaps-007')]
    assert sum(int(x['非空白字符']) for x in ch[22:]) == 133476
    for i, x in enumerate(table('collation-126'),1):
        assert int(x['章']) == i
        for d, field in ((a,'北朝'),(b,'灰机')):
            body = core((d/f'分章/{i:03}.txt').read_bytes())
            assert sha(body.encode()) == x[field+'归一SHA256'] and len(body) == int(x[field+'归一字'])
    assert [int(x['章']) for x in table('collation-126') if x['北朝归一SHA256'] != x['灰机归一SHA256']] == [5,7,9,10,13,14,19,20]
    for cat, rows in [('分章',ch),('附录',table('annex-126'))]:
        for i, x in enumerate(rows,1):
            assert int(x['顺序']) == i and sha((b/f'{cat}/{i:03}.txt').read_bytes()) == x['SHA256']
    if snapshot:
        from lxml import html
        buf = snapshot.read_bytes()
        assert sha(buf) == table('lookup-126')[0]['页面SHA256']
        dom = html.fromstring(buf.decode())
        article, = dom.xpath('//*[@id="mw-content-text"]//div[@class="textIndent"]')
        assert [x.text_content().strip() for x in dom.xpath('//span[@class="toctext"]')] == [x['分件名'] for x in ch]
        omit = {int(x['修订32037源行']):x for x in table('reserved-126')}
        units, extras = [], []
        for node in article:
            s = node.text_content().strip()
            if not s:
                continue
            if node.tag == 'h2':
                units.append([s])
                continue
            if node.tag == 'blockquote':
                extras.append(s)
                continue
            assert node.tag == 'p'
            if node.sourceline in omit:
                x = omit.pop(node.sourceline)
                i, j = int(x['起列'])-1, int(x['末列'])
                assert len(units) == int(x['章']) and sha(s[i:j].encode()) == x['略文SHA256']
                s = s[:i] + s[j:]
            if s:
                units[-1].append(s)
        assert not omit and len(units) == 50 and len(extras) == 5
        for rs, parts in [(ch, ['\n'.join(u) for u in units]), (table('annex-126'),extras)]:
            assert [sha((s+'\n').encode()) for s in parts] == [x['SHA256'] for x in rs]
    print('S0726 两版、22章对读、28章补档、五件附录通过', '含原页核对' if snapshot else '')

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('private', type=Path)
    p.add_argument('--html', type=Path)
    args = p.parse_args()
    check(args.private, args.html)
