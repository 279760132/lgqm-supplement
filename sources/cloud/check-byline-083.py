"""参数为原书库、北朝库、北朝镜像的本地目录。按指定提交只读核验。"""
import csv, hashlib, io, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote
from functools import lru_cache
revs=['a4f7b3385a6ddd115abd1633f8e205a67c60076f','d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','d739be8b7104ac65f39880cc9f0e01a2737dcb7a']
def check(ok,label):
    if not ok:raise ValueError(label)
@lru_cache(None)
def raw(idx,key):
    path=['data/wikitext/','content/beichao/','content/9025/'][idx]+str(key)+('.txt' if idx==0 else '.md')
    base='https://github.com/lzjluzijie/'+['lgqm','beichao','lgqm-sjk'][idx]+'/blob/'+revs[idx]+'/'+quote(path)
    data=subprocess.check_output(['git','-C',sys.argv[idx+1],'show',revs[idx]+':'+path])
    return ['']+data.decode().splitlines(),base
def norm(s):return ''.join(c for c in s if c.isalnum()).casefold()
f=io.StringIO(newline='')
out=csv.writer(f,lineterminator='\n')
out.writerow('编号 作品 署名 原帖 来源性质 旧页行或北朝行 行段SHA256 固定来源 镜像 证据边界'.split())
titles={'2369':('广州大捷','3827572463'),'2525':('某元老的日记，欢乐向','4787947201'),'S0844':('东林党（同人）','3831879838')}
def add(k,n,i,j,label,note,mirror=0):
    title,post=titles[k]
    data,link=raw(int(bool(n)),n or title)
    text='\n'.join(data[i:j+1])+'\n'
    secondary=''
    if n:
        m,other=raw(2,n)
        check(norm(text)==norm(m[mirror]),label)
        secondary=other+f'#L{mirror}'
    else:
        check('三俗皇帝'in data[10] and post in data[11],title)
        check('同人作品版权声明' in data[1] and not re.search('转载|转帖|转贴|再发布|授权|同意转|自由使用|注明出处|禁转|开放许可',text),title)
    if label in ('简表','详表','推荐目录'):check(post in text,k)
    if label=='详表':check('三俗皇帝' in text,k)
    out.writerow([k,title,'三俗皇帝','https://tieba.baidu.com/p/'+post,label,f'{i}–{j}' if i!=j else i,hashlib.sha256(text.encode()).hexdigest(),link+f'#L{i}'+(f'-L{j}'if j!=i else ''),secondary,note])
add('2369',0,1,65,'旧页全档','贴吧题名带同人括注。仅见版权模板，未见整篇再发布许可')
add('2369',613300,792,792,'简表','第390项，原帖号与旧页相符',792)
add('2369',613300,1790,1790,'详表','六必治列主题作者与原帖号，非作者的许可答复',1788)
add('2369',652460,1602,1602,'辑录','第498项。举城投髡是题材描述，未据此另立异名选本',1386)
add('S0844',613300,316,316,'简表','第152项，题名指向独立帖号，未核正文及完结',316)
add('S0844',613300,1774,1774,'详表','同署另帖，题名与S0759的作者账号有别。行中数字不能当作章节数',1772)
add('2525',0,1,258,'旧页全档','原题另带同人前缀与句号，未见适用于2369的许可')
add('2525',759581,204,204,'推荐目录','xuelindiao引用原帖地址，非同署授权',194)
dest=Path(__file__).with_name('author-sansu-083.csv')
check(dest.read_bytes()==f.getvalue().encode('utf-8-sig'),'证据表')
print('三题8处证据通过')
