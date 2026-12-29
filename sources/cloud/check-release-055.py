"""核对六部十二则的旧页、历史稿、原批附录及北朝回帖。"""
import argparse
import csv
import difflib
import hashlib
import io
import re
import subprocess
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
WIKI = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NORTH = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
BASE = 'e77fd70f74a3115e166f64d09ca127e7fb6f4bae'
EXPECTED = {'2115':489,'2912':236,'2913':387,'2229':515,'2882':418,'2578':799}

def check(ok, label):
    if not ok:
        raise ValueError(label)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())

@lru_cache(None)
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))

@lru_cache(None)
def read(root,rev,path):
    return subprocess.check_output(['git','-C',root,'show',rev+':'+path]).decode('utf-8-sig')

def plain(s):
    return re.sub(r"<br />|={2,3}|\{\{quote\||\}\}|'{2,3}|^\|",'',s).strip()

def old(k,lines):
    return '\n\n'.join(s for s in lines if s and not
        (k in ('2882','2578') and s.startswith(('作者:','作者：'))))+'\n'

def compare(cloud,archive,bodies):
    def public(name):
        return read(cloud.resolve().parents[1],BASE,'sources/cloud/'+name)
    tags = dict(re.findall(r'^\| \[([\w-]+)\]\((\d+)\.md#',public('ready/README.md'),re.M))
    keys = list(csv.DictReader(io.StringIO(public('ready.csv'))))
    check(len(keys)==len(tags)==695,'第053批对照范围')
    samples = set()
    for t in bodies:
        x = norm(t.split('\n\n',1)[1])
        samples.update(x[i:i+20] for i in (0,len(x)//3,len(x)//2,len(x)-20))
    for x in keys:
        k = x['编号']
        batch = tags[k]
        p = archive/batch
        f = p/'开工'/k/'整理正文.txt' if batch=='013' else p/k/'02 整理正文.txt'
        data = f.read_bytes()
        check(sha(data)==x['存本SHA256'],k+'对照原本')
        t = norm(data.decode())
        check(all(v not in t for v in samples),k+'命中核查片段')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=HERE)
    p.add_argument('--sources',nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--archive',type=Path)
    p.add_argument('--library',type=Path)
    p.add_argument('--compare',action='store_true',help='另对照第053批的695份选本，需完整公库历史、来源仓和存档')
    args = p.parse_args()
    archive = args.archive or (args.library.parent/'cloud' if args.library else None)
    cloud = args.cloud
    if args.compare:
        check(archive and args.sources,'复核存档和来源参数')
    seen = 0
    def source(url,digest):
        nonlocal seen
        m = re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([0-9a-f]{40})/([^#]+)#L([0-9]+)-L([0-9]+)',url)
        check(m,url)
        repo,rev,path,start,end = m.groups()
        a,b = int(start),int(end)
        index = int(repo=='beichao')
        check(1<=a<=b and rev==(NORTH if index else WIKI),url)
        if args.sources:
            lines = read(args.sources[index],rev,unquote(path)).splitlines()
            check(b<=len(lines) and sha(('\n'.join(lines[a-1:b])+'\n').encode())==digest,url)
            seen += 1
            return lines
    f,g = HERE/'release-055.csv',HERE/'boundaries-055.csv'
    check(sha(f.read_bytes())=='d07c38b93df5199a30524692a32e947f7ea3526ffe060b5c2551ce9c2dbf23c3','说明表')
    check(sha(g.read_bytes())=='acb613114ca7843c3dbae5cb25853133161c272dd087ee1b967158a61aa314b4','分段表')
    prior = {x['编号']:x for name in ('release-033','release-additions-034') for x in rows(cloud/(name+'.csv'))}
    check(len(rows(f))==20 and len(rows(g))==12,'记录数')
    for x in rows(f):
        k = x['编号']
        r = prior[k]
        check(r['核稿批次']==x['原批'] and r['作品']==x['作品'] and r['署名']==x['批前署名']
              and r['选本SHA256']==x['批前选本SHA256'],k)
        source(x['来源'],x['行段SHA256'])
    counts = Counter()
    bodies = []
    for x in rows(g):
        k,tag,i = x['编号'],x['原批'],int(x['顺序'])
        check(prior[k]['核稿批次']==tag,k)
        counts[k] += int(x['非空白字符'])
        t = source(x['旧页定位'],x['旧页行段SHA256'])
        north = source(x['北朝定位'],x['北朝行段SHA256']) if x['北朝定位'] else None
        def confirm(v):
            check(sha(v.encode())==x['整理SHA256'] and sha(norm(v).encode())==x['归一SHA256']
                  and len(''.join(v.split()))==int(x['非空白字符']),k+'分段')
        if t:
            numbers = list(map(int,x['旧页行'].split('/')))
            check(x['旧页定位'].endswith(f'#L{numbers[0]}-L{numbers[-1]}'),k+'范围')
            v = '\n\n'.join(plain(t[n-1]) for n in numbers)+'\n'
            check(x['原帖'] in t[16 if k=='2912' else 10],k+'原帖')
            confirm(v)
            bodies.append(v)
            if north:
                a,b = [(294,300),(346,348),(204,208)][i-1]
                header = [292,330,196][i-1]
                check(north[header-1].startswith(x['分件署名']+' 于 '),k+'北朝署名')
                s = '\n\n'.join(north[a-1:b:2])+'\n'
                if i==2:
                    check(s.startswith('都是') and 'lnsyjb' in north[335],k+'回引')
                    s = '某元老痛斥：\n\n此'+s[2:]
                if i==3:
                    check(north[159]==north[199].removeprefix('> ') and '念力' in north[197],k+'构思来源')
                    s = '事件余波\n\n'+s.replace(' ','')
                check(s==v,k+'异本差异')
            else:
                check(x['分件署名'] in '\n'.join(t[numbers[0]-1:numbers[-1]] if k in ('2578','2882') else t[:20]),k+'署名')
            if k=='2913' and archive:
                y = (archive/'020/2230/02 整理正文.txt').read_bytes()
                check(sha(y)==prior['2230']['选本SHA256'] and
                      difflib.SequenceMatcher(None,norm(v),norm(y.decode()),autojunk=False).find_longest_match().size==4,'2913与2230')
        if x['附录号']:
            n = int(x['附录号'])
            entry, = [z for z in rows(cloud/f'annex-{tag}.csv') if z['编号']==k and int(z['顺序'])==n]
            check(entry['SHA256']==x['附录SHA256'],k+'原附录')
            if archive:
                data = (archive/tag/k/'附录'/f'{n:03}.txt').read_bytes()
                check(sha(data)==entry['SHA256'],k+'附录原件')
                confirm(old(k,data.decode().splitlines()))
        if args.library and x['历史稿起行']:
            file, = args.library.glob('*底稿总集/历史底稿/*/'+k+' *.txt')
            data = file.read_bytes()
            check(sha(data)==x['历史文件SHA256'],k+'历史稿')
            confirm(old(k,data.decode().splitlines()[int(x['历史稿起行'])-1:int(x['历史稿止行'])]))
    check(counts==EXPECTED,'分件统计')
    if args.compare:
        compare(cloud,archive,bodies)
    print('055 六部十二件，共2844字。'+(f'复验{seen}处来源。' if seen else '')+
          ('另核第053批695份选本。' if args.compare else ''))

if __name__=='__main__':
    main()
