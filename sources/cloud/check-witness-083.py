"""校核固定旧页、北朝存档及同源镜像。只读，不写出小说。"""
import csv, hashlib, io, json, re, subprocess, sys, zipfile
from pathlib import Path
from urllib.parse import quote
from functools import lru_cache

w='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
n='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
m='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def need(cond,msg):
    if not cond:raise ValueError(msg)
def obj(sha,filename):
    return subprocess.check_output(['git','-C',sys.argv[{w:1,n:2,m:3}[sha]],'show',sha+':'+filename]).decode()
def ids(seq,sha,folder):
    data=subprocess.check_output(['git','-C',sys.argv[seq],'ls-tree','-r','--name-only',sha,'--',folder]).decode()
    return {int(x) for x in re.findall(r'/(\d+)\.md$',data,re.M)}
allids=ids(2,n,'content/beichao')
need(len(allids)==5399 and allids==ids(3,m,'content/9025') and 41876 not in allids,'41876 对照范围')
if len(sys.argv)>4:
    # 可传原始备份压缩包或已解压的 thread.jsonl，不读取用户表。
    f=Path(sys.argv[4])
    h=hashlib.sha256()
    full=set()
    with (zipfile.ZipFile(f).open('thread.jsonl') if f.suffix.lower()=='.zip' else f.open('rb')) as stream:
        for s in stream:
            h.update(s)
            if s.strip():full.add(int(json.loads(s)['tid']))
    need(h.hexdigest()=='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a','原备份版本')
    need(len(full)==5413 and allids<full and 41876 not in full,'原备份编号')
    print('原备份5413帖号复验通过')
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def norm(s):return ''.join(x for x in s if x.isalnum()).casefold()
@lru_cache(None)
def get(sh,title):
    repo,pre={'w':('lgqm','data/wikitext/'),'n':('beichao','content/beichao/'),'m':('lgqm-sjk','content/9025/')}[sh]
    rev={'w':w,'n':n,'m':m}[sh]
    loc=pre+str(title)+('.txt' if sh=='w' else '.md')
    return ['']+obj(rev,loc).splitlines(),'https://github.com/lzjluzijie/'+repo+'/blob/'+rev+'/'+quote(loc)
buf=io.StringIO(newline='')
out=csv.writer(buf,lineterminator='\n')
out.writerow('编号 凭据 署名或说明 首行 末行 行段SHA256 判断 固定来源 同源镜像'.split())
def put(id,title,by,a,b,note,mr=None):
    s,link=get('w' if mr is None else 'n',title)
    seg='\n'.join(s[a:b+1])+'\n'
    alt=''
    if mr:
        u,l=get('m',title)
        i,j=mr
        need(norm(seg)==norm(''.join(u[i:j+1])),str(title))
        alt=l+f'#L{i}-L{j}'
    out.writerow([id,title,by,a,b,sha(seg),note,link+f'#L{a}-L{b}',alt])
a='李思雅的结局'
b='广州大捷'
c='澳宋笑话数则'
p=get('w',a)[0]
q=get('w',b)[0]
need(p[83]==p[117] and '现在补完了' in p[8] and '中间缺' in p[87] and '平述' in p[91] and p[91][0]=='9' and p[93].endswith(')'),'作者说明')
need(q[41][20]=='(' and q[41].count(')')==0 and '全省集体投髡' in q[47],'旁注与结尾')
for i,j,r in [
    (7,8,'原题含补完字样，留41876原帖指针，不能自证缺段已补'),
    (19,26,'旧页记2012年6月3日，状态仍标未完结'),
    (36,36,'卷首自述与作中既有剧情或有出入'),
    (39,83,'第一章草稿，阅舰后告别，原83与117同句'),
    (85,87,'作者明示误发草稿，中段有缺，未说明缺失行数'),
    (89,93,'改以平述从头讲，91首位数字与93末孤立右括号保留'),
    (95,117,'家系、图纸、离航与返航后离去，重述同一条故事线，不能缀补中段')]:
    put('2507',a,'knifers',i,j,r)
put('2507',652460,'xuelindiao',670,670,'2016辑录第54项核署名与题目',(454,454))
put('2507',639476,'xuelindiao',104,104,'将本作和白衣飘飘、海岸血案分别列举。去欧洲为评论者概述，不据此补字',(96,96))
put('2507',548315,'knifers',108,116,'同署讨论正篇人物安排，非本篇续写',(98,106))
put('2507',555776,'knifers',476,478,'同署讨论起点合约，非本篇再发布许可',(452,454))
for i,j,r in [(10,11,'原帖题名与贴吧3827572463'),(19,26,'2015年6月14日，旧页标未完结'),
              (35,39,'辽饷、免税及假警，官员出逃与各地报失'),
              (41,41,'解释各县为何报失，第21字开括号未闭，保留整段'),
              (43,45,'税监揭破假警，两路奏报冲突，皇帝拟查'),
              (47,47,'官员获讯后攻城，杀税监投髡，回应旧24关键词，无续篇指示')]:
    put('2369',b,'三俗皇帝',i,j,r)
put('2369',613300,'六必治',792,792,'贴吧汇集目录第390项，与旧11同帖',(792,792))
put('2369',613300,'六必治',1790,1790,'同帖详表明写主题作者，行内数字不能当成章数',(1788,1788))
put('2369',652460,'xuelindiao',1602,1602,'2016辑录第498项，举城投髡、0.6千字均与旧档相称，不能据目录判作者完结',(1386,1386))
put('2369',670755,'xuelindiao',198,198,'以明方地方内部反应单列本篇，仅作题材旁证',(172,172))
put('2369','某元老的日记，欢乐向','三俗皇帝',10,11,'同署另发4787947201，不同题，不移用发表范围')
for name,i,j,r in [('雪甲午耻',10,11,'页首只列贴吧账号及5583586506'),('wergonull',122,124,'第七则分署，无个人许可文字'),('雪甲午耻',131,133,'第八则分署'),('狂热祭司',155,193,'第十至十三则分别署于157、171、182、193'),('雪甲午耻',220,222,'第十五则分署'),('Bart尚2',229,232,'第十六则分署，不据近似笔名推定同一权利人')]:
    put('S0796',c,name,i,j,r)
put('S0796','九山王计划','狂热祭司',10,11,'旧页另题同署3552847050，未证本选本转载')
put('S0796','临高广播影视集团','Bart尚2',10,11,'旧页另题同署5676153929，未证本选本转载')
for l,r,start,end,tag in [(p,39,39,83,'0be585caffb3c089e4e9dae0377d9cf0cb675b29d8e8ce68b104368ca7260c78'),(p,89,89,117,'9bc4a50b9d30e2c4c6e5c30da62e6f511e70e396d44492a8d4601167275fe70c'),(q,None,35,47,'2bd4f261faa7310de7afc19a0505388d06d5f00f94302dfcca4b2b4c86fe4840')]:
    data='\n'.join(l[i].strip('=') if i==r else l[i] for i in range(start,end+1))+'\n'
    need(sha(data)==tag,'续校件指纹')
dest=Path(__file__).with_name('witness-083.csv')
need(dest.read_bytes()==buf.getvalue().encode('utf-8-sig'),'行段表')
print('41876题号缺口、三件旧存指纹及30处行段核对通过')
