"""第049批旧页、北朝回帖和第013批分段复验。仅用批前存档，不假设批次结束后的达标数量。"""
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
        '279760132/lgqm-supplement':'2cfbb337921bde1a70e4fdfcd6af8e7b2e70b2b3'}
ids = {'2489','2175','2601','2326','2203'}
evidence_ids = ids | {'2497','2309','2393','S0071'}

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(s):
    return sha256(s.encode()).hexdigest()

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())

def clean(s):
    return norm(re.sub('<[^>]*>', '', s).replace('{{Quote|','').replace('}}',''))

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

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud', type=Path, default=here)
    parser.add_argument('--sources',nargs=2,metavar=('LGQM','BEICHAO'))
    parser.add_argument('--library',type=Path,help='获准读取的历史书库根目录')
    args = parser.parse_args()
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
            check(path=='sources/cloud/annex-048.csv',link)
            data = (cloud/'annex-048.csv').read_text(encoding='utf-8').splitlines()
        elif roots:
            data = source(roots[repo],rev,unquote(path))
        else:
            return None
        text = span(data,a,b)
        check(sha(text)==digest,link)
        verified += 1
        return text

    prior = {}
    for label in ['release-033.csv']+[f'release-additions-{i:03}.csv' for i in range(34,49)]:
        for item in rows(cloud/label):
            prior[item['编号']] = item
    for item in rows(cloud/'review-048.csv'):
        if item['分类']!='A':
            prior.pop(item['编号'],None)
    check('2868' not in prior and all(prior[k]['核稿批次']=='048' for k in ['2132','2333']),'048调档')
    evidence = rows(here/'release-049.csv')
    check(len(evidence)==len(evidence_ids) and {x['编号'] for x in evidence}==evidence_ids,'证据范围')
    raw = {}
    for row in evidence:
        k = row['编号']
        check(row['批前选本SHA256']==prior[k]['选本SHA256'] and row['作品']==prior[k]['作品'],k)
        check(prior[k]['公开范围']=='仅公开书目' and not prior[k]['正文入口'],k+'公开范围')
        for col in '一二三四五六':
            url,h = row['证据'+col],row['行段'+col+'SHA256']
            if url or h:
                raw[k,col] = verify(url,h)
    check(len(raw)==36,'定位数')

    pieces = defaultdict(list)
    for row in rows(cloud/'ready-parts-013.csv'):
        pieces[row['编号']].append(row)
    appendix = defaultdict(list)
    for row in rows(cloud/'ready-annex-013.csv'):
        appendix[row['编号']].append(row)
    groups = defaultdict(list)
    for row in rows(here/'boundaries-049.csv'):
        groups[row['编号']].append(row)
    check(set(groups)==ids,'分段范围')
    originals = {}
    for k,parts in groups.items():
        old = prior[k]
        check(len(pieces[k])==1 and not appendix[k] and old['附录复验数']=='0',k+'既有附录')
        check(old['选本SHA256']==pieces[k][0]['SHA256'],k+'批前正文')
        if args.library:
            file, = args.library.glob('*续校/*/'+k+' */02*.txt')
            data = file.read_bytes()
            check(sha256(data).hexdigest()==old['选本SHA256'],k+'原文')
            originals[k] = data.decode().splitlines()
        pos = 1
        seq = Counter()
        for item in parts:
            category = item['类别']
            seq[category] += 1
            check(seq[category]==int(item['序号']) and item['013选本SHA256']==old['选本SHA256'],k)
            left,right = int(item['013起行']),int(item['013止行'])
            check(left==pos and left<=right and item['署名'].strip(),k+'行序')
            pos = right+2
            check(re.fullmatch('[a-f0-9]{64}',item['归一SHA256']) and re.fullmatch('[a-f0-9]{64}',item['行段SHA256']),k)
            url = item['旧页定位']
            check(url.endswith('#L'+item['旧页起行']+'-L'+item['旧页止行']),k+'旧页')
            section = verify(url,item['旧页行段SHA256'])
            if roots:
                check(len(clean(section))==int(item['归一字符']) and sha(clean(section))==item['归一SHA256'],k+'旧页归一')
            if args.library:
                lines = originals[k]
                text = span(lines,left,right)
                check(left==1 or lines[left-2]=='',k+'分隔')
                check(len(''.join(text.split()))==int(item['非空白字符']) and sha(text)==item['行段SHA256'],k+'行段')
                check(len(norm(text))==int(item['归一字符']) and sha(norm(text))==item['归一SHA256'],k+'归一')
        counts = {'2326':{'正文':6},'2203':{'正文':2}}
        check(seq==counts.get(k,{'正文':1,'附录':1}) and pos-2==int(pieces[k][0]['止行']),k+'分件')
        check(sum(int(row['非空白字符']) for row in parts)==int(pieces[k][0]['非空白字符']),k+'字数')
    check(verified==(50 if roots else 2),'来源数')
    oldparts = pieces['2497']
    check(oldparts[21]['分件名']=='分类机' and oldparts[21]['起行']=='1555' and
          oldparts[24]['起行']=='1993' and len(appendix['2497'])==1,'2497旧卷')
    if args.library:
        file, = args.library.glob('*续校/*/2497 */03*.txt')
        check(sha256(file.read_bytes()).hexdigest()==appendix['2497'][0]['SHA256'],'2497附录')
        title = file.read_text().splitlines()[10]
        check(title==oldparts[21]['分件名'],'2497题头')
    if roots:
        def bc(n):
            return source(roots['lzjluzijie/beichao'],refs['lzjluzijie/beichao'],f'content/beichao/{n}.md')
        def wiki(name):
            return source(roots['lzjluzijie/lgqm'],refs['lzjluzijie/lgqm'],f'data/wikitext/{name}.txt')
        for k,ns in {'2489':[(560803,12,104)],'2175':[(600812,12,26)],'2601':[(96211,12,42),(96211,62,82)]}.items():
            text = clean(verify(groups[k][0]['旧页定位'],groups[k][0]['旧页行段SHA256']))
            if k=='2489':
                check(text[2441:2447]=='衡字1号文件','2489题名')
                text = text[:2441]+text[2447:]
            if k=='2175':
                text = text[12:]
            check(text==norm(''.join(span(bc(n),a,b) for n,a,b in ns)),k+'回帖边界')
        t = wiki('宋使访大明')
        check(norm(span(t,65,71)+span(t,75,75))==norm(raw['2326','四']),'最多四两异本')
        t = wiki('机械式计算机的诞生')
        check('分类机' in t[1727] and '分类机' in bc(707914)[4243] and t[1730]==bc(707914)[4245],'2497题头')
        check('全文完' in t[2186] and '全文完' in bc(707914)[4689],'2497篇末')
        check(wiki('澳宋---真实的历史，虚假的谎言')[326].startswith('|“'),'2309排版')
    print('049复核9项36处来源、5稿14段。'+('核验旧页及回帖。' if roots else '已检查公库元数据。')+
          ('另验五份历史正文和2497附录。' if args.library else ''))

if __name__=='__main__':
    main()
