"""只读核 2904 三本和六件。可附两种独立叹语用例的原文件。"""
import hashlib, subprocess, sys
from pathlib import Path

W = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
TEXT = '09dc781177eff8cf793b0a8ab14aa3f4ea26aee19446b52f5b5fc02a99b7980e'
EXAMPLES = [(164,1,'ade88c1338c50972702ac053a415c57a505bc49f1a6605da1d9a9a5101c9a018'),
            (137,3,'7ec5f96de0e82ab98b0c351a610c0e16eca0b8f1358c89937d68d56e5221cd8f')]
PARTS = [
    ('（一）临高，办公厅', 1, 35, 411, '04697a13d03402890d5b125438ed2457d43e64413baab07db7e5541333e6a940'),
    ('（二）辽东，九连城', 37, 47, 339, 'a114cc514237f2ab6c4d3b8865552a48eb10706247b75b527e00662707caac48'),
    ('（三）盛京，澳洲商馆', 49, 77, 1047, '35991e23fc211adfe945a77e8661d694613adaddb140fa01028d3f6b59bac914'),
    ('（四）浑河岸边', 79, 107, 808, '4117eb9af7930a123d61f6ca53126929db966c574a04597716061098d0d20271'),
    ('（五）盛京，澳洲商馆', 109, 157, 1169, '09c77ac735c7ee29f8cf526e92333c434fb62319e5f66677e581bb5af65a59cc'),
    ('（六）1635年秋', 159, 161, 53, 'd380405671138e674ea3819cd31ba4bf51ee3d9e7fdaa367733cee05ba13a1a9'),
]

def sha(b):
    return hashlib.sha256(b).hexdigest()

def example(line,col,expected):
    assert sha(line.encode())==expected and line[col-1:col+5]=='“你奶奶！”'

def verify(original,north,private,*examples):
    w=subprocess.check_output(['git','-C',original,'show',W+':data/wikitext/关于开展“群星计划”征文活动的提案.txt']).decode().splitlines()
    n=subprocess.check_output(['git','-C',north,'show',N+':content/beichao/709625.md']).decode().splitlines()
    assert 'plhsj' in '\n'.join(w[:26]) and w[25].endswith('= 完结')
    assert n[15].startswith('plhsj 于 ') and n[87].startswith('plhsj 于 ') and '蒙古族' in n[95]
    assert '提案' in n[11] and 'WIKI' in n[53] and '@chizhongyao' in n[59]
    assert n[63].startswith('chizhongyao 于 ') and n[65]=='没问题'
    p=[x.strip('=').strip().replace(chr(39)*3,'') for i,x in enumerate(w,1)
       if x and 87<=i<=284 and not x.startswith('<')]
    body=('\n\n'.join(p)+'\n').encode()
    src, = Path(private).glob('*/*编校/未完或缺文/2904 */02*txt')
    assert len(p)==81 and sha(body)==TEXT and body==src.read_bytes()
    a=body.decode().splitlines()
    assert n[17].replace(r'\*','*')==''.join(a[:91])+'\u3000'+''.join(a[92:])
    assert w[197]==a[88] and a[88][39:49]=='气愤难当：*你奶奶！' and body.count(b'*')==1
    assert [w[i-1].strip('=') for i in [94,128,149,187,226,281]]==[a[i-1] for i in [7,37,49,79,109,159]]
    parts=[]
    for _,s,t,count,expected in PARTS:
        b=('\n'.join(a[s-1:t])+'\n').encode()
        assert sha(b)==expected and len(''.join(b.decode().split()))==count
        parts.append(b)
    assert b'\n'.join(parts)==body
    assert len(examples) in (0,2)
    for path,(ln,col,expected) in zip(examples,EXAMPLES):
        line=Path(path).read_bytes().decode().split('\n')[ln-1].rstrip('\r')
        example(line,col,expected)
    return body,parts

if __name__=='__main__':
    body,parts=verify(*sys.argv[1:])
    print('2904',len(parts),len(''.join(body.decode().split())),sha(body),'词例核对',len(sys.argv)-4)
