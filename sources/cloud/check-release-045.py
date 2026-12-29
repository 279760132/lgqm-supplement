"""核验旧附编与转公记录。默认只读公开表，另可提供 --sources LGQM BEICHAO、--old 旧附编目录、--archive 各批存稿根目录。"""
import argparse
import csv
from functools import lru_cache
import hashlib
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import unquote

root = Path(__file__).resolve().parent
refs = {'lgqm': 'a4f7b3385a6ddd115abd1633f8e205a67c60076f',
        'beichao': 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'}
old_ids = {'F06','F13','F17','F18','F25'}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def rows(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def norm(s):
    return ''.join(x for x in unicodedata.normalize('NFKC',s).casefold() if x.isalnum())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources',nargs=2,type=Path,metavar=('LGQM','BEICHAO'))
    p.add_argument('--old',type=Path)
    p.add_argument('--archive',type=Path)
    args=p.parse_args()
    repos=dict(zip(refs,args.sources or ()))
    prior=rows('release-033.csv')
    for b in range(34,45):
        extra=rows(f'release-additions-{b:03}.csv')
        prior.extend(extra)
    base={r['编号']:r['选本SHA256'] for r in prior}
    # 固定第044批末的目录，避免后续分件变化、版本更新和改列资料影响复验。
    batch={r['编号']:r['核稿批次'] for r in prior}
    ready={r['编号']:r for r in rows('project-013.csv')
           if r['核查'] in ('首轮复核','新增通过')}
    for b in range(14,45):
        tag=f'{b:03}'
        for row in rows(f'review-{tag}.csv'):
            k=row['编号']
            if row['分类']=='A':
                ready[k]=row
                batch[k]=tag
            else:
                ready.pop(k,None)
    need(ready.keys()==base.keys(),'批前核准编号')
    need(len(prior)==len(base)==649 and not old_ids.intersection(base),'批前基线')
    need(all(k in ready and ready[k]['存本SHA256']==v for k,v in base.items()),'批前指纹')
    need({r['编号'] for r in prior if r['公开范围']=='正文及分章'}=={'2390'},'公开范围')
    data=rows('release-045.csv')
    need(len(data)==14 and {r['编号'] for r in data}==old_ids|{r['编号'] for r in extra},'045逐号凭据')

    @lru_cache(None)
    def snapshot(repo,path):
        raw=subprocess.check_output(['git','-C',repos[repo],'show',refs[repo]+':'+path])
        return raw.decode().splitlines()

    n=0
    historical={}
    for r in data:
        k=r['编号']
        if k in base:
            need(r['原件SHA256']==base[k] and r['作品']==ready[k]['作品'], k)
        else:
            need(re.fullmatch('[0-9a-f]{64}',r['原件SHA256']),k)
        for label in '一二三':
            url=r['证据'+label]
            h=r['行段'+label+'SHA256']
            if not url:
                need(not h and label!='一', k)
                continue
            m=re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([a-f0-9]{40})/(.+)#L(\d+)-L(\d+)',url)
            need(m and refs[m[1]]==m[2] and re.fullmatch('[0-9a-f]{64}',h),k)
            a,b=int(m[4]),int(m[5])
            need(0<a<=b,k)
            if repos:
                t=snapshot(m[1],unquote(m[3]))
                need(b<=len(t) and sha(('\n'.join(t[a-1:b])+'\n').encode())==h,k)
                if label=='一' and k in old_ids:
                    historical[k]=t
            n+=1
        if k not in old_ids:
            continue
        locs=list(map(int,r['旧页逐段行号'].split()))
        need(len(locs)==int(r['对照段数']) and locs==sorted(set(locs)),k)
        if repos:
            body=''.join(norm(historical[k][i-1]) for i in locs)
            need(len(body)==int(r['对照归一字数']) and sha(body.encode())==r['对照归一SHA256'],k)
            if k=='F17':
                other=''.join(norm(historical[k][i-1]) for i in [399,401,403,404,406,408])
                need(other==body,k)
            if k=='F13':
                b=snapshot('beichao','content/beichao/537331.md')
                need(norm(''.join(b[13:38]))==body,k)
        if args.old:
            f,=args.old.glob(k+' *.txt')
            raw=f.read_bytes()
            need(sha(raw)==r['原件SHA256'],k)
            lines=raw.decode().splitlines()
            if k=='F06':
                lines=lines[:25]
            seq=[norm(x) for x in lines if norm(x)]
            need(len(seq)==len(locs) and sha(''.join(seq).encode())==r['对照归一SHA256'],k)
            if repos:
                need(all(x==norm(historical[k][j-1]) for x,j in zip(seq,locs)),k)
    print('批前649项与14项出处核对，证据定位',n,'回验快照',bool(repos),'回验旧附编',bool(args.old))

    if args.archive:
        need(args.old,'比对存稿时需同时提供 --old')
        words=set()
        for k in old_ids:
            p,=args.old.glob(k+' *.txt')
            z=norm(p.read_text(encoding='utf-8-sig'))
            words.update(z[i:i+15] for i in range(len(z)-14))
        def compare(raw,k):
            z=norm(raw.decode('utf-8-sig'))
            need(not any(z[i:i+15] in words for i in range(len(z)-14)),k+' 有待核同文')
        annexes={}
        count=0
        for k,h in base.items():
            tag=batch[k]
            d=(args.archive/tag/'开工' if tag=='013' else args.archive/tag)/k
            raw=(d/('整理正文.txt' if tag=='013' else '02 整理正文.txt')).read_bytes()
            need(sha(raw)==h, k)
            compare(raw,k)
            if tag not in annexes:
                annexes[tag]=rows('ready-annex-013.csv' if tag=='013' else f'annex-{tag}.csv')
            extras=sorted((d/'附录').glob('*.txt'))
            expected=[x for x in annexes[tag] if x['编号']==k]
            need(len(extras)==len(expected),k)
            for f,v in zip(extras,expected):
                raw=f.read_bytes()
                need(sha(raw)==v['SHA256'],k)
                compare(raw,k)
                count+=1
        need(count==725,'附录总数')
        print('旧附编五件与批前649个选本、725件附录未发现连续15归一字相同')


if __name__=='__main__':
    main()
