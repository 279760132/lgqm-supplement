"""按六处原图标签的完整像素尺寸筛历史图像，不回写图像及底稿。"""
import gzip,base64,zipfile
if not __debug__:raise SystemExit("请启用断言")
import subprocess,hashlib,sys,io,csv,collections,json
from pathlib import Path
from PIL import Image
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
ORIG='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
STORY='2df8c88c37830ec5c9fea6211e8dfc9360cfc442'
WX='9b48763cd0211e1043bff38aaf34d82d231fdf4f'
targets={'2178':(580,580),'2654-1':(580,180),'2654-2':(512,384),'2804-11':(580,319),'2804-12':(580,359),'2804-13':(580,321)}
def scan(repo,*versions):
 def cmd(*args):return ['git','-C',str(repo),'-c','core.quotePath=false',*args]
 obj={};seen=collections.Counter()
 for line in subprocess.check_output(cmd('rev-list','--objects',*versions)).decode().splitlines():
  h,sep,name=line.partition(' ')
  if not name: continue
  if name.startswith('img/')or Path(name).suffix.casefold()in {'.jpg','.jpeg','.gif','.png','.bmp','.webp','.tiff','.tif','.avif','.jfif'}:obj[h]=name
 matches={}
 with subprocess.Popen(cmd('cat-file','--batch'),stdout=subprocess.PIPE,stdin=subprocess.PIPE) as g:
  for h,name in obj.items():
   g.stdin.write((h+'\n').encode());g.stdin.flush()
   key,typ,n=g.stdout.readline().split()
   assert key.decode()==h
   b=g.stdout.read(int(n))
   assert g.stdout.read(1)==b'\n'
   if typ!=b'blob':continue
   try:
    img=Image.open(io.BytesIO(b))
    w,hg=img.size;fmt=img.format
   except Exception as e:
    assert h=='94da9ab8be6957c1466a6a165206d6fa6ccfb361'and b'404 Not Found'in b and len(b)==146
    seen['404']+=1
    continue
   seen[fmt]+=1
   for k,size in targets.items():
    if (w,hg)==size:matches[h]=(k,w,hg,fmt,len(b),sha(b))
  g.stdin.close()
  assert g.wait()==0
 assert sum(seen.values())==len(obj)
 return seen,matches
def sha(b):return hashlib.sha256(b).hexdigest()
def data_uris(v):
    layout=json.loads(gzip.decompress((v/'history/layout.json.gz').read_bytes()))
    parts={int(f.stem[5:]):f.read_bytes()for f in (v/'history').glob('part-*.bin')}
    counts=collections.Counter()
    found=set()
    for p,(size,h,kind)in json.loads((v/'inventory/library.json').read_text()).items():
        if not p.endswith('.zip'):continue
        if kind=='plain':d=(v/'library'/p).read_bytes()
        else:d=b''.join(base64.b64decode(e,validate=True)if isinstance(e,str)else parts[e[0]][e[1]:e[1]+e[2]]for e in layout[p])
        assert sha(d)==h and len(d)==size
        with zipfile.ZipFile(io.BytesIO(d))as z:
            counts['archives']+=1
            for x in z.infolist():
                if x.is_dir():continue
                counts['members']+=1
                b=z.read(x)
                assert b'data:image/'not in b.lower()
                assert not b.startswith((b'\x89PNG',b'\xff\xd8\xff',b'GIF87a',b'GIF89a',b'BM')) and b[8:12]!=b'WEBP'
                counts['checked']+=1
    assert counts=={'archives':84,'members':69517,'checked':69517}
    print('84个压缩包，69517个非目录成员，未命中指定图像标识')
OBS={
 '4313985e7f017fc7c29e9ea9213a77bf7bd2d5ef':'人物剧照，北朝713893第38行',
 '780f944e1d2fea716e5aa499d8c109a4c61c26b6':'机械示意，北朝309299第18行',
 '2c884a26fbe4c346bbe7e70950ed7f34bda86a57':'食品照片，北朝613870第352行',
 'a425d2d7e0fb43e9d70c0d7bd41407545823d822':'红衣人物画，《张岱临高见闻录》第69节'}
BASE='b3cc55a3c4c564ffd3a43c1a756b808a93310e2f'
def git(p,r,f):return subprocess.check_output(['git','-C',p,'show',r+':'+f]).decode('utf-8-sig')
def verify(pub,v,north,orig,story,wx,pages=None):
    def read(name):return list(csv.DictReader(io.StringIO(git(pub,BASE,'sources/cloud/'+name+'.csv'))))
    queue={r['编号']:r for r in read('queue-158')}
    for key in ['2178','2654','2804']:assert queue[key]['158批末']=='待核'
    meta=[['编号','旧页行','灰机修订','快照HTML行','标签原宽','标签原高','源页SHA256','存档图址']]
    positions=[('2178',953,1302,3),('2654-1',58,494,1),('2654-2',96,514,2),('2804-11',135,536,12),('2804-12',171,558,13),('2804-13',173,559,14)]
    for tag,line,n,pos in positions:
        k=tag[:4]
        w,h=targets[tag]
        if k=='2804':
            entry,=[r for r in read('huijipages-124')if r['修订号']=='12342']
            fig,=[r for r in read('zhaogui-124')if r['季']=='2'and int(r['旧页行'])==line]
            url=fig['存档图址']
            assert fig['核文']=='原题空' and (int(fig['图标宽']),int(fig['图标高']))==(w,h)
        else:
            entry,=[r for r in read('snapshot-121')if r['编号']==k and '第'+str(pos)+'张图'in r['结论']]
            url=entry['地址']
        if pages:
            from lxml import html
            blob=(pages/('2804-02.tmp'if k=='2804'else k+'.tmp')).read_bytes()
            assert sha(blob)==entry['页面SHA256']
            img=html.fromstring(blob.decode()).get_element_by_id('mw-content-text').xpath('.//img')[pos-1]
            assert img.sourceline==n and img.get('src')==url
            assert (int(img.get('data-file-width')),int(img.get('data-file-height')))==(w,h)
        meta.append([k,line,entry['修订号'],n,w,h,entry['页面SHA256'],url])
    print('已核完整快照图标签'if pages else'未提供完整HTML，图址与源页指纹按121及124表校验')
    result=[['对照库','锁定修订','范围内图像候选对象','可读图头','404占位','同尺寸对象']]
    matches=[['对照库','图位','宽','高','格式','字节数','SHA256','Git对象','目核排除依据']]
    found=set()
    for key,root,refs in [('beichao',north,[NORTH]),('lgqm-original',orig,[WIKI,ORIG]),('lgqm_story',story,[STORY]),('lgqm-wechat-ghz',wx,[WX])]:
        hist,same=scan(root,*refs)
        count=sum(hist.values())
        result.append([key,' '.join(refs),count,count-hist['404'],hist['404'],len(same)])
        for oid,e in sorted(same.items()):
            matches.append([key,*e,oid,OBS[oid]])
            found.add(oid)
    assert found==set(OBS)and len(matches)==6
    for tid,l,filename in [(713893,38,'084951p4c977crc9x4rlc4.jpg'),(309299,18,'185853qnn221oedeqrzojn.jpg'),(613870,352,'201054mqee05t5sot3aoag.jpg')]:
        assert filename in git(north,NORTH,f'content/beichao/{tid}.md').splitlines()[l-1]
        assert subprocess.check_output(['git','-C',north,'rev-parse',NORTH+':img/'+filename]).decode().strip()in found
    data_uris(v)
    return {'pixel-targets':meta,'pixel-galleries':result,'pixel-exclusions':matches}
if __name__=='__main__':
    if len(sys.argv)not in (7,8):raise SystemExit('参数为 补遗库 私存根 北朝库 原书库 lgqm_story lgqm-wechat-ghz [三份原页所在目录]')
    for name,rows in verify(*map(Path,sys.argv[1:])).items():
        f=Path(__file__).with_name(name+'-162.csv')
        assert list(csv.reader(f.open(encoding='utf-8-sig')))==[list(map(str,r))for r in rows],name
        print(name,len(rows)-1)
