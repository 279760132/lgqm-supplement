"""核第046批补署、转载证据、成品待核的选本。仅读公开资料。"""
import argparse, csv, hashlib, io, re, subprocess
from pathlib import Path
from urllib.parse import unquote
from functools import lru_cache

base = Path(__file__).resolve().parent
revision = 'f680c288bcb5ccb9e5c872f5c441c84535ec9759'

def check(valid, label):
    if not valid:
        raise ValueError(label)

@lru_cache(None)
def read(name):
    with (base / name).open(encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh))

def keyed(rows):
    result = {x['编号']: x for x in rows}
    check(len(result) == len(rows), '编号重复')
    return result

@lru_cache(None)
def git(root, ref, file):
    return subprocess.check_output(['git', '-C', root, 'show', ref+':'+file]).decode()

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--sources', nargs=3, metavar=('LGQM','BEICHAO','LGQM_SJK'))
    cli.add_argument('--baseline', action='store_true', help='读取本库第045批提交的制作表')
    args = cli.parse_args()
    dirs = dict(zip(['lgqm','beichao','lgqm-sjk'], args.sources or []))
    ready = keyed(read('ready.csv'))
    catalog = keyed(read('catalog.csv'))
    releases = read('release-033.csv')[:]
    for n in range(34,46):
        releases.extend(read(f'release-additions-{n:03}.csv'))
    prior = keyed(releases)
    check(len(prior)==655 and {k for k,x in prior.items() if x['公开范围']!='仅公开书目'}=={'2390'}, '第045批末')
    if (base / 'release-additions-046.csv').exists():
        additions = keyed(read('release-additions-046.csv'))
        check(not additions.keys() & prior.keys(), '重复新增')
        for k,x in additions.items():
            check(x['选本SHA256']==ready[k]['存本SHA256'] and x['作品']==ready[k]['作品'],k)
            check(x['公开范围']=='仅公开书目' and not x['正文入口'], k+'公开范围')
        if '2390-01' in additions:
            check(additions['2390-01']['选本SHA256']!=prior['2390']['选本SHA256'],'2390异版')
    audit = keyed(read('release-046.csv'))
    check(set(audit)==set(keyed(read('release-additions-045.csv')))|{'2078','2237','2390','2390-01','2618'},'核查范围')
    check({k for k,x in audit.items() if x['批前署名']!=x['本批署名']}=={'2246'}, '补署范围')
    for tag in ('016','045'):
        check(keyed(read(f'review-{tag}.csv'))['2246']['署名']=='伊格德拉修',tag)
    check(ready['2246']['署名']==catalog['2246']['署名']==audit['2246']['本批署名']=='忧国骑士 / 伊格德拉修','2246补署')
    count = 0
    for k,x in audit.items():
        if k in prior:
            check((x['作品'],x['批前署名'],x['批前存本SHA256'])==tuple(prior[k][f] for f in ('作品','署名','选本SHA256')),k)
        for n in '一二三四':
            link, digest = x['证据'+n], x['行段'+n+'SHA256']
            if not link and not digest:
                continue
            match = re.fullmatch(r'https://github\.com/lzjluzijie/(lgqm|beichao|lgqm-sjk)/blob/([0-9a-f]{40})/([^#]+)#L(\d+)-L(\d+)', link)
            check(match and re.fullmatch(r'[0-9a-f]{64}',digest), k+n)
            name, sha, file, start, end = match.groups()
            a, b = int(start), int(end)
            check(1 <= a <= b,k+n)
            if dirs:
                lines = git(dirs[name],sha,unquote(file)).splitlines()
                data = ('\n'.join(lines[a-1:b])+'\n').encode()
                check(b<=len(lines) and hashlib.sha256(data).hexdigest()==digest,k+n)
            count += 1
    check(count==37,'证据数')
    pending = keyed(read('handoff-046.csv'))
    before = keyed(read('handoff-020.csv'))
    check(len(pending)==19 and len(pending.keys() & before.keys())==13,'批前待核')
    for k,x in pending.items():
        case = prior[k]
        check(case['作品']==x['作品'] and case['选本SHA256'].startswith(x['选本指纹']) and len(x['选本指纹'])>=12,k)
        check(x['公开范围']==case['公开范围'] and x['达标目录'].lower()==case['目录'].lower(),k)
        check(all(x['批前'+field]=='待核' for field in ('音频','视频','投稿')),k)
        file, line = x['依据表行'].split('#L')
        check(file==('handoff-020.csv' if k in before else 'project-'+case['核稿批次']+'.csv'),k)
        row = read(file)[int(line)-2]
        check(row['编号']==k,k)
        if k in before:
            check(all(x[f]==row[f] for f in ('底稿范围','选本指纹','对照分集')) and row['复核依据']==x['底稿核对'],k)
    if args.baseline:
        def snapshot(file):
            return keyed(list(csv.DictReader(io.StringIO(git(base,revision,file).lstrip('\ufeff')))))
        old = snapshot('sources/cloud/catalog.csv')
        for k,x in audit.items():
            check(all(x['批前'+field]==old[k][field] for field in ('署名','分类','存本SHA256')),k)
        prod = snapshot('production/list.csv')
        check({k for k,x in prod.items() if x['可开始制作']=='是'}==set(prior),'045制作表范围')
        for k in prior:
            expected = '待核' if k in pending else '未见'
            check(all(prod[k][f]==expected for f in ('已生成音频','已制成视频','已上传B站')),k)
        for k,x in pending.items():
            check(all(x[a]==prod[k][b] for a,b in [('选本指纹','版本指纹'),('底稿范围','底稿范围'),('批前成品依据','成品依据')]),k)
    print('046核查11项，37处'+('行段验真' if dirs else '索引')+'，批前成品待核19项'+('已复验原表' if args.baseline else '')+'。当前达标目录共%d项。'%len(ready))

if __name__ == '__main__':
    main()
