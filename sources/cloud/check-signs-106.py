"""只读。依次传 lzjluzijie/lgqm 与 lzjluzijie/beichao 的本地 Git 根目录。"""
import csv,hashlib,re,subprocess,sys
from pathlib import Path
from urllib.parse import quote
from collections import Counter

wg,bc=map(Path,sys.argv[1:])
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
br='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def git(root,*args):
    return subprocess.check_output(['git','-C',str(root),'-c','core.quotePath=false',*args]).decode()
def north(tid):
    return git(bc,'show',br+':content/beichao/'+str(tid)+'.md').splitlines()
def digest(line):return hashlib.sha256(line.encode()).hexdigest()
def wlink(name,i):
    return 'https://github.com/lzjluzijie/lgqm/blob/'+wr+'/data/wikitext/'+quote(name)+'.txt#L'+str(i)
def blink(tid,j):
    return 'https://github.com/lzjluzijie/beichao/blob/'+br+'/content/beichao/'+str(tid)+'.md#L'+str(j)
pages=git(wg,'ls-tree','-r','--name-only',wr,'data/wikitext/').splitlines()
pages=[f for f in pages if f.endswith('.txt')]
assert len(pages)==1237
Q=[]
S=[]
X=[]
works={}
with subprocess.Popen(['git','-C',str(wg),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
    for f in pages:
        p.stdin.write((wr+':'+f+'\n').encode());p.stdin.flush()
        size=int(p.stdout.readline().split()[-1])
        t=p.stdout.read(size).decode('utf-8')
        assert p.stdout.read(1)==b'\n'
        name=Path(f).stem
        if any(a in t for a in ['铁十字旗下','棘背龙大帝','wanf06']):works[name]=t.splitlines()
        if '????' not in t and '级钢铁' not in t and '大反乱' not in t:continue
        for i,s in enumerate(t.splitlines(),1):
            for m in re.finditer(r'(?<![?])[?]{4}(?![?])',s):
                Q.append((name,i,m.start()+1,s))
            if '级钢铁' in s:S.append((name,i))
            if '大反乱' in s:X.append((name,i))
    p.stdin.close()
    assert p.wait()==0
assert len(Q)==6 and sum(s[pos-2:pos+4]=='“????”'for _,_,pos,s in Q)==1
rows=['编号 旧页 行 位 符号 类型 旧页原行SHA256 北朝题号 北朝行 北朝位 北朝原行SHA256 旧页链接 北朝链接'.split()]
def append(k,name,i,pos,symbol,note,s,tid='',j='',q='',t=''):
    rows.append(list(map(str,[k,name,i,pos,symbol,note,digest(s),tid,j,q,digest(t) if t else '',wlink(name,i),blink(tid,j) if tid else ''])))
targets={
    '广州特别市第一实验小学':('2374',670441,1204,8,'U+2022四个'),
    '酱油王鹿鸣元老':('2823',746758,62,4,'U+2022四个'),
    '苏伊士的战马':('2756',741127,152,0,'奥斯曼语姓名四个字母')}
for name,i,pos,s in Q:
    if name=='广西剿匪记':
        assert (i,pos)==(58,94) and s[pos-2:pos+4]=='“????”'
        append('2381',name,i,pos,'????','独占引号内应答，未获同稿异文',s)
        continue
    k,tid,j,off,note=targets[name]
    t=north(tid)[j-1]
    q=pos+off
    glyphs=t[q-1:q+3]
    if tid==741127:assert re.fullmatch('[\u0600-\u06ff]{4}',glyphs)
    else:assert glyphs=='•'*4
    tt=re.sub('[•\u0600-\u06ff]{4}','????',t)
    assert s[pos-9:pos+3+min(6,len(s)-pos-3)]==tt[q-9:q+3+min(6,len(s)-pos-3)]
    append(k,name,i,pos,'????',note,s,tid,j,q,t)
name='广西剿匪记'
for i in (223,827,829,839):
    s=works[name][i-1]
    for m in re.finditer('[*]+',s):append('2381',name,i,m.start()+1,m[0],'师名' if i==827 else '日期',s)
assert len([r for r in rows if r[0]=='2381'])==8
assert set(S)=={('临高启明同人——国立政法大学',149),('哈啤社的征途',158)}
n='哈啤社的征途'
s=works[n][157]
assert s[119:125]=='***级钢铁'
append('2267',n,158,120,'***','材料等级',s)
d={name:re.search('tieba.baidu.com/p/([0-9]+)',' '.join(a[:18]))[1] for name,a in works.items()if '棘背龙大帝'in ' '.join(a[:16])}
assert len(d)==7 and len(set(d.values()))==6 and d['朱胜松元老的征行记']==d['朱胜松元老的征行记（第二季）']=='4903382185'
assert '鸣谢@棘背龙大帝'in works['蟾蜍骑士，向草原进军'][35]
assert sum('wanf06'in ' '.join(a[:16])for a in works.values())==4
name='“帝国词典”里的一些名词'
assert {n for n,i in X}=={name}
a=works[name]
assert '铁十字旗下'in a[1092] and '15315' in a[10] and '真红骑士' in a[9]
for i in (1097,1107,1113,1119,1125):
    s=a[i-1]
    for m in re.finditer('16xx|16XX|X{1,3}',s):
        v=m[0]
        note='年份' if v.startswith('16') else '月日' if v=='X' else '远征军首领' if v=='XXX' else '舰队' if i==1113 else '突袭组织者'
        append('S0877',name,i,m.start()+1,v,note,s)
assert Counter(r[5] for r in rows if r[0]=='S0877')=={'年份':3,'月日':4,'远征军首领':7,'舰队':1,'突袭组织者':1}
a=north(652460)
assert a[1877].startswith('真红骑士 于') and 'thread-15315-' in a[1887] and a[1893].startswith('xuelindiao 于') and '记下了'in a[1901]
assert '铁十字旗下'in works['女武师的最后下落'][6] and '钢铁苍穹下'in works['女武师的最后下落'][15]
pattern='^(铁十字旗下|钢铁苍穹下) 于 '
files=git(bc,'grep','-lE',pattern,br,'--','content/beichao/*.md').splitlines()
posts=Counter()
hits=[]
for f in files:
    n=int(Path(f).stem)
    a=north(n)
    for i,s in enumerate(a,1):
        m=re.match(pattern,s)
        if not m:continue
        posts[m[1]]+=1
        for j in range(i,len(a)):
            z=a[j]
            if z=='---------':break
            if not z.startswith('>') and re.search('大反乱|登陆场大屠杀|帝国词典|百刃城|反叛|新加坡|博铺港',z):hits.append((n,j+1))
assert len(files)==196 and posts=={'铁十字旗下':550}
assert hits==[(5123,1022),(524238,56)]
file=Path(__file__).with_name('signs-106.csv')
assert list(csv.reader(file.open(encoding='utf-8-sig')))==rows
print('旧页',len(pages),'四问号',len(Q),'北朝同署或另署主题',len(files),'同署发文',sum(posts.values()),'近题位置',hits,'总行数',len(rows)-1)
