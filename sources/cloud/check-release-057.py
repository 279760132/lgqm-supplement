"""复核截至第055批的书目、转载证据和2390公开包。仅本地只读。"""
import argparse
import csv
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

here = Path(__file__).resolve().parent
digest = '15c87eb0023b77a6366eb27c1df0891a186c01b28415f88c4ac3eb256217839c'

def check(ok, note):
    if not ok:
        raise ValueError(note)

@lru_cache(None)
def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def sha(path):
    return sha256(path.read_bytes()).hexdigest()

def snapshot(cloud):
    index = {}
    for file in [cloud/'release-033.csv', *(cloud/f'release-additions-{i:03}.csv' for i in range(34,56))]:
        for row in rows(file):
            index[row['编号']] = row.copy()
    retired = {r['编号'] for r in rows(cloud/'review-048.csv') if r['分类']=='G'}
    check('2868' in retired, '2868 退选冲突')
    del index['2868']
    for k in ('2108','2491','2591','2879'):
        index[k]['核稿批次'] = '038'
    check(len(index)==701 and [k for k,v in index.items() if v['公开范围']!='仅公开书目']==['2390'], '055 快照冲突')
    return index

def parts(cloud, tag, k, group):
    if tag=='013':
        name = 'ready-parts' if group=='分章' else 'ready-annex'
    else:
        name = 'chapters' if group=='分章' else 'annex'
    file = cloud/f'{name}-{tag}.csv'
    selected = [r for r in rows(file) if r['编号']==k] if file.exists() else []
    return {int(r['顺序']):r['SHA256'] for r in selected}

def bundle(cloud,index):
    root = cloud/'text/2390'
    sums = {}
    for line in (root/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        if line and not line.startswith('#'):
            value,path = line.split('  ',1)
            sums[path] = value
    check(sums['manuscript.txt']==index['2390']['选本SHA256'], '2390 选本')
    chapters = parts(cloud,'024','2390','分章')
    check(len(sums)==9 and len(chapters)==7, '2390 文件数')
    for n, value in chapters.items():
        check(sums[f'chapters/{n:03}.txt']==value, f'2390 第{n}题')
    for path, value in sums.items():
        check(sha(root/path)==value, '2390 '+path)
    check('http://bbs.northdy.com/thread-33847-1-1.html' in (root/'README.md').read_text(encoding='utf8'),'2390 署源')

def evidence(cloud,index,sources):
    file = here/'release-057.csv'
    check(sha(file)==digest, '证据表已变更')
    records = rows(file)
    check(len(records)==39 and len({r['编号'] for r in records})==9, '证据行数')
    cache = {}
    verified = 0
    for row in records:
        k = row['编号']
        check(all(index[k][f]==row[f] for f in ('作品','署名','选本SHA256','核稿批次')), k+' 底稿版本')
        repo, ref, path, a, b = re.fullmatch(r'https://github.com/[^/]+/([^/]+)/blob/([a-f0-9]{40})/([^#]+)#L(\d+)-L(\d+)',row['证据']).groups()
        path = unquote(path)
        key = repo,ref,path
        if key not in cache:
            if repo=='lgqm-supplement':
                raw = (cloud.parents[1]/path).read_bytes()
            elif sources:
                raw = subprocess.check_output(['git','-C',sources[['lgqm','beichao'].index(repo)],'show',f'{ref}:{path}'])
            else:
                continue
            cache[key] = raw.decode('utf8').splitlines()
        lines = cache[key]
        check(1<=int(a)<=int(b)<=len(lines), k+' 越界')
        span = '\n'.join(lines[int(a)-1:int(b)])+'\n'
        check(sha256(span.encode()).hexdigest()==row['行段SHA256'], k+' '+row['证据'])
        verified += 1
    print(f'第055批底本 {len(index)}，2390 七题公开包核过，9项证据已复算 {verified}/{len(records)} 段')

def holdings(cloud,index,archive):
    count = Counter()
    for k,row in index.items():
        tag = row['核稿批次']
        folder = (archive/tag/'开工' if tag=='013' else archive/tag)/k
        ms = folder/('整理正文.txt' if tag=='013' else '02 整理正文.txt')
        check(sha(ms)==row['选本SHA256'],k+' 整稿')
        count['正文'] += 1
        count['非空白字符'] += len(''.join(ms.read_text(encoding='utf-8-sig').split()))
        for group in ('分章','附录'):
            hashes = parts(cloud,tag,k,group)
            files = sorted((folder/group).glob('*.txt'))
            check({int(p.stem):sha(p) for p in files}==hashes,k+' '+group)
            count[group] += len(files)
        count['对照'] += len(list((folder/'对照').glob('*.txt')))
    check(count==dict(正文=701,非空白字符=6571797,分章=3066,附录=915,对照=1032), str(count))
    print(dict(count))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud',type=Path,default=here)
    parser.add_argument('--sources',nargs=2,type=Path,metavar=('LGQM','BEICHAO'))
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--library',type=Path,help='私库存书目录，与 cloud 同级')
    group.add_argument('--archive',type=Path,help='私库存档 cloud 目录')
    args = parser.parse_args()
    cloud = args.cloud.resolve()
    index = snapshot(cloud)
    bundle(cloud,index)
    evidence(cloud,index,args.sources)
    archive = args.library.parent/'cloud' if args.library else args.archive
    if archive:
        holdings(cloud,index,archive)

if __name__=='__main__':
    main()
