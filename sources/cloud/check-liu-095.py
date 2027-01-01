"""只读校验 2205。verify 返回正文、各件及三组附注，均为 UTF-8 字节，行末一个 LF。"""
from pathlib import Path
import hashlib, re, subprocess, sys

W = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
C = 'd0792c9149e555cbb346868e5d5db5d8b63b2bad'
RAW = 'a202a3c0d7203405df5ac271c2e7c767aaf7ffda341327d04036b15a35d71eca'
TEXT = '941810fcb3fee3a6e114bc732d0c72e473472811a5d79a6642abf5cffa742aff'
PARTS = [('调动消息与归航',1,101),('接船与晚宴',103,353),('夜谈与改稿',355,479),
         ('早餐与芳草地',481,649),('百仞城',651,799),('飞云号与联席会议',801,845),
         ('临高角与船模',847,919),('张允幂的选择',921,1043)]
NOTES = [('游戏注',171,177),('宅党讨论',223,229),('人物心理素描',527,545)]
# 坐标采用旧校读稿，一基。插入点为新字所占位置。
EDITS = [(109,61,'','”'),(179,505,')','）'),(445,126,'‘','’'),(583,196,'“','‘'),
         (583,199,'”','’'),(693,40,'“','‘'),(693,43,'”','’'),(713,129,'“','”')]

def show(repo, rev, name):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+name]).decode().splitlines()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def size(b):
    return len(''.join(b.decode().split()))

def encode(lines):
    return ('\n\n'.join(lines)+'\n').encode()

def verify(original,north,private):
    wiki=show(original,W,'data/wikitext/刘主任升官记.txt')
    n=show(north,N,'content/beichao/588895.md')
    ref=show(original,C,'content/0006/0448.md')
    assert wiki[7]=='琼府县办刘主任' and wiki[18]=='完结，已转正。'
    assert '分管某事的副职' in show(original,C,'content/0006/0436.md')[33]
    src, = Path(private).glob('*/*复核/续核/校读稿/2205 */04*txt')
    raw=src.read_bytes()
    assert sha(raw)==RAW
    a=raw.decode().splitlines()
    base=[s for i,s in enumerate(wiki,1) if 47<=i<=1095 and s and not s.startswith('<') and not 881<=i<=885]
    assert base[0]=='===正式内容===' and base[2].count('副XX')==1
    base[0]=base[0].strip('=')
    base[2]=base[2].replace('副XX','副职')
    assert len(a)==1043 and len(base)==522 and a=='\n\n'.join(base).splitlines()
    for i,j in [(109,830),(179,1122),(445,2286),(583,2686),(693,3262),(713,3394),
                (929,6970),(931,6974),(933,6978),(1043,7218)]:
        assert a[i-1]==n[j-1].replace(r'\*','*')
    for i,j in [(173,988),(175,992),(223,1422),(225,1426),(227,1430),(229,1434),
                (527,2496),(529,2500),(531,2504),(533,2508),(535,2544),(537,2548),(539,2552),(543,2560)]:
        assert a[i-1]==n[j-1],(i,j)
    assert all(n[i-1].startswith('琼府县办刘主任 于 ') for i in (1414,2488,2532))
    assert a[928]==ref[17] and a[930][32:37]=='我***就' and raw.count(b'*')==3
    assert '谁让你一会不高兴' in ref[19]
    assert a[930].replace('***','')==ref[19].replace('一会','',1)
    assert a[108][57:62]=='“班子——'
    for i,j,before,after in EDITS:
        line=a[i-1]
        assert line[j-1:j-1+len(before)]==before
        a[i-1]=line[:j-1]+after+line[j-1+len(before):]
    excluded={i for _,s,t in NOTES for i in range(s,t+1)}
    parts=[encode([a[i-1] for i in range(s,t+1,2) if i not in excluded]) for _,s,t in PARTS]
    notes=[encode(a[s-1:t:2]) for _,s,t in NOTES]
    body=b'\n'.join(parts)
    assert body==encode([s for i,s in enumerate(a,1) if s and i not in excluded])
    assert sum(size(b) for b in [body]+notes)==size(raw)+1
    assert len([s for s in body.decode().splitlines() if s])==504
    assert not re.search(r'[歌曲唱谣哼吟]|音乐', '\n'.join(s for i,s in enumerate(a,1) if i not in [279,453]))
    for b in parts+notes:
        stack=[]
        for ch in b.decode():
            if ch in '“‘':
                assert not stack or stack[-1]!=ch
                stack.append(ch)
            if ch in '”’':
                assert stack.pop()==dict(zip('”’','“‘'))[ch]
        assert not stack
    assert sha(body)==TEXT
    return body,parts,notes

if __name__=='__main__':
    body,parts,notes=verify(*sys.argv[1:])
    print('2205',size(body),sha(body))
    for (name,s,t),b in zip(PARTS+NOTES,parts+notes):
        print(name,s,t,size(b),sha(b))
