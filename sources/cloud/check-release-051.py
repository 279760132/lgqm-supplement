"""第051批旧页、北朝回帖和第013批分段复验。仅用批前存档，不假设批次结束后的达标数量。"""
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
        'lzjluzijie/beichao':'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'}
counts = {'2157':(5,2),'2717':(24,1),'2406':(4,1),'2469':(4,0),'2088':(4,0),'2452':(2,0),'2250':(2,0)}

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(s):
    return sha256(s.encode()).hexdigest()

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())

def clean(s):
    return norm(re.sub(r'<[^>]*>|https?://\S+|\[\[Image:[^\n]+', '', s).replace('{{Quote|','').replace('}}',''))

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
        if roots:
            data = source(roots[repo],rev,unquote(path))
        else:
            return None
        text = span(data,a,b)
        check(sha(text)==digest,link)
        verified += 1
        return text

    prior = {x['编号']:x for x in rows(cloud/'release-033.csv')}
    evidence = rows(here/'release-051.csv')
    check(len(evidence)==len(counts) and {x['编号'] for x in evidence}==set(counts),'证据范围')
    raw = {}
    for item in evidence:
        k = item['编号']
        old = prior[k]
        check(item['批前选本SHA256']==old['选本SHA256'] and item['作品']==old['作品'] and
              item['批前署名']==old['署名'] and old['核稿批次']=='013',k+'书目')
        check(old['公开范围']=='仅公开书目' and not old['正文入口'] and item['公开核定']=='仅书目，未核得整篇异站转载许可',k+'公开范围')
        for col in '一二三四五六':
            link,h = item['证据'+col],item['行段'+col+'SHA256']
            if link or h:
                raw[k,col] = verify(link,h)
    check(len(raw)==39,'定位数')
    pieces = defaultdict(list)
    for item in rows(cloud/'ready-parts-013.csv'):
        pieces[item['编号']].append(item)
    appendix = defaultdict(list)
    for item in rows(cloud/'ready-annex-013.csv'):
        appendix[item['编号']].append(item)
    @lru_cache(None)
    def history(k):
        f, = args.library.glob('*续校/*/'+k+' */02*.txt')
        return f.read_bytes()
    notes = rows(here/'notes-051.csv')
    check(len(notes)==2 and [x['历史行'] for x in notes]==['1','33'],'2452漏段')
    for item,n in zip(notes,(39,83)):
        check(item['编号']=='2452' and item['历史件']=='2' and
              item['旧页定位'].endswith(f'#L{n}-L{n}'),'2452回补位置')
        for col in ('历史件SHA256','历史行SHA256','归一SHA256'):
            check(re.fullmatch('[0-9a-f]{64}',item[col]),'2452'+col)
        text = verify(item['旧页定位'],item['旧页行SHA256'])
        if roots:
            check(sha(text.replace("'"*3,''))==item['历史行SHA256'] and
                  sha(clean(text))==item['归一SHA256'],'2452回补原字')
        if args.library:
            body = history('2452')
            check(sha256(body).hexdigest()==item['历史件SHA256'],'2452历史件')
            i = int(item['历史行'])
            line = span(body.decode().splitlines(),i,i)
            check(sha(line)==item['历史行SHA256'] and sha(norm(line))==item['归一SHA256'] and
                  len(''.join(line.split()))==int(item['非空白字符']),'2452历史行')
    groups = defaultdict(list)
    for item in rows(here/'boundaries-051.csv'):
        groups[item['编号']].append(item)
    check(set(groups)==set(counts),'分段范围')
    status, = [x for x in rows(cloud/'quotes-013.csv') if x['编号']=='2157']
    checked = {int(x['行号']) for x in rows(cloud/'punctuation-013.csv') if x['编号']=='2157'}
    check(len(checked)==26 and status['整理SHA256']==prior['2157']['选本SHA256'],'2157原校稿')
    for k,parts in groups.items():
        old = prior[k]
        check(len(pieces[k])==int(old['分章复验数'])==(4 if k=='2157' else 1),k+'013分章')
        check(not appendix[k] and old['附录复验数']=='0',k+'013附录')
        if k!='2157':
            check(pieces[k][0]['SHA256']==old['选本SHA256'],k+'013选本')
        if args.library:
            original = history(k).decode()
            manuscript = original
            if k=='2452':
                manuscript = '\n\n'.join(x for i,x in enumerate(original.splitlines(),1)
                                           if x and i not in (1,33))+'\n'
            if k=='2157':
                check(sha(original)==status['基线SHA256'] and
                      sha(norm(original))==status['归一SHA256'],k+'校订前')
                # 只重放013校记指定的行，重放结果须与历史校后指纹相同。
                ls = original.splitlines()
                for i in sorted(checked):
                    current = iter('“”'*len(ls[i-1]))
                    ls[i-1] = re.sub('[“”"]',lambda m: next(current),ls[i-1])
                manuscript = '\n'.join(ls)+'\n'
                check(sha(manuscript)==old['选本SHA256'],'2157校后全文')
                check([int(x['起行']) for x in pieces[k]]==[1,21,85,151],k+'旧章序')
            else:
                check(sha(manuscript)==old['选本SHA256'],k+'历史还原')
        pos = 1
        seq = Counter()
        chunks = []
        for item in parts:
            category = item['类别']
            seq[category] += 1
            check(category in ('正文','附录') and seq[category]==int(item['序号']) and
                  item['013选本SHA256']==old['选本SHA256'],k+'序号')
            left,right = int(item['013起行']),int(item['013止行'])
            check(left==pos and left<=right and item['署名']==old['署名'] and item['分段说明'],k+'行序')
            pos = right+2
            check(re.fullmatch('[a-f0-9]{64}',item['归一SHA256']) and
                  re.fullmatch('[a-f0-9]{64}',item['行段SHA256']),k+'指纹')
            url = item['旧页定位']
            check(url.endswith('#L'+item['旧页起行']+'-L'+item['旧页止行']),k+'旧页')
            check(url.split('#')[0]==pieces[k][0]['来源'].split('#')[0],k+'来源')
            section = verify(url,item['旧页行段SHA256'])
            if roots:
                if k=='2452' and left==23:
                    ls = section.splitlines()
                    section = span(ls,1,10)+span(ls,19,19)
                check(len(clean(section))==int(item['归一字符']) and
                      sha(clean(section))==item['归一SHA256'],k+'旧页归一')
                if k=='2406' and left!=1:
                    section = '\n'.join(section.splitlines()[1:])
                if k!='2717' or left!=1:
                    chunks.append(clean(section))
            if args.library:
                excerpt = span(manuscript.splitlines(),left,right)
                check(sha(excerpt)==item['行段SHA256'],k+'行段')
                check(len(''.join(excerpt.split()))==int(item['非空白字符']) and
                      len(norm(excerpt))==int(item['归一字符']) and
                      sha(norm(excerpt))==item['归一SHA256'],k+'归一')
        check((seq['正文'],seq['附录'])==counts[k],k+'分类')
        check(pos-2==int(pieces[k][-1]['止行']),k+'013篇末')
        check(sum(int(x['非空白字符']) for x in parts)==sum(int(x['非空白字符']) for x in pieces[k]),k+'字数')
        if roots and k=='2717':
            check(norm(raw[k,'三'])==''.join(chunks),'2717首帖')
            check('沪游杂记' in raw[k,'二'] and 'corsola' in raw[k,'五'],'2717改编与回帖')
        if roots and k=='2406':
            first = span(raw[k,'四'].splitlines(),3,45)
            text = norm(re.sub(r'https?://[^\] )]+','',first))
            check(text==''.join(chunks) and '205903' in first and
                  'author: pwatx' in raw[k,'三'],'2406主帖及前帖')
    if roots:
        check('上述名单' in raw['2452','六'] and '鸣谢' in raw['2452','六'],'2452后记')
        w = source(roots['lzjluzijie/lgqm'],refs['lzjluzijie/lgqm'],
                   'data/'+unquote(groups['2469'][0]['旧页定位'].split('/data/')[1].split('#')[0]))
        marks = []
        for i,j in zip((13,15,17,25,27,29,33,35,39,41,45),(45,47,49,61,63,65,73,75,79,81,85)):
            x = w[j-1]
            marks.append(''.join(re.findall('[”“]',x)))
            if args.library:
                check(x==history('2469').decode().splitlines()[i-1],'2469引号行')
        check(all(re.fullmatch('(?:”“)+',m) for m in marks) and sum(map(len,marks))==26,'2469反向引号')
    print('051复核7项39处来源、013旧稿49段、2452两处回补。'+
          (f'实核{verified}个不同来源行段。' if roots else '已检查公库元数据。')+
          ('另核七份历史原稿。' if args.library else ''))

if __name__=='__main__':
    main()
