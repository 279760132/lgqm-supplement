"""只读复核原书库、北朝备份库、私存库和补遗库。行号和字位均从1起算。"""
import csv, hashlib, subprocess, sys
from pathlib import Path

W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
# 官坛辑号、件序、原件行、发文号
FORUM = {'S0049': (5, 17, 37, 532646593), 'S0585': (5, 7, 55, 532271915), 'S0601': (3, 7, 9, 532217007), 'S0416': (11, 4, 7, 532449507)}
NORTH = {('2599', 311): (762399, 2150), ('2599', 445): (762399, 2592), ('2665', 637): (784516, 370), ('2460-25', 265): (671638, 1962)}
# 编号、版次、旧页名、（稿行、试校略去的起位、重字、来源行）、原指纹、试校指纹
CASES = [
    ('S0049', '013', '', [(1267, 12, '烛光', 37)], '299d6947da27f6c2fdbf7f8f24c33c50ee63ac5f0115674b101fc2f3b4e89209', 'd4b3ecdd639e004777116a37c60c417b83ebbd5da73b8df9b79566b77f6b9272'),
    ('2795', '086', '诸神之战——八大锤会战盛京城 贼酋洪太束手就擒', [(85, 116, '李闯', 135), (89, 111, '的', 139)], 'e5efe58250902addccdce047a910bafe199a0a2397efc415b8257315fb4f9dc3', 'd657302e3aee918ea519dd97bf168ea576f84e1ccb9cdc33a5fc0df13244a095'),
    ('2599', '011', '灭绝濒危动物的引进和保护同人', [(311, 462, '广大', 325), (445, 14, '的', 459)], 'bbb792073cb1891994137dc621ffa5385f31394eea8a3200553aaab198c7a59e', '15c0304117287aa8e58417975ff3a5950c187b228ba489630a4ca31a8dd7abb6'),
    ('2665', '', '石城银矿', [(637, 11, '的', 793)], '053ffbdb17715f445e6528b99acd207a3c18ecf6b2fba9754f8e10019c0616de', 'bbabb36389a16faae20a5fdae9bacbeeac68d1515207d215fd22903bea3c2b7b'),
    ('S0585', '012', '', [(143, 254, '的', 55)], '80621c14ade0fd3ad6ba8150be6281f21e8e6b391f1ecf84c64e23c094a70fe0', 'e62bffe201f31f83719bec7b6b09a8fda1bb354ad800b77b201a42de7bfd90a9'),
    ('S0601', '055', '', [(365, 207, '进行', 9)], 'e8bee2ad8f5ec61acaff64d079dca786ddcaa0403e51897593e9ac36bf27717c', '6f7d6930109f4349baae9b46f88e947b0b150325b6a1e9dcfdc59d7755ca6f92'),
    ('2178', '003', '元老院的黑历史', [(23, 40, '的', 89), (305, 25, '宴会', 726)], 'aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b', '30940ecc3287f3149fbb89a72bb8af64d83b1baf94c66c9eb8387bfa91292a92'),
    ('S0416', '079', '', [(25, 123, '的', 7)], '304113fa0c5da9cc07cd2e69190e3c7def060e9008135435fe191d3ceb043bb7', 'b682f8c3c075f31299de7b73d3c55c095ed52a12ead5eca9f20c1aec04f034d5'),
    ('2632', '', '病患的长龙——十三州县的医疗', [(27, 737, '的', 57)], '053ab2ca92ff344592d2dc323341895b4a30dac6c247ba9673376ee51e422469', 'd06c46ca1d54391b5062fb38190f221b4f38637d343ba135d0da726a1037ee3d'),
    ('2324', '088', '安汶笔记', [(15, 90, '浮雕', 69)], '5b1dafac5405b82270225c23282d408fe8f9a00ded9bd94b776bb4bb591bac1f', '6092109bae34a067c18a8ae454a68d8164560194a5263c554a62836188cf1363'),
    ('2218', '027', '刺马案', [(65, 46, '要去', 121)], 'afd805525d0a49b37bad961635ebdd0a60be4dc764a7b5daed0ff009110f0237', 'd3de406af299b6e2159d4d8bc6d09f91534bc844cbd1a6e4a11ad51648e6fea6'),
    ('2575', '029', '澳宋外传——顺天人在广州', [(489, 34, '的', 614), (1059, 39, '的', 1334)], 'd891d76f61fc538e7fccd467d3a2adbbf60b87937ae67061f4e7d1e8147a93ca', 'b1b00201f85e20b0bfcec513551a0fbae5107f8a42a6c862e8c229dfcb5131e2'),
    ('2804', '088', '赵贵的新生活二', [(177, 108, '的', 48)], 'a060008e666ea55f441bd476c377517a8ff8730fe1d318255726a9396faeff32', '1b29a7a851e06bf7d6d39cababe75642585d59e2f40a67df807917dd51016caa'),
    ('2460-25', '080', '新任的文宣相秦元老', [(265, 9, '说道', 1765)], '3bfe4e0853e8dee965046cd84d9ca16aa35c41804d5fefffd08ba7acd426d960', '906e307f671e1f430cb7265a88779d5ec73f9eb5b1979a03277f84a517884367'),
    ('2916', '072', '关于田独开发及奴隶贸易的又一重量级著作《血与骨》的摘录', [(1, 101, '不能', 39)], '9bccffe477463b747378b689923a4568bd49df62edf42806cb103c230ab0dd2f', 'ceec93631695ca32022764ddcf670315677dd6daa574ceb516e3e50b379c5a7e'),
]

def digest(b):
    return hashlib.sha256(b).hexdigest()

def one(pri,pattern):
    f,=pri.glob(pattern)
    return f

def git_lines(repo,rev,name):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+name]).decode().splitlines()

def verify(original,north,private,public):
    pri,pub=Path(private),Path(public)
    total=0
    for k,batch,title,points,oldsha,newsha in CASES:
        p=one(pri,f'*/{batch}/{k}/02*txt' if batch else f'*/*续校/*/{k} */02*txt')
        raw=p.read_bytes()
        assert digest(raw)==oldsha,k
        a=raw.decode().splitlines()
        if k in FORUM:
            coll,num,partline,pid=FORUM[k]
            with (pub/'sources'/f'collection-{coll}-parts.csv').open(encoding='utf-8-sig',newline='') as f:
                r,=[r for r in csv.DictReader(f) if r['编号']==k and r['分区']=='正文' and int(r['顺序'])==num]
            f=one(pri,f'*/*官坛*/分书/{k} */分件/{num:03d} *txt')
            assert str(pid) in r['阅读地址'] and digest(f.read_bytes())==r['分件 SHA-256']
            assert points[0][-1]==partline
            src=f.read_text().splitlines()
        else:
            src=git_lines(original,W,f'data/wikitext/{title}.txt')
        for line,pos,word,witness in points:
            s=a[line-1]
            assert s==src[witness-1],(k,line)
            at=pos-1
            m=len(word)
            assert s[at:at+m]==word
            if k=='2916':
                assert s[at:at+6]=='不能这并不能'
            else:
                assert s[at-m:at]==word
            if (k,line) in NORTH:
                tid,ref=NORTH[k,line]
                t=git_lines(north,N,f'content/beichao/{tid}.md')[ref-1]
                assert s[max(0,at-m-7):at+m+7] in t
            a[line-1]=s[:at]+s[at+m:]
            total+=1
        fixed=hashlib.sha256()
        for part in a:
            fixed.update((part+'\n').encode())
        assert fixed.hexdigest()==newsha,k
        print(k,len(points),newsha)
    assert len(CASES)==15 and total==19
    print(len(CASES),'部',total,'处，北朝另核',len(NORTH),'处')

if __name__=='__main__':
    verify(*sys.argv[1:])
