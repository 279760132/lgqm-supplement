"""365 复验五个文件说明页及跨尺寸图像候选，不联网。"""
import argparse,csv,hashlib,io,json,re,subprocess,urllib.parse as u
from pathlib import Path
from PIL import Image
from lxml import html,etree
if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
PUB='c4515ce6870ceb359183a4cb2be8087021418ead'
END=('.jpg','.jpeg','.bmp','.webp','.png','.gif','.tiff','.jfif','.avif','.tif')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def rows(raw):return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args])
def anchor(snap,r):
    raw=(snap/('2654.tmp'if r['编号']=='2654'else'2804-02.tmp')).read_bytes()
    assert sha(raw)==r['源页SHA256']
    doc=html.fromstring(raw.splitlines()[int(r['快照HTML行'])-1].decode())
    a,=[z for z in doc.xpath('//a[img[@data-file-width]]')if r['存档图址'].endswith(z.find('img').get('src'))]
    return etree.tostring(a,encoding='utf-8',with_tail=False)
def detect(repo,vers):
 def cmd(*a):return ['git','-C',str(repo),'-c','core.quotepath=false',*a]
 lines=subprocess.check_output(cmd('rev-list','--objects',*vers)).decode().splitlines()
 pool={h:name for l in lines for h,s,name in [l.partition(' ')]if (name.startswith('img/')or name.lower().endswith(END))}
 dims={};invalid=0
 with subprocess.Popen(cmd('cat-file','--batch'),stdin=subprocess.PIPE,stdout=subprocess.PIPE) as g:
  for h,name in pool.items():
   g.stdin.write((h+'\n').encode());g.stdin.flush()
   hh,typ,z=g.stdout.readline().split()
   b=g.stdout.read(int(z));assert g.stdout.read(1)==b'\n'
   if typ!=b'blob':continue
   try:im=Image.open(io.BytesIO(b)); x,y=im.size
   except Exception:invalid+=1;continue
   dims[h]=(name,x,y,hashlib.sha256(b).hexdigest())
  g.stdin.close()
  assert g.wait()==0
 return dims,invalid
def refs(repo,rev,pool):
    paths={str(Path(x[0]).name)for x in pool.values()}
    b=subprocess.run(['git','-C',str(repo),'grep','-n','-F','/img/',rev,'--','content/beichao/*.md'],stdout=subprocess.PIPE,check=True).stdout
    out={}
    for l in b.decode().splitlines():
        v,f,n,t=l.split(':',3)
        for y in re.findall(r'/img/([^/?#)"\s]+)',t):
            if y in paths:out.setdefault(y,[]).append(Path(f).stem+'行'+n)
    return out
def main(p,v,north,orig,story,wx,batch,snap=None):
    def tab(name):return rows(git(p,'show',PUB+':'+name+'.csv'))
    def cloud(name):return tab('sources/cloud/'+name)
    jobs={r['编号']:r for r in tab('production/list')}
    cat={r['编号']:r for r in cloud('catalog')}
    for k,bt in [('2654','015'),('2804','088')]:
        d=v/'cloud'/bt/k
        b=(d/'02 整理正文.txt').read_bytes()
        chunks=[f.read_bytes()for f in sorted((d/'分章').glob('*.txt'))]
        assert sha(b)==cat[k]['存本SHA256'] and sha(b)[:12]==jobs[k]['版本指纹']
        assert cat[k]['分类']=='B' and jobs[k]['可开始制作']=='待核' and jobs[k]['已生成音频']=='未见'
        assert [sha(z)for z in chunks]==[r['SHA256']for r in cloud('chapters-'+bt)if r['编号']==k]
        assert b==b''.join(chunks)
    audio=v/'records/audio'
    files=[z for z in audio.glob('*')if z.suffix in ('.csv','.json')]
    assert len(files)==7
    text='\n'.join(z.read_text(encoding='utf-8-sig')for z in files)
    assert not any(t in text for t in ['盐场制镁砂','王小明的不归路','排骨队精英骷髅','2494336855','赵贵的新生活','赵贵新生活',jobs['2654']['版本指纹'],jobs['2804']['版本指纹']])
    byname=[r for r in rows((audio/'底稿对照.csv').read_bytes())if '红的领巾'in str(r)]
    assert text.count('红的领巾')==len(byname)==24 and {z['卷号']for z in byname}=={'2015'}
    keys=[r for r in cloud('pixel-targets-162')if r['编号'] in ('2654','2804')]
    figures=[];ratios=[];locations=[]
    for r in keys:
        k,l=r['编号'],r['旧页行']
        name=k+'-'+l
        node=(batch/'图链'/(name+'.xml')).read_bytes()
        if snap:assert node==anchor(snap,r)
        a=etree.fromstring(node)
        img=a.find('img')
        assert a.tag=='a'and r['存档图址'].endswith(img.get('src'))
        assert (img.get('data-file-width'),img.get('data-file-height'))==(r['标签原宽'],r['标签原高'])
        link=u.unquote(a.get('href').split('/web/')[1].split('/',1)[1])
        assert u.urlsplit(link).hostname=='lgqm.huijiwiki.com' and u.urlsplit(link).path=='/wiki/文件:'+u.unquote(img.get('src').split('/')[-1])
        receipt=(batch/'查档'/(name+'.json')).read_bytes()
        assert json.loads(receipt)=={'url':link,'archived_snapshots':{}}
        figures.append([k,l,r['灰机修订'],r['快照HTML行'],u.quote(link,safe=':/'),'未返回快照',sha(node),sha(receipt)])
    assert len(figures)==5
    for i,label in enumerate(['beichao','lgqm-original','lgqm_story','lgqm-wechat-ghz','项目图件至363']):
        if i<4:
            g=cloud('pixel-galleries-162')[i]
            assert label==g['对照库']
            rev=g['锁定修订'].split()
            images,invalid=detect([north,orig,story,wx][i],rev)
            assert len(images)==int(g['可读图头']) and invalid==int(g['404占位'])
        else:
            images={}
            root=v/'cloud'
            for f in sorted(root.glob('[0-9][0-9][0-9]/**/*')):
                if not f.is_file()or f.suffix.lower()not in END or int(f.relative_to(root).parts[0])>363:continue
                b=f.read_bytes()
                with Image.open(io.BytesIO(b))as im:x,y=im.size
                images[sha(b)]=(f.name,x,y,sha(b))
        if not i:
            paths=refs(north,rev[0],images)
            terms=['盐场制镁砂','王小明的不归路','吸附剂浆液','镁砂','赵贵的新生活','潘凤霞','赵贵新生活']
            args=[a for term in terms for a in ['-e',term]]
            hits=git(north,'grep','-l','-F',*args,rev[0],'--','content/beichao/*.md')
            topics={Path(z).stem for z in hits.decode().splitlines()}
            assert topics=={'613300','652460','670755'}
        for r in keys:
            k,l=r['编号'],r['旧页行']
            w,h=int(r['标签原宽']),int(r['标签原高'])
            sel=sorted((s,x,y,name)for name,x,y,s in images.values()if x>=100 and 2*abs(y*w-x*h)<=w)
            digest=sha(''.join(t[0]+'\n'for t in sel).encode())
            exact=sum((x,y)==(w,h)for s,x,y,f in sel)
            ratios.append([k,l,label,str(len(images)),str(len(sel)),str(exact),digest])
            for s,x,y,f in sel:
                if i==0:
                    citations=sorted(paths[Path(f).name])
                    assert not any(t.split('行')[0]in topics for t in citations)
                    loc='、'.join(citations)
                elif i==4:
                    assert s==sha((v/'cloud/181/S0918/原图.png').read_bytes())
                    loc='S0918'
                else:loc=f
                if l=='96':continue
                decision={'771887行86':'运煤车文字截图','608213行942':'地图局部'}.get(loc,'无同篇图位证据')
                locations.append([k,l,label,str(x),str(y),s,loc,decision])
    return {'figures':figures,'ratios':ratios,'positions':locations}
if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    for k in ['public','private','beichao','original','story','wechat']:arg.add_argument(k,type=Path)
    arg.add_argument('--batch',type=Path)
    arg.add_argument('--snap',type=Path)
    a=arg.parse_args()
    tables=main(a.public,a.private,a.beichao,a.original,a.story,a.wechat,a.batch or a.private/'cloud/365',a.snap)
    for name,data in tables.items():
        assert data==[list(z.values())for z in rows((HERE/(name+'-365.csv')).read_bytes())],name
    print('365 正文、分章、图链回执与比例候选通过', {k:len(z)for k,z in tables.items()},'原页复核'if a.snap else'未附原页')
