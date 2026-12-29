"""只读复核第040批的公开快照行段。参数依次为 beichao、lgqm-sjk、lgqm 本地仓库。"""
import argparse
import csv
import hashlib
import io
import subprocess
from pathlib import Path
from urllib.parse import quote

SOURCES = [
    ('beichao', 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'),
    ('lgqm-sjk', 'd739be8b7104ac65f39880cc9f0e01a2737dcb7a'),
    ('lgqm', 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'),
]
BOOKS = {
    '2078': ('东北亚公司的崛起', 'xcmib1986'),
    '2100': ('临高启明同人——国立政法大学', 'W_Van_立花道雪'),
    '2343': ('山东的那点事', '紫樱花灬沫兮'),
    '2137': ('临高麻醉医事', '逃亡的北海子'),
    '2592': ('澳宋豪杰传略', 'i1j 发起，表情生动泰瑞尔合撰'),
    'S0734': ('毕业舞会', '不懂装懂'),
    '2875': ('高等教育同人', 'mass'),
}
# 一项可以对应几个独立的证据。快照行号从 1 起，两端均计入。
WIKI = [
    ('2078', 13, 26, '署名、SC 原帖号 3604154、2011-03-27 同日首末更，未完结'),
    ('2078', 38, 44, '第一章，文前声明允许自由转载改写使用，作者希望署名，保留原声明'),
    ('2100', 10, 26, '来源贴吧 4961739700，2017-02-01 至 04-09，未完结'),
    ('2100', 45, 45, '文前声明要求转载须获作者许可，未见面向本库的许可'),
    ('2100', 65, 65, '第三部分题头，后续引唱另核，不录引唱'),
    ('2100', 188, 190, '附文草案第六条后直至第八条，不能推定叙事缺章'),
    ('2100', 272, 272, '草案末条编号三十九，实数三十八'),
]
THREADS = [
    ('2078', 652460, (664,664), (448,448), '旧目录相互印证题名、署名和更新日期，未见续篇'),
    ('2078', 3040, (464,464), (464,464), '人物表另见有点孤独，供追索，未据此合并作者账号'),
    ('2100', 707639, (210,210), (200,200), '旧目录相互印证作品及起止日期，未见续篇'),
    ('2100', 753128, (156,156), (140,140), '评选结果，未提供新章节'),
    ('2343', 536961, (1004,1018), (898,910), '作者回应 yanyu126 的贴吧转载请求，限该问答，不能外推至 GitHub'),
    ('2137', 704504, (286,328), (264,300), '作者引用 Wiki 收录及定名请求并给出书名，未明示允许其他网站转载'),
    ('2592', 682948, (248,274), (232,254), '发起人回应翔龙的 Wiki 请求，未覆盖跨站转载和合撰部分'),
    ('S0734', 708396, (112,136), (110,132), 'Wiki 请求后作者引用一坛蒸馏水的另一条留言，未见答允'),
    ('2875', 708713, (1268,1292), (1136,1158), 'Wiki 请求后作者引用 crazikid 的催更，答复更新安排，不作许可'),
]

def build(repos):
    stream = io.StringIO(newline='')
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['编号','作品','署名','核查摘要','原文定位','行段SHA256','对照定位','对照行段SHA256'])
    def evidence(index, path, start, end):
        name, sha = SOURCES[index]
        data = subprocess.check_output(['git','-C',repos[index],'show',sha + ':' + path])
        lines = data.decode('utf-8').splitlines()
        if not 1 <= start <= end <= len(lines):
            raise ValueError(path)
        selected = ('\n'.join(lines[start-1:end]) + '\n').encode('utf-8')
        url = f'https://github.com/lzjluzijie/{name}/blob/{sha}/{quote(path)}#L{start}'
        if start != end:
            url += f'-L{end}'
        return url, hashlib.sha256(selected).hexdigest()
    for key, start, end, detail in WIKI:
        writer.writerow([key, *BOOKS[key], detail,
                         *evidence(2, f'data/wikitext/{BOOKS[key][0]}.txt', start, end), '', ''])
    for key, tid, current, old, detail in THREADS:
        writer.writerow([key, *BOOKS[key], detail,
                         *evidence(0, f'content/beichao/{tid}.md', *current),
                         *evidence(1, f'content/9025/{tid:06}.md', *old)])
    return stream.getvalue().encode('utf-8')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repos', nargs=3)
    parser.add_argument('--emit', action='store_true', help='生成相邻 CSV，默认仅比对')
    args = parser.parse_args()
    path = Path(__file__).with_name('release-040.csv')
    output = build(args.repos)
    if args.emit:
        path.write_bytes(output)
    if path.read_bytes() != output:
        raise SystemExit('证据表不符')
    print(f'核对通过，共 {len(BOOKS)} 部、{len(WIKI)+len(THREADS)} 条、{len(WIKI)+2*len(THREADS)} 个定位')
