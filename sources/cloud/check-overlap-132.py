"""可选复核首篇的归一连续15字。请在指定历史版本的只读副本运行。"""
from pathlib import Path
import sys,unicodedata,subprocess,re
from collections import Counter

if not __debug__:
    raise SystemExit('请打开断言')

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())

def chunks(s):
    x=norm(s)
    return (x[i:i+15]for i in range(len(x)-14))

def screen(original,private):
    src=(private/'cloud/110/S0378/分章/001.txt').read_text()
    revised=src.replace('口是心扉','口是心非').replace('不理解不了','理解不了')
    keys=set(chunks(src))|set(chunks(revised))
    assert subprocess.check_output(['git','-C',original,'rev-parse','HEAD']).decode().strip()=='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
    candidates=[
      ('历史总集',925,(private/'library').glob('*总集/历史底稿/*/*.txt')),
      ('原书库',3532,(original/'content').glob('*/*.md')),
      ('云端正文',1426,(p for p in (private/'cloud').glob('*/*/02*.txt')if p.parents[1].name<='130'))]
    for group,count,paths in candidates:
        n=skip=0
        hits=Counter()
        for path in paths:
            n+=1
            try:
                s=path.read_text(encoding='utf-8-sig')
            except UnicodeError:
                skip+=1
                continue
            if any(x in keys for x in chunks(s)):
                hits[path.parent.name]+=1
        print(group,n,'编码跳过',skip,'命中',sum(hits.values()))
        assert n==count and not skip
        assert hits==({'S0378':2}if group=='云端正文'else {})
if __name__=='__main__':
    screen(*map(Path,sys.argv[1:]))
