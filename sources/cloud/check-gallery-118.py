"""核对旧书库的图库指向、北朝图片目录和七项待核。离线运行，不下载或公布图片。"""
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import quote,unquote

if not __debug__:
    raise SystemExit('请勿关闭断言')

WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
LINK='1fab7247114ad0ef1c289fe74b3cd3632863c5aa'
CUR='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
TREE='66ee646de74267d94f4104b487196950a8d1261f'
IMG='c962f1a71f6a7a48eb8a9937b8910d00b8bddfd3'
WORKS=[('2159','伏波军特化联的黎明'),('2178','元老院的黑历史'),('2218','刺马案'),
       ('2435','护士王语嫣的南吕宋回忆录'),('2625','田亮率53士兵救杜雯'),('2654','盐场制镁砂'),
       ('2804','赵贵的新生活'),('2804','赵贵的新生活二')]


def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args]).decode()


def key(filename):
    name=unicodedata.normalize('NFKC',unquote(filename.strip())).casefold()
    return re.sub(r'[\W_]+','',name.translate(str.maketrans('鹽場製鎂圖','盐场制镁图')))


def rows(old,north,metadata):
    for ref,path in [(LINK,'pages/[aid]/[zid].js'),(CUR,'src/pages/[volume]/[chapter].astro')]:
        assert 'lzjluzijie/lgqm-tuku@main/$2' in git(old,'show',ref+':'+path)
    tree=json.loads(Path(metadata).read_text(encoding='utf-8'))
    assert tree['sha']==TREE and not tree['truncated']
    nodes={p['path']:p for p in tree['tree']}
    assert nodes['9025']['sha']==git(north,'rev-parse',NORTH+':img').strip()==IMG
    files={s:v['sha'] for s,v in nodes.items() if v['type']=='blob'}
    gallery={s[5:]:v for s,v in files.items() if s.startswith('9025/')}
    backup={}
    for row in git(north,'ls-tree','-r','-z',NORTH+':img').split('\0'):
        if row:
            meta,name=row.split('\t')
            backup[name]=meta.split()[-1]
    assert len(files)==5290 and gallery==backup and len(backup)==4787
    seq=[['编号','旧页','旧页行','文件名SHA256','同页首次行','原行SHA256','固定来源']]
    keys={key(p.rsplit('/',1)[-1]) for p in files}
    for k,page in WORKS:
        src='data/wikitext/'+page+'.txt'
        ref='https://github.com/lzjluzijie/lgqm/blob/'+WIKI+'/'+quote(src)+'#L'
        first={}
        for i,line in enumerate(git(old,'show',WIKI+':'+src).splitlines(),1):
            for f in re.findall(r'\[\[\s*(?:file|image|图片|文件|檔案|图像|圖像)\s*[:：]\s*([^|\]\n]+)',line,re.I):
                f=f.strip()
                assert key(f) not in keys
                seq.append([k,page,i,hashlib.sha256(f.encode()).hexdigest(),first.setdefault(f,i),hashlib.sha256(line.encode()).hexdigest(),ref+str(i)])
    assert len(seq)==62
    return seq


if __name__=='__main__':
    result=rows(*sys.argv[1:])
    with Path(__file__).with_name('gallery-118.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))==[list(map(str,r)) for r in result]
    print('北朝与图库9025目录一致，共4787件。七项八页',len(result)-1,'个图位，',len({r[3] for r in result[1:]}),'个文件名。')
