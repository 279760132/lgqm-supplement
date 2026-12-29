"""第054批旧刊补字、番外及附篇复验。仅用批前存档，不假设批次结束后的达标数量。"""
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
        '279760132/lgqm-supplement':'07da09ba27496b8a76c3afd6a275247c5d57048c'}
ids = set('2394 S0003 S0238 S0254 2884 2936 2825 2385'.split())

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
            check(re.fullmatch(r'sources/(?:collection-[56]-parts|cloud/(?:annex|extras|witnesses)-[0-9]{3})[.]csv',path),link)
            data = (cloud.parent/path.split('/',1)[1]).read_text(encoding='utf-8').splitlines()
        elif roots:
            data = source(roots[repo],rev,unquote(path))
        else:
            return None
        text = span(data,a,b)
        check(sha(text)==digest,link)
        verified += 1
        return text

    prior = {x['编号']:x for file in ('release-033.csv','release-additions-041.csv') for x in rows(cloud/file)}
    evidence = rows(here/'release-054.csv')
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
    check(len(raw)==28,'定位数')
    proof = rows(here/'proof-054.csv')
    check(len(proof)==15,'2394段数')
    for i,x in enumerate(proof):
        line = 7+2*i
        check(x['编号']=='2394' and x['026附录号']=='2' and int(x['附录行'])==line and
              int(x['旧页行'])==line+129 and int(x['旧刊行'])==line+65,'2394段落对应')
        for field in ['旧页','旧刊']:
            loc = x[field+'定位']
            check(loc.endswith('#L'+x[field+'行']+'-L'+x[field+'行']),loc)
            verify(loc,x[field+'行SHA256'])
        check(x['原稿行SHA256']==x['旧页行SHA256'],'2394原稿')
        if line==31:
            check([x[f] for f in ['原稿起字','原稿止字','旧刊起字','旧刊止字']]==['44','45','46','47']
                  and x['校补']=='** → 邪教','2394补字位置')
        else:
            check(x['原稿行SHA256']==x['校后行SHA256'] and x['校补']=='逐字同','2394非修订段')
        if roots:
            original = verify(x['旧页定位'],x['旧页行SHA256'])
            witness = verify(x['旧刊定位'],x['旧刊行SHA256'])
            if line==31:
                check(original[43:45]=='**' and witness[45:47]=='邪教','2394原字')
                original = original[:43]+witness[45:47]+original[45:]
            check(original==witness.lstrip('　') and sha(original)==x['校后行SHA256'],'2394逐字复核')
    @lru_cache(None)
    def historic(k,n):
        tag = prior[k]['核稿批次']
        file = 'ready-annex-013.csv' if tag=='013' else 'annex-'+tag+'.csv'
        record, = [r for r in rows(cloud/file) if r['编号']==k and int(r['顺序'])==n]
        if archive:
            book = archive/tag
            if tag=='013':
                book /= '开工'
            data = (book/k/'附录'/f'{n:03}.txt').read_bytes()
            check(sha256(data).hexdigest()==record['SHA256'],k+'原附录')
            return record,data.decode().splitlines()
        return record,None
    def prepared(k,a,text):
        if k=='2394' and a==3:
            check(text.count('**')==1,'2394双星')
            return text.replace('**','邪教')
        if k=='2936':
            ls = text.splitlines()
            check(ls[1].startswith('{{Quote|') and ls[-1]=='}}','2936引文外壳')
            return '\n\n'.join([ls[0].replace("'",'')]+[z.strip() for z in ls[2:-1] if z.strip()])+'\n'
        if k=='2825':
            ls = text.splitlines()
            check(ls[0].startswith('{{h2|') and '1.5、' in ls[0] and ls[-1]=='}}','2825标题')
            return '1.5、\n\n'+'\n'.join(ls[1:-1]).strip()+'\n'
        return text
    def crossed(data):
        out = []
        start = 0
        for idx,ln in enumerate(data.splitlines(),1):
            for mark in re.findall('[“”]',ln):
                if mark=='“':
                    check(not start,'外引嵌套')
                    start = idx
                else:
                    check(start,'无开引')
                    if start!=idx:
                        out.append(f'{start}-{idx}')
                    start = 0
        check(not start,'无闭引')
        return '/'.join(out)
    items = rows(here/'boundaries-054.csv')
    check(len(items)==22 and {x['编号'] for x in items}==ids,'选段范围')
    sections = defaultdict(list)
    counter = Counter()
    bonus = []
    for x in items:
        k,n = x['编号'],int(x['附录号'])
        a,b = int(x['附录起行']),int(x['附录止行'])
        rec,src = historic(k,n)
        check(x['附录SHA256']==rec['SHA256'] and x['原批']==prior[k]['核稿批次'] and
              x['署名']==prior[k]['署名'] and 1<=a<=b,k+'附录依据')
        group = x['类别']
        counter[group] += int(x['非空白字符'])
        sections[k,n].append((a,b))
        for col in ['原段SHA256','整理SHA256','归一SHA256']:
            check(re.fullmatch('[0-9a-f]{64}',x[col]),k+col)
        if k.startswith('S'):
            check(rec['来源']==x['来源'],k+'固定发文号')
            point = int(rec['来源'].split('pid')[-1])
            ch = [(int(c['顺序']),int(c['来源'].split('pid')[-1]))
                  for c in rows(cloud/f"chapters-{x['原批']}.csv") if c['编号']==k]
            check(x['前一主稿件次']==str(max((i for i,p in ch if p<point),default='')) and
                  x['后一主稿件次']==str(min((i for i,p in ch if p>point),default='')),k+'发文顺序')
        else:
            check(x['来源'].split('#')[0]==rec['来源'].split('#')[0],k+'来源')
        if archive:
            part = span(src,a,b)
            body = prepared(k,a,part)
            check(sha(part)==x['原段SHA256'] and sha(body)==x['整理SHA256'] and
                  sha(norm(body))==x['归一SHA256'] and len(''.join(body.split()))==int(x['非空白字符']),k+'分段')
            if k.startswith('S'):
                check(crossed(body)==x['跨段引语行'],k+'跨段引语')
            if k=='S0003':
                bonus.append(body.rstrip('\n'))
            if k=='2394' and a==3:
                for i,r in enumerate(proof):
                    check(sha(span(src,7+i*2,7+i*2))==r['原稿行SHA256'] and
                          sha(span(body.splitlines(),5+i*2,5+i*2))==r['校后行SHA256'],k+'补稿')
    check(counter=={'番外':47349,'另篇':3950,'补文':1243,'资料':187,'附记':69,'分隔':16},'选段统计')
    for (k,n),bounds in sections.items():
        check(bounds[0][0]==1 and all(b+2==c for (a,b),(c,d) in zip(bounds,bounds[1:])),k+'错序')
        if archive:
            check(bounds[-1][1]==len(historic(k,n)[1]),k+'篇尾')
    oldrows = {int(r['顺序']):r for r in rows(cloud/'annex-010.csv') if r['编号']=='S0003'}
    fixes = [r for r in rows(cloud/'extras-028.csv') if r['编号']=='S0003']
    check(len(fixes)==11 and len([x for x in items if x['编号']=='S0003'])==10,'S0003番外')
    for x in items:
        if x['编号']=='S0003':
            check(oldrows[int(x['附录号'])]['来源']==x['来源'],'S0003原帖')
    if archive:
        data = '\n\n'.join(bonus)+'\n'
        old = (archive/'028/S0003/对照/十件番外校前合本.txt').read_bytes().decode()
        check(sha(old)=='f5a4e0ac6cabc2ad3c09102f2432d05a594f6bc7100ed752017f8e9a26998155' and
              data==(archive/'028/S0003/03 番外十件.txt').read_bytes().decode() and
              sha(data)=='bab022f984dcd150ebbc41d3e514e5024cefc034bbcab6554f381900d13f6332','S0003合本')
        check(norm(data)==norm(old) and len(data.splitlines())==len(old.splitlines()) and
              {i for i,(v,w) in enumerate(zip(data.splitlines(),old.splitlines()),1) if v!=w}
              =={int(r['合本原行']) for r in fixes},'S0003校前后差异')
    if roots:
        check('盗泉子' in raw['2394','三'],'2394署名')
        single = clean(raw['2884','五'])
        check(len(single)==592 and norm(raw['2884','三'].splitlines()[2])=='髡贼食人录' and
              clean(raw['2884','二'])==norm('髡贼食人录')+single and
              norm(''.join(raw['2884','三'].splitlines()[4:]))==single,'2884单发版')
        check(clean(raw['2936','三'])==norm(''.join(raw['2936','四'].splitlines()[2:])),'2936开幕词')
        if archive:
            check(norm(''.join(historic('2884',1)[1][2:]))==single,'2884存稿')
            check(clean(raw['2936','三'])==norm(prepared('2936',1,'\n'.join(historic('2936',1)[1]))),'2936存稿')
    print('054复核8项、22段及2394旧刊15段。'+
          (f'核验{verified}处来源。' if roots else '已检查公库元数据。')+
          ('另核存稿和番外合本。' if archive else ''))

if __name__=='__main__':
    main()
