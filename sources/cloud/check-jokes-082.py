"""只读复验 S0796。参数依次为原书库、补遗库、可选的存档库根目录。"""
import csv, hashlib, io, re, subprocess, sys, unicodedata
from pathlib import Path
from urllib.parse import quote

ref='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def check(condition, label):
    if not condition:
        raise ValueError(label)

def sha(s):
    return hashlib.sha256(s.encode() if isinstance(s,str) else s).hexdigest()

def norm(s):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC',s).casefold())

def longest(s, others):
    n=0
    for other in others:
        for j in range(len(s)-n):
            while j+n < len(s) and s[j:j+n+1] in other:
                n+=1
    return n

def wiki(title, fingerprint):
    rel='data/wikitext/'+title+'.txt'
    b=subprocess.check_output(['git','-C',sys.argv[1],'show',ref+':'+rel])
    check(sha(b)==fingerprint,title)
    return ['']+b.decode().splitlines(), 'https://github.com/lzjluzijie/lgqm/blob/'+ref+'/'+quote(rel)

def sheet(stem, code='S0796'):
    with (Path(sys.argv[2])/'sources/cloud'/(stem+'.csv')).open(encoding='utf-8-sig') as f:
        return [r for r in csv.DictReader(f) if r['编号']==code]

w,base=wiki('澳宋笑话数则','b5d5e440be4c09dde06390221dc36ed06b93048a9d11634531134809b0e9588b')
check('未完结' in w[26] and '5583586506' in w[11] and '雪甲午耻' in w[10],'系列题注')
titles=[i for i,x in enumerate(w) if x.startswith('==')]
chapters=sheet('chapters-034')
names=sheet('byline-034')
locations=sheet('locations-034')
anns=sheet('annex-034')
check(len(titles)==len(chapters)==len(names)==16 and len(anns)==2 and len(locations)==64,'034件数')
notes=[
    ('丝雅增述另一件旧事，首题反转已成。两条旁评另列','亲密情节。44、53另署附评不并读'),
    ('明朗借兵壮胆，慕敏到场后临时改口','64过未疑过来，保留底字'),
    ('萧主任接到妻子电话，语气与此前相反',''),
    ('竹简批注被误听为迁都，建城结果落定','90太众疑太重，96重句号，均照录'),
    ('符不二应答记者，用传单来历解释意外奖金','与S0783分件21的白纸传单情节有别'),
    ('陆军士兵以同类绰号回敬海军士兵',''),
    ('薛子良醒后发现受压原因，梦境结束','与第八则同人物异事，署名不同'),
    ('薛子良饮酒后被赶到阳台，兑现警告','139无终止标点，句意已足'),
    ('赵引弓白话赏景与复社士子用典形成反差','148为王勃《滕王阁序》名句，保留在对白中'),
    ('得知调查带队者的身份后由镇定转为催逃',''),
    ('以察觉不到自身问题解释为何不求医','与S0783分件19、25听见和看见不一致的就医情节有别'),
    ('第三项答话揭明认错人及答者身份','S0808分件32同梗异署异文，见说明'),
    ('第三组问答更换答案，完成讽刺',''),
    ('慕敏告知两人均未选中李子玉，择偶困局逆转',''),
    ('张柏林受驳后坚持自我评价，反差即收束','单段反讽，无下一段接续提示'),
    ('元老反问回应按季分工的提议，问句完整结束','238夏冬语义有疑，无异本支持改字，按原句保留'),
]
mx=[3,4,3,3,4,3,3,4,3,3,4,4,4,4,4,5]
buf=io.StringIO(newline='')
out=csv.writer(buf,lineterminator='\n')
out.writerow('编号 顺序 分题 分署 署名行 题行 正文行 末行 非空白字符 分件SHA256 末行SHA256 分件对照最长同文 编辑收束判断 保留事项 旧页'.split())
body=''
lookup=[]
normal=[]
anntexts=[]
for i,t in enumerate(titles,1):
    c,n=chapters[i-1],names[i-1]
    title=w[t].strip('=')
    end=titles[i] if i<16 else 245
    lines=[r for r in range(t+1,end) if w[r].strip() and not w[r].strip().startswith(('<',"'''")) and r not in [46,55]]
    sig=int(n['署名行'])
    small=[r for r in range(t+1,end) if '<small>' in w[r]]
    check(small==([] if sig==10 else [sig]) and (n['分署']=='未单列，页首署雪甲午耻' if sig==10 else n['分署'] in w[sig]), '分署'+title)
    check(str(i)==c['顺序']==n['顺序'] and str(t)==n['题行'] and title==c['分件名']==n['分题'],'题序'+title)
    start=len(body.splitlines())+1
    vals=[title]+[w[r] for r in lines]
    lookup.extend((str(start+2*k),str(r),sha(v)) for k,(r,v) in enumerate(zip([t]+lines,vals)))
    part='\n\n'.join(vals)+('\n' if i==16 else '\n\n')
    body+=part
    normal.append(norm(''.join(vals[1:])))
    check(c['起行']==str(start) and c['止行']==str(len(body.splitlines())) and sha(part)==c['SHA256']==n['章节SHA256'] and c['非空白字符']==str(len(''.join(part.split()))),'分章'+title)
    out.writerow(['S0796',i,title,n['分署'],sig,t,'、'.join(map(str,lines)),lines[-1],c['非空白字符'],sha(part),sha(w[lines[-1]]),mx[i-1],*notes[i-1],base+f'#L{t}-L{lines[-1]}'])
check(lookup==[(r['选本行'],r['旧页行'],r['行文SHA256']) for r in locations],'选行')
check(sha(body)=='f05698b43a18b1d17c80fddbaf7aa47316543c5c16a7a5ca7ce1e2a7f082fae5','全选本')
for a,(by,end) in zip(anns,[(44,46),(53,55)]):
    anntexts.append(w[end]+'\n')
    check(a['分件名'].split()[-1] in w[by] and a['SHA256']==sha(anntexts[-1]),'首则附评')
v,_=wiki('《临高启明》原创笑话','8efb8d109dfb5abfcdeebfa8e1279f771a60cd03979ee428eab47b704b32169a')
alt='\n\n'.join(x.strip('=') for x in v[230:236] if x)+'\n\n'
check(sha(alt)==sheet('chapters-050','S0808')[31]['SHA256'] and longest(normal[11],[norm(alt)])==4,'同梗对照')
if len(sys.argv)>3:
    cloud=Path(sys.argv[3])/'cloud'
    old=cloud/'034/S0796'
    check((old/'02 整理正文.txt').read_bytes()==body.encode() and (old/'00 存本.txt').read_bytes()==body.encode(),'存本')
    for folder,hashes in [('分章',[r['SHA256'] for r in chapters]),('附录',[sha(a) for a in anntexts])]:
        check([sha(f.read_bytes()) for f in sorted((old/folder).glob('*.txt'))]==hashes,folder)
    controls={'023':['F11','S0783','S0784','S0785','2854'],'024':['S0783'],'040':['2789-02'],'044':['S0668'],'050':['S0805','S0806','S0807','S0808'],'051':['2250'],'057':['S0783'],'058':['S0783']}
    refs=[norm(f.read_text(encoding='utf-8')) for b,ids in controls.items() for k in ids for d in ['分章','附录'] for f in (cloud/b/k/d).glob('*.txt')]
    check(len(refs)==320 and [longest(s,refs) for s in normal]==mx,'同题对照')
    print('存本、附录和320件异题对照通过')
dest=Path(__file__).with_name('jokes-082.csv')
check(dest.read_bytes()==buf.getvalue().encode('utf-8-sig'),'逐则表')
print('S0796 16则、64行、2附评、S0808第32则核对通过')
