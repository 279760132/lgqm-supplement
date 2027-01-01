"""复算2275郑家篇的原位、两处补读及分件指纹，不写正文文件。"""
import hashlib
from pathlib import Path
import subprocess
import sys

W = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
RAW = '7cc6e09250e285efda9a0b1716ddc2a23cd43fa020c991eaa4165cf6810d1040'
OLD = '9556a87f07be5640b56758b11ebdb35f1b65b5f7e70a4fa52e89f2fb7ee401cd'
NEW = '3422d2d3107f4bb437f61da403a5046c8e9de216a5ae09895df79ce8fc458fef'
ONE = '726de91239e6aa8293a8940d9592ea887e6aac584b1df4f8226d8c25be8f9e48'
TWO = 'c7fa55092f97f4b8ee4d9ee6b2b810f7e8c698dc26e0417234a2c0dc19401d40'


def get(repo, ref, path):
    return subprocess.check_output(['git', '-C', repo, 'show', ref + ':' + path]).decode().splitlines()


def verify(original, north, private=None):
    w = get(original, W, 'data/wikitext/土著军工的努力，郑家篇.txt')
    n = get(north, N, 'content/beichao/704779.md')
    assert '真红骑士' in w[6] and '704779' in w[7] and '未完结' in w[25]
    assert w[37] == n[13] and w[39] == n[15] and 'pagebreak' in w[59]
    assert '贴图' in n[29] and '贴图' in n[829]
    other = get(north, N, 'content/beichao/587989.md')
    assert other[103].startswith('真红骑士 于') and '钱太冲' in other[113]
    assert n[1117].startswith('真红骑士 于') and '---------' not in n[1118:1136]
    assert '做主的几个' in n[1125] and '几个分家' in n[1135] and '钱太聪' in n[1129]
    assert 'WIKI' in n[327] and n[351].startswith('真红骑士 于') and n[359] == '没问题'
    a = w[37:58] + [''] + w[63:86]

    def content(lines, expected, count):
        text = '\n'.join(lines) + '\n'
        assert hashlib.sha256(text.encode()).hexdigest() == expected
        assert len(''.join(text.split())) == count
        return text.encode()

    raw = content(a, RAW, 2713)
    assert len(a) == 45 and sum(bool(x) for x in a) == 23
    assert a[6][124:126] == '几在' and a[12][11:13] == '厂人'
    # 069已有七行校订，同一行从后向前对原位，先复原历史校读本。
    for i, pos, old, new in [(7,117,'了',''), (11,102,'会','回'), (11,36,'画','花'),
                              (25,97,'这种',''), (29,27,'变','边'), (31,9,'的',''),
                              (35,105,'的',''), (35,21,'高速','告诉'), (41,25,'了','')]:
        j = pos - 1
        t = a[i - 1]
        assert t[j:j+len(old)] == old
        a[i - 1] = t[:j] + new + t[j+len(old):]
    prior = content(a, OLD, 2707)
    assert a[6][123:125] == '几在' and a[6][129:134] == '工厂里干过'
    assert a[8][24:28] == '几个分家' and a[8][100:102] == '几个'
    assert a[12][1:4] == '那几个' and a[12][100:103] == a[14][12:15] == '这几个'
    assert a[12][28:43] == '他们所在的只是在生产农具的车间'
    assert '新造' in a[0] and '使者到了安平城' in a[20] and '安平' in a[22]
    assert '喜报' in a[42] and all('祭炮' in t for t in (a[42], a[44]))
    # 092仅作两处编辑补读，不认定为失落原字。
    for line, pos, reading in ((7,124,'个'), (13,12,'的')):
        t = a[line - 1]
        a[line - 1] = t[:pos] + reading + t[pos:]
    assert ''.join(a[:42]).count('钱太聪') == 13 and ''.join(a[42:]).count('钱太冲') == 5
    new = content(a, NEW, 2709)
    one, two = content(a[:22], ONE, 1160), content(a[22:], TWO, 1549)
    assert one + two == new
    if private:
        root = Path(private) / 'cloud'
        for batch, name, expected in [('069','00 存本',raw), ('069','02 整理正文',prior),
                                       ('069','分章/002',two), ('092','02 整理正文',new),
                                       ('092','分章/001',one), ('092','分章/002',two)]:
            assert (root / batch / '2275' / (name + '.txt')).read_bytes() == expected
    print('2275 原页23段、两处编辑补读、两件共2709字复核通过')


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) not in (3, 4):
        raise SystemExit('python3 check-zheng-092.py 原书库 北朝备份 [私存库]')
    verify(*sys.argv[1:])
