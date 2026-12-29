"""核验第048批来源、旧指纹、作者回帖及2132分段。无需读取当前达标总数。"""
import argparse
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import unquote

here = Path(__file__).resolve().parent
wiki = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
bc = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
refs = {'lgqm':wiki,'beichao':bc}
old_main = '62e9cdf9b2e9a4dca5ca8c1f7c34530e46bd376c117746424d42012b84f2b548'
old_extra = '7f445f6f98aabdc239f806bf223525db382b007ab2143d07e330e668aabfad5b'

def check(valid, key):
    if not valid:
        raise ValueError(key)

def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def digest(s):
    return sha256(s.encode()).hexdigest()

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())

@lru_cache(None)
def lines(repo, ref, path):
    return ['']+subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()

def segments(original, repos, fingerprint):
    data = rows(here/'segments-048.csv')
    check(len(data)==24,'2132段数')
    texts = {}
    if repos:
        texts = {'旧页': lines(repos['lgqm'],wiki,'data/wikitext/临高英雄记.txt'),
                 **{'北朝'+n:lines(repos['beichao'],bc,'content/beichao/'+n+'.md') for n in ('5448','599236')}}
        inferred = '\n\n'.join(texts['旧页'][int(x['旧页行'])].replace("'''",'').strip() for x in data)+'\n'
        check(digest(inferred)==fingerprint, '旧页不能还原013')
        if original is not None:
            check(original==inferred,'2132旧页与归档')
        original = inferred
    if original is not None:
        texts['013'] = ['']+original.splitlines()
        check(digest(original)==fingerprint and len(texts['013'])==48,'2132批前指纹')
        for a,b,h,count in [(1,35,old_main,1952),(37,47,old_extra,325)]:
            s = '\n'.join(texts['013'][a:b+1])+'\n'
            check(digest(s)==h and len(''.join(s.split()))==count,'2132分离')
    counts = {tag:0 for tag in ('013','旧页','北朝5448','北朝599236')}
    for i,r in enumerate(data,1):
        check(r['编号']=='2132' and int(r['段序'])==i and int(r['013行'])==2*i-1,'段序')
        check(r['范围']==('主文' if i<=18 else '评论与转引附录'),'附文界线')
        for tag in counts:
            j = r[tag+'行']
            h = r[tag+'行SHA256']
            n = r[tag+'归一字']
            nh = r[tag+'归一SHA256']
            if not j:
                check(tag.startswith('北朝') and (i>18 or tag=='北朝5448' and i in (7,18))
                      and not (h or n or nh) and r[tag+'对照']=='未收该段',tag)
                continue
            check(re.fullmatch('[0-9a-f]{64}',h) and re.fullmatch('[0-9a-f]{64}',nh),tag)
            counts[tag] += 1
            if tag in texts:
                raw = texts[tag][int(j)]
                check(h==digest(raw+'\n') and nh==digest(norm(raw)) and int(n)==len(norm(raw)),tag+j)
            if tag=='旧页':
                check(r['013归一SHA256']==nh,'旧页'+j)
            if tag.startswith('北朝'):
                check((nh==r['013归一SHA256'])==(r[tag+'对照']=='归一相同'),tag+j)
    check(list(counts.values())==[24,24,16,18],'2132段数对照')
    if repos:
        old = texts['013']
        for tag,a,b,delta in [('北朝5448',17,952,[(27,29,''),(78,79,'之')]),
                              ('北朝5448',27,962,[(138,140,'')]),('北朝599236',27,186,[(129,142,'')])]:
            s = norm(old[a])
            for lo,hi,v in reversed(delta):
                s = s[:lo]+v+s[hi:]
            check(s==norm(texts[tag][b]),tag+str(b))

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--cloud',type=Path,default=here)
    cli.add_argument('--sources',nargs=2,metavar=('LGQM','BEICHAO'))
    cli.add_argument('--library',type=Path,help='已授权历史书库根目录')
    opts = cli.parse_args()
    repos = dict(zip(refs,opts.sources or ()))
    keys = set('2132 2333 2868 2398 2466 2770 2864 2406 2230 2794 2390-01 S0359 2496 2481'.split())
    data = rows(here/'release-048.csv')
    check({r['编号'] for r in data}==keys and len(data)==len(keys),'核查范围')
    prior = {}
    for file in ['release-033.csv']+[f'release-additions-{i:03}.csv' for i in range(34,48)]:
        for r in rows(opts.cloud/file):
            if r['编号'] in keys:
                prior[r['编号']] = r
    for r in rows(opts.cloud/'ready-parts-013.csv'):
        if r['编号'] in ('2132','2333','2868'):
            check(r['SHA256']==prior[r['编号']]['选本SHA256'],'第013批指纹')
    snaps = {}
    count = 0
    for row in data:
        k = row['编号']
        check(prior[k]['作品']==row['作品'] and prior[k]['选本SHA256']==row['批前选本SHA256'],k)
        check(prior[k]['公开范围']=='仅公开书目' and not prior[k]['正文入口'],k)
        for col in '一二三四五六':
            link, h = row['证据'+col],row['行段'+col+'SHA256']
            if not link and not h:
                continue
            m = re.fullmatch(r'https://github\.com/lzjluzijie/(lgqm|beichao)/blob/([a-f0-9]{40})/([^#]+)#L(\d+)-L(\d+)',link)
            check(m and re.fullmatch('[a-f0-9]{64}',h),k+col)
            repo,ref,file,a,b = m.groups()
            a,b = int(a),int(b)
            check(refs[repo]==ref and 1<=a<=b,k+col)
            count += 1
            if repos:
                text = lines(repos[repo],ref,unquote(file))
                block = '\n'.join(text[a:b+1])+'\n'
                check(b<len(text) and digest(block)==h,k+col)
                snaps[k,col] = norm(block)
    check(count==57,'行段数')
    originals = {}
    if opts.library:
        for k in '2132 2333 2868 2398 2406 2864 2466 2770 2230 2794'.split():
            path, = opts.library.glob('*续校/*/'+k+' */02*.txt')
            raw = path.read_bytes()
            check(sha256(raw).hexdigest()==prior[k]['选本SHA256'],k+'旧选本')
            originals[k] = raw.decode()
    segments(originals.get('2132'),repos,prior['2132']['选本SHA256'])
    if originals and repos:
        for k,c,a,b,n in [('2398','三',0,0,4999),('2466','四',0,18,328),('2770','三',0,0,3435),
                          ('2864','四',45,0,3021),('2406','三',780,195,1901),
                          ('2230','三',12,0,2413),('2794','四',4918,16,915)]:
            x = norm(originals[k])[a:a+n]
            check(len(x)==n and x==snaps[k,c][b:b+n],k+'同文')
        doc = lines(repos['lgqm'],wiki,'data/wikitext/对髡贼的最后一战.txt')
        back = list(range(40,57,2))+[60,63,71,75,77,87,90,92,94,103,107,109,111,113,115]
        check([norm(s) for s in originals['2333'].splitlines() if s]==[norm(doc[i]) for i in back],'2333发言顺序')
        check(originals['2868'].splitlines()[18]=='重要讨论','2868讨论界线')
    print(f'第048批证据{len(keys)}项、{count}处，2132对照24段。'+('已核原始行段。' if repos else '仅核公开表。')+
          (f'已校验历史选本{len(originals)}份。' if originals else ''))

if __name__=='__main__':
    main()
