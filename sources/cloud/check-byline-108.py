"""仅校验，不输出原文。依次传私存根、原书库根、北朝备份根。"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re,subprocess,sys

priv,wiki,north=map(Path,sys.argv[1:])
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args]).decode().splitlines()
def read(p,sha):
    b=p.read_bytes()
    assert sha256(b).hexdigest()==sha
    return b.decode().splitlines()

p,=(priv/'library').glob('*十三辑/分书/S0644 *')
idx,=(p/'附录').glob('001*.txt')
second,=(p/'附录').glob('002*.txt')
summary=read(idx,'853ca601ce99b991c79326b96b71dc38662445c8df176b179800b3aa9425d663')
a=read(p/'02 校读正文.txt','0a45e5110540da8a9b8b17759024dddc81a40b115813fe0118289848e9f47e10')
s=read(second,'b75fac318cceba42492a49613dbb11ceb236e567ca617c65ddc608f8b585abbf')
assert '搬运'in summary[0] and '不包括初号班'in summary[0] and '重逢'in summary[2] and '抓贼'in summary[6]
assert a[46][4:6]==a[128][33:35]=='**'
w=git(wiki,'show',W+':data/wikitext/当王洛宾主席忘记拉裤子拉链.txt')
assert 'bart' in w[6] and '举个栗子' in w[15] and '42235720' in w[16]
n=git(north,'show',N+':content/beichao/767742.md')
for i,j,k,q in [(35,70,44,71),(77,112,86,14)]:
    src=s[i-1]
    assert src[q-1:q+1]=='**' and w[j-1]==n[k-1]
    assert src[:q-1]+w[j-1][q-1:q+1]+src[q+1:]==w[j-1]
assert w[69][70:72]==w[111][13:15]!='**'
pat='^(bart|bonex|举个栗子) 于 '
paths=git(north,'grep','-liE',pat,N,'--','content/beichao/*.md')
assert len(paths)==188
posts={}
for f in paths:
    tid=int(Path(f).stem)
    lines=git(north,'show',f)
    for i,t in enumerate(lines,1):
        m=re.match(pat,t,re.I)
        if not m:continue
        body=[]
        for z in lines[i:]:
            if z=='---------':break
            if z.strip() and not z.startswith('>'):body.append(z)
        posts[tid,i]=(m[1],'\n'.join(body))
assert Counter(name for name,body in posts.values())=={'bart':968,'bonex':26}
def where(pattern,who):
    return [(tid,i)for (tid,i),(name,body)in posts.items()if name==who and re.search(pattern,body)]
assert where('季鉴|周深|重逢|抓贼|会升职吗|光辉普照大地|妨碍他逮捕','bart')==[]
assert where('林子琪','bart')==[(759985,7948),(765285,10)]
assert where('谢伟思','bart')==[(757873,338),(757873,790),(763205,218),(763205,254),(765285,10)]
assert where('管天|管地|集中处理场','bonex')==[(722747,10)]
assert where('公厕','bonex')==[(722747,44)] and where('填埋','bonex')==[(722747,470)]
assert [i for tid,i in posts if tid==722747]==[10,44,88,242,260,274,316,470]
z=git(north,'show',N+':content/beichao/722747.md')
assert '疏忽' in z[323] and '江心洲'in z[323] and '填埋'in z[479]
paper=read(priv/'cloud/082/S0768/02 整理正文.txt','bfec6e03ed8fd84ca575cd49702dcf7da2e75b3ba0ed6b00d05e78641d7ece8e')
assert '（****）和（******）'in paper[20] and paper[20] in z[15].replace(chr(92),'')
print('188个主题，bart 968条，bonex 26条。第二篇两处有对文，第一、三篇与S0768仍待核。')
