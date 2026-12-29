"""第052批旧页、北朝回帖和第013批分段复验。仅用批前存档，不假设批次结束后的达标数量。"""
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
ids = set('2042 2367 2840 2606 2422 2459 2431 S0757 S0764 S0733'.split())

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
    pieces = defaultdict(list)
    for x in rows(cloud/'ready-parts-013.csv'):
        pieces[x['编号']].append(x)
    annex = defaultdict(list)
    for x in rows(cloud/'ready-annex-013.csv'):
        annex[x['编号']].append(x)
    evidence = rows(here/'release-052.csv')
    check(len(evidence)==len(ids) and {x['编号'] for x in evidence}==ids,'证据范围')
    raw = {}
    @lru_cache(None)
    def history(k,n):
        f, = args.library.glob('*续校/*/'+k+' */0'+str(n)+'*.txt')
        return f.read_bytes()
    for item in evidence:
        k = item['编号']
        old = prior[k]
        check(item['批前选本SHA256']==old['选本SHA256'] and item['作品']==old['作品'] and
              item['批前署名']==old['署名'] and old['核稿批次']=='013',k+'书目')
        check(old['公开范围']=='仅公开书目' and not old['正文入口'] and
              item['公开核定']=='仅书目，未核得整篇异站转载许可',k+'公开范围')
        check(len(pieces[k])==1 and pieces[k][0]['SHA256']==old['选本SHA256'],k+'013选本')
        check(len(annex[k])==int(old['附录复验数'])==int(k=='2042'),k+'013附录')
        check(re.fullmatch('[0-9a-f]{64}',item['归一SHA256']) and int(item['归一字符'])>0,k+'归一指纹')
        text = verify(item['正文对照'],item['对照段SHA256'])
        if roots:
            expected = {'2840':17,'2422':3}.get(k,0)
            check(text.count('圌')==expected,k+'旧页隔字')
            u = clean(text.replace('圌',''))
            check(len(u)==int(item['归一字符']) and sha(u)==item['归一SHA256'],k+'正文对照')
        if k.startswith('S'):
            check(item['对照段SHA256']==old['选本SHA256'],k+'原发字节')
        elif args.library:
            src = history(k,2).decode().splitlines()
            a,b = {'2042':(5,81),'2367':(7,41),'2840':(1,93),'2459':(1,9),
                   '2431':(3,55)}.get(k,(1,len(src)))
            body = span(src,a,b)
            check(sha(body)==old['选本SHA256'] and sha(norm(body))==item['归一SHA256'],k+'013还原')
        for col in '一二三四五六':
            link,h = item['证据'+col],item['行段'+col+'SHA256']
            if link or h:
                raw[k,col] = verify(link,h)
    check(len(raw)==43,'定位数')
    notes = rows(here/'notes-052.csv')
    expected = {('2042',2,1,3),('2042',3,1,13),('2367',2,1,5),('2840',2,95,95),
                ('2606',1,1,1),('2422',1,1,5),('2459',2,11,13),('2431',2,1,1)}
    for item in notes:
        k,n = item['编号'],int(item['历史件'])
        a,b = int(item['历史起行']),int(item['历史止行'])
        expected.remove((k,n,a,b))
        for col in ('历史件SHA256','历史行段SHA256','归一SHA256'):
            check(re.fullmatch('[0-9a-f]{64}',item[col]),k+col)
        section = verify(item['旧页定位'],item['旧页行段SHA256'])
        if n==3:
            check(annex[k][0]['SHA256']==item['历史件SHA256'],k+'原附录')
        if roots:
            check(sha(clean(section))==item['归一SHA256'],k+'旧页附记')
        if args.library:
            file = history(k,n)
            check(sha256(file).hexdigest()==item['历史件SHA256'],k+'历史件')
            note = span(file.decode().splitlines(),a,b)
            check(sha(note)==item['历史行段SHA256'] and sha(norm(note))==item['归一SHA256']
                  and len(''.join(note.split()))==int(item['非空白字符']),k+'附记原字')
    check(not expected,'附记完整')
    if roots:
        check('已获农相授权' in raw['2042','三'] and '删掉了' in raw['2042','六'],'2042作者声明')
        check('等我慢慢憋' in raw['2367','五'],'2367续作答复')
        check('5008643478' in raw['2422','二'] and '104909061105' in raw['2422','二'],'2422原帖指针')
        check(all('高山岭气象中心' in raw['2422',col] for col in '三四五六') and
              all('哈哈哈plpo' in raw['2422',col] for col in '三四'),'前作分列')
        check('墨浅殇浓' in raw['S0757','二'] and '改编' in raw['S0757','二'],'S0757改编说明')
        reply = raw['S0764','二'].splitlines()
        check('翔龙 于' in reply[22] and norm(reply[30])==norm(raw['S0764','三'])+'第一百二十九节红薯','S0764引述出处')
        check(all('翔龙 于' in raw['S0764',col] and '临高启明WIKI' in raw['S0764',col]
                  for col in '四五'),'S0764收录对象')
        oldtext,newtext = norm(raw['S0733','二']),norm(raw['S0733','四'])
        check((len(oldtext),len(newtext))==(2413,2695) and oldtext[-609:]==newtext[-609:] and
              oldtext[:468]==newtext[:468] and oldtext[468]!=newtext[468],'S0733异本')
    print('052核验10份013选本、43处依据、8段附记。'+
          (f'实核{verified}个不同来源行段。' if roots else '已检查公库元数据。')+
          ('另核7份历史稿和附记。' if args.library else ''))

if __name__=='__main__':
    main()
