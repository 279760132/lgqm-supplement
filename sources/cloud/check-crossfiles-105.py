"""只读。两个位置参数依次为私存和含第104批历史的补遗库根目录。"""
from collections import defaultdict,Counter
from pathlib import Path
import base64,csv,gzip,hashlib,html,io,json,re,subprocess,sys,unicodedata,zipfile

pri,pub=map(Path,sys.argv[1:])
base='9d68481ed93b5237d53eb01fa06dff5c7f5090fe'
def table(name):
    b=subprocess.check_output(['git','-C',str(pub),'show',base+':'+name])
    return {r['编号']:r for r in csv.DictReader(io.StringIO(b.decode('utf-8-sig')))}
def h(b):return hashlib.sha256(b).hexdigest()
def norm(t):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
cloud=table('sources/cloud/catalog.csv')
rows=[k for k,r in table('production/list.csv').items() if r['可开始制作']=='待核']
assert len(rows)==54
assert h((pri/'inventory/library.json').read_bytes())=='07c205fc51f6df7d2b72a8ff4a42a65b568fa87d938d3b589dc9179ceb826bf4'
assert h((pri/'history/layout.json.gz').read_bytes())=='50db7a687a22882f939e47d2adf6bfef777f50d51cd9eec01aca0e31a77078c6'
inventory=json.loads((pri/'inventory/library.json').read_text())
source={i[1]:pri/'library'/nm for nm,i in inventory.items() if nm.endswith('.txt')and i[2]=='plain'}
need={}
look=defaultdict(list)
for k in rows:
    if k=="S0261":continue
    sha=cloud[k]['存本SHA256']
    p=source.get(sha) or next(a for a in pri.glob('cloud/*/'+k+'/*.txt') if h(a.read_bytes())==sha)
    assert h(p.read_bytes())==sha
    a=p.read_text(encoding='utf8').splitlines()
    for i,s in enumerate(a,1):
        if not s or re.search('歌词|引唱|音乐|演唱|唱歌|歌曲|合唱|吟诵|奏乐',s):continue
        slots=[m.span() for m in re.finditer(r'[*]{1,8}|[█□]{1,6}|[xX]{2,}|[?]{2,4}',s)]
        if k=='2599' and i==257:slots.append((185,185))
        if k=='2640' and i==7:slots.append((0,1))
        if k=='2460-25' and i==155:slots.append((140,140))
        for p,q in slots:
            if p and q<len(s) and s[p-1].isdigit() and s[q].isdigit():continue
            if k in ['2381','2178'] and len(s)<25:continue
            left=norm(s[:p]);right=norm(s[q:])
            if len(left)<6 and i>=3:left=norm(a[i-3])+left
            if len(right)<6 and i+1<len(a):right+=norm(a[i+1])
            left,right=left[-7:],right[:7]
            if min(len(left),len(right))<4 or max(len(left),len(right))<7:continue
            key=(k,i,p+1,q-p)
            need[key]=(left,right,norm(s[p:q]))
            look[left if len(left)==7 else right].append(key)
print('待核',len(rows),'纳检',len(set(k[0] for k in need)),len(need),flush=True)
layout=json.loads(gzip.decompress((pri/'history/layout.json.gz').read_bytes()))
pieces={int(p.stem[5:]):p.read_bytes() for p in (pri/'history').glob('part-*.bin')}
seen=set()
count=Counter()
same=Counter()
other=Counter()
def scan(path,b):
    if not path.endswith(('.txt','.html','.md','.csv','.json')):return
    count['files']+=1
    sha=h(b)
    if sha in seen:return
    seen.add(sha)
    count['bytes']+=len(b)
    t=b.decode('utf-8-sig','replace')
    if path.endswith(('.html','.md','.json','.csv')):
        t=html.unescape(re.sub('<[^<>]{1,160}>','',t))
    z=norm(t)
    for w,keys in look.items():
        j=z.find(w)
        while j>=0:
            for key in keys:
                left,right,old=need[key]
                for n in range(10):
                    u=j+7 if len(left)==7 else j-n
                    v=u+n
                    if u<len(left) or z[u-len(left):u]!=left or z[v:v+len(right)]!=right:continue
                    if z[u:v]==old:same[key]+=1
                    else:other[key]+=1
            j=z.find(w,j+1)
for nm in inventory:
    if nm.endswith(('.txt','.html','.md','.csv','.json')):
        b=(pri/'library'/nm).read_bytes()
        assert h(b)==inventory[nm][1]
        scan(nm,b)
for nm in inventory:
    if not nm.endswith('.zip'):continue
    if nm in layout:
        buf=io.BytesIO()
        for f in layout[nm]:
            if isinstance(f,str):buf.write(base64.b64decode(f,validate=True))
            else:
                n,l,size=f
                buf.write(pieces[n][l:l+size])
        raw=buf.getvalue()
    else:raw=(pri/'library'/nm).read_bytes()
    assert h(raw)==inventory[nm][1]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        count['zips']+=1
        for info in z.infolist():
            if info.filename.endswith(('.txt','.html','.md','.csv','.json')):
                scan(info.filename,z.read(info))
print('历史',dict(count),len(seen),flush=True)
for name in ['records','cloud']:
    root=pri/name
    for p in sorted(root.rglob('*')):
        prefix=p.relative_to(root).parts[0]
        if name=='cloud' and (not re.fullmatch('[0-9]{3}',prefix) or int(prefix)>104):continue
        if p.is_file() and p.name.endswith(('.txt','.html','.md','.csv','.json')):
            scan(p.name,p.read_bytes())
    print(name,dict(count),len(seen),flush=True)
assert count=={'files':104715,'bytes':465401807,'zips':84} and len(seen)==29904
assert len(same)==241 and list(other)==[('2178',551,123,3)]
old_page=next(p for p in pri.glob('cloud/003/2178/*.txt') if h(p.read_bytes())=='4c7384386290447039efebfb0cc9c91acbcd6642458704d0d28f9aeac4afd8e7')
old_lines=old_page.read_text(encoding='utf8').splitlines()
assert old_lines[1200].endswith('***') and old_lines[1201].strip()=='</div>' and '注***' in old_lines[1247]
result=[['编号','选本行','行内首位','符号长度','前取字数','后取字数','间隔归一相同次数','间隔归一不同次数']]
for key,(left,right,old) in need.items():
    result.append(list(map(str,(*key,len(left),len(right),same[key],other[key]))))
print('相同位置',len(same),'差异位置',len(other),'不同值位置',list(other)[:15],flush=True)
table_path=Path(__file__).with_name('crossfiles-105.csv')
assert list(csv.reader(table_path.open(encoding='utf-8-sig')))==result
