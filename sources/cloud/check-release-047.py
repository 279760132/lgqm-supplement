"""只读核实第047批转载和题录依据。可选传入原库、北朝备份和获准读取的历史书库。"""
import argparse
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

here = Path(__file__).resolve().parent
wiki = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
bc = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
before = '05bd515a5f5270e6af939668fbf54a3f6b883d01'

def check(valid, key):
    if not valid:
        raise ValueError(key)

def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def digest(data):
    return sha256(data).hexdigest()

@lru_cache(None)
def lines(repo, ref, path):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()

def squash(s):
    return ''.join(s.split())

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--cloud', type=Path, default=here)
    cli.add_argument('--sources', nargs=2, metavar=('LGQM','BEICHAO'))
    cli.add_argument('--library', type=Path, help='可选核验官坛附记，不写入任何文件')
    opts = cli.parse_args()
    cloud = opts.cloud
    roots = dict(zip([wiki,bc],opts.sources or ()))
    evidence = rows(here/'release-047.csv')
    ids = set('S0676 2059 2062 2065 2931 2464 2526 2581 S0792 S0803 S0801 S0802 2182 N0054 N0057 2390-01 S0359 S0215 S0228'.split())
    check(len(evidence)==len(ids) and {r['编号'] for r in evidence}==ids, '核查范围')
    refs = {'lzjluzijie/lgqm':wiki, 'lzjluzijie/beichao':bc, '279760132/lgqm-supplement':before}
    found = verified = 0
    for row in evidence:
        key = row['编号']
        for col in '一二三四五六':
            link, marker = row['证据'+col],row['行段'+col+'SHA256']
            if not link and not marker:
                continue
            m = re.fullmatch(r'https://github\.com/([^/]+/[^/]+)/blob/([a-f0-9]{40})/([^#]+)#L(\d+)-L(\d+)',link)
            check(m and re.fullmatch('[a-f0-9]{64}',marker),key+col)
            name,ref,file,a,b = m.groups()
            a,b = int(a),int(b)
            file = unquote(file)
            check(refs.get(name)==ref and 1<=a<=b,key+col)
            found += 1
            if ref==before:
                check(file in {'sources/cloud/annex-'+n+'.csv' for n in ('005','019','021')},file)
                text = (cloud/Path(file).name).read_text(encoding='utf-8').splitlines()
                check(all(x.startswith(key+',') for x in text[a-1:b]),key)
            elif opts.sources:
                text = lines(roots[ref],ref,file)
            else:
                continue
            check(b<=len(text) and digest(('\n'.join(text[a-1:b])+'\n').encode())==marker,key+col)
            verified += 1
    check(found==82 and verified==(82 if roots else 4),'证据条数')
    for name in ('release-additions-046.csv','release-additions-047.csv'):
        if not (cloud/name).exists():
            continue
        for r in rows(cloud/name):
            if r['编号'] in ids:
                check(r['公开范围']=='仅公开书目' and not r['正文入口'], r['编号'])
    if opts.sources:
        def page(title):
            return ['']+lines(roots[wiki],wiki,'data/wikitext/'+title+'.txt')
        lu,qi = page('路边社'),page('启明社')
        check(squash(''.join(lu[1500:1521]))==squash(qi[2271]) and len(squash(qi[2271]))==429,'S0792同文')
        hashes = [x['SHA256'] for x in rows(cloud/'chapters-026.csv') if x['编号']=='S0792']
        body = [qi[2266].split('=',1)[1].strip()+'\n\n'+qi[2271]+'\n\n',
                qi[2078].split('=',1)[1].strip()+'\n\n'+'\n'.join(qi[2083:2090])+'\n']
        check(hashes==[digest(x.encode()) for x in body],'S0792两件选本')
        check(lu[555]==lu[719].split('=',1)[1].strip() and '4728' in lu[551] and '4724' in lu[716],'S0801声明')
        check(all('马路边' in lu[n] for n in (1284,1414,1452,1475)), 'S0801署名')
        check(lu[629]=='3月18日  '+lu[735] and lu[631:636]==lu[737:742] and 'pid=532256777' in lu[744],'4720两本')
        check(lu[477]==lu[510]+'。','4733两本')
        check(all(f'thread-{n}-' in lu[i] for i,n in [(625,4720),(731,4720),(517,4729),(473,4733),(506,4733),(495,4734)]),'S0803帖号')
        check(page('一盘棋局')[63]==lines(roots[bc],bc,'content/beichao/600944.md')[43],'2062暂止')
    if opts.library:
        for k,tag,count in [('S0359','005',3),('S0215','021',2),('S0228','019',1)]:
            old, = opts.library.glob('*/分书/'+k+' */附录')
            samples = sorted(old.glob('*.txt'))[:count]
            hashes = [r['SHA256'] for r in rows(cloud/('annex-'+tag+'.csv')) if r['编号']==k][:count]
            check(len(hashes)==count and [digest(p.read_bytes()) for p in samples]==hashes,k)
    print('047共19项，证据定位%d处，已核行段摘要%d处。'%(found,verified)+('另核6件官坛附记。' if opts.library else ''))

if __name__=='__main__':
    main()
