"""第053批授权上下文、旧附录及北朝分段复验。仅用批前存档，不假设批次结束后的达标数量。"""
import argparse
import csv
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import unquote

here = Path(__file__).resolve().parent
refs = {'lzjluzijie/lgqm':'a4f7b3385a6ddd115abd1633f8e205a67c60076f',
        'lzjluzijie/beichao':'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa',
        '279760132/lgqm-supplement':'5964eaf7b6c8a39f5b4442c44b7146e96cd1a7d8'}
ids = set('2227 2633 2767 2719 S0373 2118 2122 2038 2706 2827'.split())

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(s):
    return sha256(s.encode()).hexdigest()

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())

def clean(s):
    s = re.sub(r'\[\[[^|\]]+\|([^\]]+)\]\]',r'\1',s)
    return norm(re.sub(r'!\[\]\(https?://[^)]+\)|<[^>]*>|https?://\S+|\[\[Image:[^\n]+','',s).replace('{{Quote|','').replace('}}',''))

def span(ls, a, b):
    check(1<=a<=b<=len(ls),'行段越界')
    return '\n'.join(ls[a-1:b])+'\n'

@lru_cache(None)
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))

@lru_cache(None)
def source(root, rev, filename):
    raw = subprocess.check_output(['git','-C',root,'show',rev+':'+filename])
    return raw.decode().splitlines()

def ranges(rule):
    check(re.fullmatch(r'\d+(?:-\d+)?(?:\+\d+(?:-\d+)?)*',rule),rule)
    return [(int(x.split('-')[0]),int(x.split('-')[-1])) for x in rule.split('+')]

def take(data,rule):
    return '\n\n'.join(span(data,a,b).strip('\n') for a,b in ranges(rule))+'\n'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud', type=Path, default=here)
    parser.add_argument('--sources',nargs=2,metavar=('LGQM','BEICHAO'))
    parser.add_argument('--library',type=Path,help='获准读取的历史书库根目录')
    parser.add_argument('--archive',type=Path,help='获准读取的各批次存档目录')
    args = parser.parse_args()
    archive = args.archive or (args.library.parent/'cloud' if args.library else None)
    cloud = args.cloud
    roots = dict(zip(refs,args.sources or ()))
    verified = 0
    @lru_cache(None)
    def verify(link,digest):
        nonlocal verified
        m = re.fullmatch(r'https://github\.com/([^/]+/[^/]+)/blob/([0-9a-f]{40})/([^#]+)#L(\d+)-L(\d+)',link)
        check(m and re.fullmatch('[0-9a-f]{64}',digest),link)
        repo,rev,path,a,b = m.groups()
        a,b = int(a),int(b)
        check(refs.get(repo)==rev and 0<a<=b,link)
        if repo=='279760132/lgqm-supplement':
            check(path in ('sources/collection-6-parts.csv','sources/cloud/annex-014.csv'),link)
            data = (cloud.parent/path.split('/',1)[1]).read_text(encoding='utf-8').splitlines()
        elif roots:
            data = source(roots[repo],rev,unquote(path))
        else:
            return None
        text = span(data,a,b)
        check(sha(text)==digest,link)
        verified += 1
        return text

    prior = {x['编号']:x for x in rows(cloud/'release-033.csv')}
    evidence = rows(here/'release-053.csv')
    check(len(evidence)==len(ids) and {x['编号'] for x in evidence}==ids,'证据范围')
    raw = {}
    for item in evidence:
        k = item['编号']
        old = prior[k]
        check(item['批前选本SHA256']==old['选本SHA256'] and item['作品']==old['作品'] and
              item['批前署名']==old['署名'],k+'书目')
        check(old['公开范围']=='仅公开书目' and not old['正文入口'] and
              item['公开核定']=='仅书目，未核得整篇异站转载许可',k+'公开范围')
        for col in '一二三四五':
            link,h = item['证据'+col],item['行段'+col+'SHA256']
            if link or h:
                raw[k,col] = verify(link,h)
    check(len(raw)==36,'定位数')
    @lru_cache(None)
    def historic(k,n):
        tag = prior[k]['核稿批次']
        record, = [r for r in rows(cloud/f'annex-{tag}.csv') if r['编号']==k and int(r['顺序'])==n]
        if archive:
            data = (archive/tag/k/'附录'/f'{n:03}.txt').read_bytes()
            check(sha256(data).hexdigest()==record['SHA256'],k+'原附录')
            return record,data.decode().splitlines()
        return record,None
    expect = {'2227':[3,4,5,6],'2633':[2,3],'2767':[2],'2719':[3,4],'S0373':[3]}
    offsets = defaultdict(set)
    totals = Counter()
    seq = Counter()
    stats = Counter()
    for x in rows(here/'boundaries-053.csv'):
        k,n,cat = x['编号'],int(x['附录号']),x['类别']
        check(k in expect and n in expect[k] and cat in ('补篇','附记','分隔'),k+'范围')
        old = prior[k]
        record,data = historic(k,n)
        check(x['附录SHA256']==record['SHA256'] and x['原批']==old['核稿批次'] and
              x['署名']==old['署名'],k+'历史表')
        seq[k,cat] += 1
        check(int(x['序号'])==seq[k,cat] and x['分段说明'],k+'分段')
        for col in ['行段SHA256','归一SHA256']:
            check(re.fullmatch('[0-9a-f]{64}',x[col]),k+col)
        for a,b in ranges(x['附录行']):
            indices = set(range(a,b+1,2))
            check(indices and a%2==b%2==1 and not offsets[k,n]&indices,k+'重段')
            offsets[k,n].update(indices)
        totals[k,n] += int(x['非空白字符'])
        stats[cat] += int(x['非空白字符'])
        if archive:
            part = take(data,x['附录行'])
            check(sha(part)==x['行段SHA256'] and len(''.join(part.split()))==int(x['非空白字符']),k+'分段字节')
            check(len(norm(part))==int(x['归一字符']) and sha(norm(part))==x['归一SHA256'],k+'分段归一')
        if k=='S0373':
            check(x['来源']==record['来源'] and x['来源'].endswith('#pid532471853') and
                  record['SHA256'] in raw[k,'一'] and record['SHA256'] in raw[k,'二'],k+'原楼')
            check(not x['旧页行'] and not x['来源整段SHA256'],k+'原楼依据')
            if archive:
                check(data[6]=='-'*106 and len(data)==9,k+'分隔')
            continue
        parts = ranges(x['旧页行'])
        first,last = parts[0][0],parts[-1][1]
        link = x['来源']
        check(link.split('#')[0]==record['来源'].split('#')[0] and link.endswith(f'#L{first}-L{last}'),k+'定位')
        segment = verify(link,x['来源整段SHA256'])
        if roots:
            selected = ''.join(span(segment.splitlines(),a-first+1,b-first+1) for a,b in parts)
            check(sha(clean(selected))==x['归一SHA256'] and len(clean(selected))==int(x['归一字符']),k+'旧页')
    check(stats=={'补篇':14846,'附记':431,'分隔':106} and
          sum(count for (k,t),count in seq.items() if t=='补篇')==13,'补篇统计')
    for k,ns in expect.items():
        for n in ns:
            record,data = historic(k,n)
            check(totals[k,n]==int(record['非空白字符']),k+'附录全长')
            if archive:
                check(offsets[k,n]=={i for i,x in enumerate(data,1) if x.strip()},k+'附录覆盖')
    matches = rows(here/'matches-053.csv')
    check(len(matches)==13,'异本比对')
    for x in matches:
        k,n = x['编号'],int(x['附录号'])
        check(k in expect and n in expect[k],k+'分件')
        a,b = ranges(x['北朝行'])[0]
        link = x['原发位置']
        check(link.endswith('/'+x['北朝帖']+f'.md#L{a}-L{b}') and
              re.fullmatch('[a-f0-9]{64}',x['归一SHA256']),k+'北朝')
        other = verify(link,x['原发整段SHA256'])
        if roots:
            check(sha(clean(other))==x['归一SHA256'] and len(clean(other))==int(x['归一字符']),k+'原帖归一')
        if archive:
            part = take(historic(k,n)[1],x['附录行'])
            check(sha(norm(part))==x['归一SHA256'],k+'异本比对')
    if roots:
        check('以下为补充段落' in raw['2767','二'] and '外传说明' in raw['2767','三'],'2767分界')
        check('GPL' in raw['2767','五'] and '引用' in raw['2767','五'],'2767答复')
        check('征得本人同意后转到这里' in raw['2719','一'],'2719转帖')
        check('百度' in raw['2118','一'] and '写完' in raw['2118','三'],'2118异议与时序')
        check('海盗和scat' in raw['2706','二'] and raw['2706','二']==raw['2827','二'],'同署名')
        check('临高启明WIKI' in raw['2122','二'] and '尽管拿去' in raw['2122','二'],'2122上下文')
    print('053核验10项、36处依据、10份旧附录拆出17段，含13件补篇候选。'+
          (f'核验{verified}个不同来源行段。' if roots else '已检查公库元数据。')+
          ('另核存档字节和异本。' if archive else ''))

if __name__=='__main__':
    main()
