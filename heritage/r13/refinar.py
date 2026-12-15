#!/usr/bin/env python3
# Selective R13 overlay. Run with the extracted original R12 and its requirements.
from pathlib import Path
import sys,math,csv,shutil,hashlib,json,unicodedata as ud,string,argparse,zipfile,functools,io,base64
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ndi
import cairosvg
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--base',type=Path,default=ROOT/'base'/'arede-r12-concepcao');ap.add_argument('--serif-zip',type=Path);ap.add_argument('--proofs-only',action='store_true');a=ap.parse_args();BASE=a.base.resolve()
if not BASE.exists():
 with zipfile.ZipFile(ROOT/'base'/'arede-tipografia-R12-para-apreciacao-e-Claude.zip') as z:z.extractall(BASE.parent)
if not (BASE/'trabalho'/'arede-r10-fechamento'/'formas-calibradas').exists():
 import subprocess;subprocess.run([sys.executable,str(BASE/'preparar.py')],cwd=BASE,check=True)
sys.path.insert(0,str(BASE));import desenvolver as D;import complementar as C
from pranchas_r12 import text,line
W,N,T,INK,BG,SUB=D.W,D.N,D.T,D.INK,D.BG,D.SUB
V=ROOT/'vetores';P=ROOT/'pranchas';P.mkdir(exist_ok=True);changes=[];modified={}
def dest(st,c,w,ver='R13'):return (V if ver=='R13' else BASE/'vetores')/st/str(w)/(f'U+{ord(c):04X}.svg' if len(c)==1 else c+'.svg')
@functools.lru_cache(None)
def src(st,c,w,ver='R13'):return dest(st,c,w,ver).read_text()
@functools.lru_cache(None)
def box(st,c,w,ver='R13'):return D.bounds(src(st,c,w,ver))
def xy(x,y):return f'{x:.3f} {y:.3f}'
def fill(d):return f'<path d="{d}" fill="{INK}" fill-rule="evenodd"/>'
def wrap(b):
 s=D.svg(b,'-150 -1100 2000 1500');x,y,X,Y=D.bounds(s);return D.svg(b,f'{x-24:.3f} {y-24:.3f} {X-x+48:.3f} {Y-y+48:.3f}')
def rr(x,y,w,h,rx,ry):
 rx=min(rx,w/2);ry=min(ry,h/2);k=.55228475
 return f'M {xy(x+rx,y)} H {x+w-rx:.3f} C {xy(x+w-rx+k*rx,y)} {xy(x+w,y+ry-k*ry)} {xy(x+w,y+ry)} V {y+h-ry:.3f} C {xy(x+w,y+h-ry+k*ry)} {xy(x+w-rx+k*rx,y+h)} {xy(x+w-rx,y+h)} H {x+rx:.3f} C {xy(x+rx-k*rx,y+h)} {xy(x,y+h-ry+k*ry)} {xy(x,y+h-ry)} V {y+ry:.3f} C {xy(x,y+ry-k*ry)} {xy(x+rx-k*rx,y)} {xy(x+rx,y)} Z'
def ep(cx,cy,rx,ry,a):return np.array([cx+rx*math.cos(a),cy+ry*math.sin(a)])
def tangent(rx,ry,a):return np.array([-rx*math.sin(a),ry*math.cos(a)])
def arc(cx,cy,rx,ry,a,b):
 n=max(1,math.ceil(abs(b-a)/(math.pi/2)));v=np.linspace(a,b,n+1);out=[]
 for aa,bb in zip(v[:-1],v[1:]):
  k=4/3*math.tan((bb-aa)/4);s=ep(cx,cy,rx,ry,aa);e=ep(cx,cy,rx,ry,bb);out.append('C '+xy(*(s+k*tangent(rx,ry,aa)))+' '+xy(*(e-k*tangent(rx,ry,bb)))+' '+xy(*e))
 return ' '.join(out)
def ell(cx,cy,rx,ry):return 'M '+xy(cx+rx,cy)+' '+arc(cx,cy,rx,ry,0,2*math.pi)+' Z'
def rad(w,t):return t*(.5-.16*max(0,w-500)/400)
def cap_top(x,t,top,r):
 k=.55228475;q=t/2;return f'C {xy(x,top+r-k*r)} {xy(x+q-k*q,top)} {xy(x+q,top)} C {xy(x+q+k*q,top)} {xy(x+t,top+r-k*r)} {xy(x+t,top+r)}'
def foot(x,t,r,sign):
 k=.55228475;q=t/2;return f'C {xy(x,-r+k*r)} {xy(x+sign*(q-k*q),0)} {xy(x+sign*q,0)} C {xy(x+sign*(q+k*q),0)} {xy(x+sign*t,-r+k*r)} {xy(x+sign*t,-r)}'
def entry(width,t,cy,ry):
 cx=width/2;jx=t+max(5,min(22,t*.19));theta=-math.acos((jx-cx)/cx);pt=ep(cx,cy,cx,ry,theta);v=tangent(cx,ry,theta);v/=np.linalg.norm(v);y=pt[1]-max(10,t*.32);return theta,y,f'C {xy(t,y+max(5,t*.14))} {xy(*(pt-v*max(5,t*.15)))} {xy(*pt)}'
def bowl(c,w,width,t):
 r=rad(w,t);top=-700 if c in 'bd' else -690;h=t*(.98-.035*max(0,w-600)/300);theta,y,j=entry(width,t,-250,250)
 d=f'M 0 {top+r:.3f} '+cap_top(0,t,top,r)+f' V {y:.3f} '+j+' '+arc(width/2,-250,width/2,250,theta,math.pi)+' Z '+ell(width/2,-250,width/2-t,250-h)
 b=fill(d);trans={'b':'','d':f'translate({width:.3f} 0) scale(-1 1)','p':'translate(0 -500) scale(1 -1)','q':f'translate({width:.3f} -500) scale(-1 -1)'}[c]
 return wrap(f'<g transform="{trans}">{b}</g>' if trans else b)
def shoulder(c,w,width,t):
 r=rad(w,t);h=t*(.98-.035*max(0,w-600)/300);cy=-245;ry=255;mid=width/2;inner=-500+h
 def inner_arc(left,right):return f' V {cy} '+arc((left+right)/2,cy,(right-left)/2,cy-inner,0,-math.pi)+f' V {-r:.3f} '
 if c=='n':
  d=f'M 0 {-r:.3f} V {cy} '+arc(mid,cy,mid,ry,math.pi,2*math.pi)+f' V {-r:.3f} '+foot(width,t,r,-1)+inner_arc(t,width-t)+foot(t,t,r,-1)+' Z'
 elif c=='h':
  theta,y,j=entry(width,t,cy,ry);d=f'M 0 {-r:.3f} V {-700+r:.3f} '+cap_top(0,t,-700,r)+f' V {y:.3f} '+j+' '+arc(mid,cy,mid,ry,theta,0)+f' V {-r:.3f} '+foot(width,t,r,-1)+inner_arc(t,width-t)+foot(t,t,r,-1)+' Z'
 else:
  rx=(mid+t/2)/2;cx=rx;blend=max(6,min(22,t*.23));aa=-math.acos((mid-blend-cx)/rx);pt=ep(cx,cy,rx,ry,aa);v=tangent(rx,ry,aa);v/=np.linalg.norm(v);q=pt+v*blend*.48;vy=pt[1]+blend*.36
  d=f'M 0 {-r:.3f} V {cy} '+arc(cx,cy,rx,ry,math.pi,2*math.pi+aa)+f' C {xy(*q)} {xy(mid-blend*.42,vy)} {xy(mid,vy)} C {xy(mid+blend*.42,vy)} {xy(width-q[0],q[1])} {xy(width-pt[0],pt[1])} '+arc(width-cx,cy,rx,ry,math.pi-aa,2*math.pi)+f' V {-r:.3f} '+foot(width,t,r,-1)+inner_arc(mid+t/2,width-t)+foot(mid+t/2,t,r,-1)+inner_arc(t,mid-t/2)+foot(t,t,r,-1)+' Z'
 return wrap(fill(d))
def poly(pts,rads):
 pts=[np.array(p,float) for p in pts];v=[]
 for i,p in enumerate(pts):
  l=pts[i-1]-p;r=pts[(i+1)%len(pts)]-p;L=np.linalg.norm(l);R=np.linalg.norm(r);d=min(rads[i],L*.23,R*.23);v.append((p+l*d/L,p,p+r*d/R))
 return 'M '+xy(*v[0][0])+' '.join((' L '+xy(*e) if i else '')+' C '+xy(*(e+(p-e)*.72))+' '+xy(*(f+(p-f)*.72))+' '+xy(*f) for i,(e,p,f) in enumerate(v))+' Z'
def low(c,w):
 x,y,X,Y=box('redonda',c,w,'R12');width=X-x;t=T[W.index(w)]*(1-.065*max(0,w-600)/300);r=rad(w,t)
 if c in 'bdpq':return bowl(c,w,width,t)
 if c in 'nmh':return shoulder(c,w,width,t)
 if c=='i':
  di=max(t+6,min(t*1.10+7,t+13));cx=max(di,t)/2;return wrap(fill(rr(cx-t/2,-500,t,500,t/2,r))+D.dot(cx,-670+di/2,di/2))
 if c=='l':
  end=width-r;by=-max(90,1.15*t);d=f'M 0 {-700+r:.3f} '+cap_top(0,t,-700,r)+f' V {by:.3f} C {xy(t,by*.43)} {xy(end-(end-t)*.5,-t)} {xy(end,-t)} C {xy(width,-t)} {xy(width,0)} {xy(end,0)} C {xy(end*.39,0)} {xy(0,by*.49)} {xy(0,by)} Z';return wrap(fill(d))
 if c in 'uw':
  # The inverted shoulders share the continuous arches and straight walls of n/m.
  return wrap('<g transform="translate(0 -500) scale(1 -1)">'+D.inner(shoulder('n' if c=='u' else 'm',w,width,t))+'</g>')
 if c=='z':
  # Both horizontal runs have the same physical width; small centerline bends preserve the soft terminals.
  h=t*.94;q=h/2;left=q;right=width-q;yt=-500+q;yb=-q;f=min(20,t*.18)
  d=f'M {xy(left,yt)} H {right-f:.3f} Q {xy(right,yt)} {xy(right-f*.72,yt+f)} L {xy(left+f*.72,yb-f)} Q {xy(left,yb)} {xy(left+f,yb)} H {right:.3f}'
  return wrap(D.stroke(d,h))
 if c=='j':
  # A controlled curve and a geometrically straight descender, with the same dot as i.
  q=t/2;di=max(t+6,min(t*1.10+7,t+13));x=width-max(q,di/2);end=190-q
  d=f'M {xy(x,-500+q)} V {max(-20,end-1.40*t-90):.3f} C {xy(x,end-65)} {xy(x*.73,end)} {xy(x*.40,end)} Q {xy(q+max(8,t*.12),end)} {xy(q,end-max(38,t*.40))}'
  return wrap(D.stroke(d,t)+D.dot(x,-670+di/2,di/2))
 if c in 'ft':
  # The stem and the bar use independent thicknesses. A short, controlled fillet softens each inner junction.
  q=t/2;bx=width*(.37 if c=='f' else .43);h=t*.91;by=-455 if c=='f' else -490;bl=h/2;br=width-h/2 if c=='t' else width*.82-h/2
  if c=='f':
   d=f'M {xy(bx,-q)} V {-500:.3f} C {xy(bx,-625)} {xy(width*.57,-700+q)} {xy(width*.76,-700+q)} Q {xy(width*.88,-700+q)} {xy(width-q,-700+q+max(16,t*.27))}'
  else:
   bottom=-q;d=f'M {xy(bx,-670+q)} V {(-max(115,1.2*t)):.3f} C {xy(bx,-q-max(20,t*.30))} {xy(width*.63,bottom)} {xy(width*.77,bottom)} Q {xy(width*.86,bottom)} {xy(width-q,bottom-max(16,t*.28))}'
  b=D.stroke(d,t)+D.stroke(f'M {xy(bl,by)} H {br:.3f}',h)
  # Analytic tangent patches, restricted to the four small reentrant corners.
  f=min(10,t*.10)
  for sx in [-1,1]:
   for sy in [-1,1]:
    xx=bx+sx*q;yy=by+sy*h/2
    b+=fill(f'M {xy(xx,yy)} L {xy(xx+sx*f,yy)} Q {xy(xx,yy)} {xy(xx,yy+sy*f)} Z')
  return wrap(b)
 if c=='k':
  q=t/2;h=t*.93;x=q;tip=width-h/2;mid=-260
  joinx=width*.35;joiny=-306; b=fill(rr(0,-700,t,700,q,r))+D.stroke(f'M {xy(x,mid)} C {xy(width*.19,mid-12)} {xy(joinx-width*.09,joiny+27)} {xy(joinx,joiny)} C {xy(joinx+width*.19,joiny-57)} {xy(width*.77,-398)} {xy(tip,-500+h/2)}',h)+D.stroke(f'M {xy(joinx,joiny)} L {xy(tip,-h/2)}',h)
  return wrap(b)
 raise ValueError(c)
# Remaining italic glyphs: explicit independent skeletons, sharing R12's provisional angle.
IC={
'B':(565,'M .045 1 V .08 Q .045 0 .12 0 L .43 0 C .72 0 .93 .09 .93 .245 C .93 .395 .76 .47 .48 .48 L .045 .50 M .48 .48 C .79 .48 .98 .59 .98 .75 C .98 .92 .75 1 .43 1 L .045 1'),
'C':(615,'M .94 .15 C .79 .035 .62 -.005 .46 .015 C .19 .045 .035 .245 .035 .535 C .035 .82 .23 1 .51 1 C .71 1 .85 .93 .97 .81'),
'D':(610,'M .045 .99 V .055 Q .045 0 .10 0 L .34 0 C .75 0 .97 .19 .97 .49 C .97 .80 .75 1 .34 1 L .045 1'),
'E':(505,'M .96 .015 L .12 0 Q .045 0 .045 .085 V .91 Q .045 1 .13 1 L .98 .985 M .045 .535 L .83 .475'),
'F':(490,'M .045 1 V .085 Q .045 0 .125 0 L .98 .015 M .045 .52 L .84 .46'),
'H':(590,'M .045 1 V 0 M .965 1 V 0 M .045 .525 C .32 .505 .68 .49 .965 .47'),
'I':(260,'M .05 .015 L .95 0 M .50 .015 V .985 M .05 1 L .95 .985'),
'J':(450,'M .96 0 V .67 C .96 .89 .78 1 .51 1 C .26 1 .13 .935 .045 .81'),
'K':(565,'M .04 1 V 0 M .94 .01 C .71 .21 .39 .45 .04 .58 M .37 .385 C .58 .61 .79 .88 .99 1'),
'L':(475,'M .045 0 V .85 C .045 .95 .095 1 .22 1 L .98 .985'),
'O':(640,'M .52 0 C .79 0 .98 .19 .98 .48 C .98 .79 .78 1 .48 1 C .20 1 .035 .79 .035 .53 C .035 .22 .23 0 .52 0 Z'),
'P':(545,'M .045 1 V .07 Q .045 0 .115 0 L .44 0 C .78 0 .98 .12 .98 .285 C .98 .46 .78 .565 .44 .565 L .045 .58'),
'T':(560,'M .02 .018 L .98 0 M .51 .015 V 1'),
'U':(600,'M .04 0 V .60 C .04 .855 .22 1 .49 1 C .78 1 .96 .825 .96 .585 V 0'),
'V':(600,'M .02 0 C .17 .37 .31 .74 .455 .96 Q .50 1.035 .545 .96 C .70 .72 .83 .35 .98 0'),
'W':(820,'M .02 0 C .095 .36 .16 .72 .225 .94 Q .25 1.035 .28 .94 C .36 .75 .43 .48 .48 .33 Q .505 .255 .53 .33 C .59 .49 .66 .74 .72 .94 Q .75 1.035 .78 .94 C .86 .64 .94 .30 .98 0'),
'X':(580,'M .045 .015 C .31 .31 .69 .72 .98 1 M .97 0 C .70 .29 .31 .72 .025 1'),
'Y':(590,'M .025 0 C .16 .17 .33 .37 .50 .55 C .67 .37 .84 .18 .98 0 M .50 .55 V 1'),
'Z':(540,'M .04 .015 L .93 0 Q .99 0 .95 .055 L .065 .945 Q .025 1 .105 1 L .98 .985'),
'0':(465,'M .53 0 C .81 0 .98 .205 .98 .485 C .98 .78 .79 1 .48 1 C .18 1 .035 .79 .035 .525 C .035 .22 .22 0 .53 0 Z'),
'1':(345,'M .04 .165 Q .28 .10 .53 0 V 1 M .06 1 L .98 .985'),
'4':(540,'M .755 1 V .055 Q .755 -.015 .71 .055 C .49 .285 .27 .50 .055 .655 Q .015 .69 .10 .69 L .98 .675'),
'8':(515,'M .505 0 C .77 0 .94 .105 .94 .255 C .94 .405 .755 .49 .49 .49 C .225 .49 .06 .40 .06 .255 C .06 .105 .235 0 .505 0 Z M .49 .49 C .79 .49 .98 .595 .98 .75 C .98 .91 .79 1 .49 1 C .20 1 .025 .90 .025 .75 C .025 .595 .20 .49 .49 .49 Z')}
def ital(c,w):
 width,p=IC[c];t=T[W.index(w)]*.94*(1-.035*max(0,w-700)/200);width+=(t-57)*.32;b=D.stroke(C.cap_transform(p,width,t),t);return D.normalize(D.svg(f'<g transform="matrix(1 0 -.17 1 119 0)">{b}</g>',f'-80 -100 {width+340} 1000'),-700)
def writecsv(p,rows):
 with p.open('w',encoding='utf8',newline='') as f:wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
def save(st,c,w,s,why):
 p=dest(st,c,w);old=p.read_bytes();p.write_text(s);modified[st,c,w]=why;changes.append(dict(estilo=st,glifo=c,peso=w,arquivo=str(p.relative_to(ROOT)),decisao=why,sha_R12=hashlib.sha256(old).hexdigest(),sha_R13=hashlib.sha256(p.read_bytes()).hexdigest()))
def composite(st,c,w):
 dec=ud.normalize('NFD',c);s=dest(st,dec[0],w).read_text();x,y,X,Y=D.bounds(s);layers=[D.inner(s)];top=y;bot=Y
 for k in dec[1:]:
  ms=dest(st,k,w).read_text();ax,ay,AX,AY=D.bounds(ms);aw,ah=AX-ax,AY-ay;cx=(x+X)/2
  if k=='\u031b':nx=X-aw*.42;ny=y-35
  elif ud.combining(k)>=230:nx=cx-aw/2;ny=top-(32 if len(layers)==1 else 20)-ah
  elif k in '\u0327\u0328':nx=x+(X-x)*(.74 if k=='\u0328' else .5)-aw*.55;ny=bot-T[W.index(w)]*.28
  else:nx=cx-aw/2;ny=bot+25
  layers.append(f'<g transform="translate({nx-ax:.3f} {ny-ay:.3f})">{D.inner(ms)}</g>');top=min(top,ny);bot=max(bot,ny+ah)
 return wrap(''.join(layers))
def build():
 if V.exists():shutil.rmtree(V)
 shutil.copytree(BASE/'vetores',V)
 for w in W:
  for c in 'ilbdpqnhmzftuwjk':save('redonda',c,w,low(c,w),'Contorno analitico R13; transicoes e terminais proporcionais')
  for c in IC:save('italico',c,w,ital(c,w),'Esqueleto italico especifico R13; contorno profissional pendente')
  print('peso',w,flush=True)
 records=list(csv.DictReader((BASE/'INVENTARIO-R12.csv').open()))
 for r in records:
  st,c,w=r['estilo'],r['glifo'],int(r['peso']);dec=ud.normalize('NFD',c)
  if st not in ('redonda','italico') or len(c)!=1 or len(dec)<2 or (st,dec[0],w) not in modified:continue
  if dec[0]=='i' and any(ud.combining(k)>=230 and k!='\u031b' for k in dec[1:]):continue
  if all(dest(st,k,w).exists() and k in D.rep.M for k in dec[1:]):save(st,c,w,composite(st,c,w),'Componente base R13 atualizado; ancoragem candidata')
 old=C.dest;C.dest=dest
 for w in W:
  for c in set(C.SUP)|set(C.SUBS)|set(C.FRACTIONS):
   if dest('italico',c,w).exists() and any(d in IC for d in ud.normalize('NFKD',c)):
    s,state=C.ext(c,w,'italico');save('italico',c,w,s,'Componente de numeral R13 atualizado; '+state)
 C.dest=old
 for r in records:
  key=(r['estilo'],r['glifo'],int(r['peso']))
  if key in modified:r['estado']=modified[key];r['proveniencia']='R12 + refinamento seletivo R13'
 writecsv(ROOT/'INVENTARIO-R13.csv',records);writecsv(ROOT/'ALTERACOES-R13.csv',changes);shutil.copy2(BASE/'COBERTURA-R12.csv',ROOT/'COBERTURA-REFERENCIA-R12.csv');print('alteradas',len(changes),flush=True)
if not a.proofs_only:build()
# Proofs: R10 is the original calibrated image; R12 and R13 use their actual vector files.
@functools.lru_cache(None)
def r10(c,w):
 if c.islower():
  m=D.ref(c,w);im=Image.new('RGBA',m.size,INK);im.putalpha(m);buf=io.BytesIO();im.save(buf,format='PNG');top=-m.height+D.DESC.get(c,0);return f'<image xlink:href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" x="0" y="{top}" width="{m.width}" height="{m.height}"/>',(0,top,m.width,top+m.height)
 s=D.normalize((D.R10/'construcao-capitais-numerais'/str(w)/f'U+{ord(c):04X}.svg').read_text(),-700);return D.inner(s),D.bounds(s)
def gp(st,c,w,x,y,k,center=False,ver='R13'):
 if ver=='R10':b,bb=r10(c,w)
 else:s=src(st,c,w,ver);b=D.inner(s);bb=box(st,c,w,ver)
 x0,_,x1,_=bb;adv=(x1-x0)*k;xx=x-x0*k-(adv/2 if center else 0)
 return f'<g transform="translate({xx:.4f} {y:.4f}) scale({k:.6f})">{b}</g>',adv
ROUND=set('aocdegpqbsOQCGD0');STRAIGHT=set('nhmuilkHIMN');OPEN=set('rftjJLTFEPR');DIAG=set('vwxyzAVWXYZK')
def sb(c,w,st):
 if c in ROUND:l,r=23,23
 elif c in STRAIGHT:l,r=29,29
 elif c in OPEN:l,r=26,19
 elif c in DIAG:l,r=18,18
 elif c.isdigit():l,r=26,26
 else:l,r=25,25
 if c=='i':l=r=26
 if c=='l':l,r=28,20
 if c in 'nmh':l,r=26,26
 if c in 'bpdq':l,r=(28,22) if c in 'bp' else (22,28)
 if c in 'aer':l,r=(21,22) if c!='r' else (27,16)
 if c in 'fjt':l,r=18,21
 if c in '.,:;!?':l,r=18,20
 fac=1.08 if w<=200 else 1.0-.12*max(0,w-500)/400
 if st=='italico':fac*=.94
 return l*fac,r*fac
PAIR={'AV':-22,'VA':-22,'AW':-18,'WA':-18,'Ta':-18,'Te':-16,'To':-20,'Yo':-17,'Vo':-13,'Wa':-15,'ra':-12,'re':-10,'ro':-11,'rv':-10,'fa':-10,'fe':-8,'fl':-12,'fi':-12,'va':-9,'ve':-8,'vo':-9,'ya':-10,'yo':-9,'pa':-5,'pe':-5,'oa':-3,'ao':-3,'ll':-5,'il':-3,'li':-3,'ti':-5,'tt':-5,'zz':-5,'by':-4,'ty':-8,'ou':-3,'qu':-4,'do':-3,'di':-3,'de':-3}
@functools.lru_cache(None)
def profiles(c,w,st):
 m,x,y=D.raster(src(st,c,w));a=np.asarray(m)>128;v=a.any(axis=1);lo=np.argmax(a,axis=1)+x;hi=a.shape[1]-1-np.argmax(a[:,::-1],axis=1)+x;b=box(st,c,w);return int(round(y)),v,lo-b[0],hi-b[0],b[2]-b[0]
@functools.lru_cache(None)
def gap(c,n,w,st):
 g=sb(c,w,st)[1]+sb(n,w,st)[0]+PAIR.get(c+n,0)*(1 if w<=600 else .8)
 y,v,l,h,ww=profiles(c,w,st);Y,V,L,H,_=profiles(n,w,st);a=max(y,Y);b=min(y+len(v),Y+len(V));minimum=max(12,.12*T[W.index(w)])
 if b>a:
  i=slice(a-y,b-y);j=slice(a-Y,b-Y);ok=v[i]&V[j]
  if ok.any():g=max(g,float(np.max(h[i][ok]-ww-L[j][ok]+minimum)))
 return max(8,g)
def comp(p,s,w,st,x,y,k,ver='R13'):
 last=None
 for c in s:
  if c==' ':x+=500*k*(.40 if ver=='R13' else .39);last=None;continue
  if last is not None:x+=k*(gap(last,c,w,st) if ver=='R13' else 39)
  b,adv=gp(st,c,w,x,y,k,ver=ver);p.append(b);x+=adv;last=c
 return x

def base(w,h,num,title,sub):return [f'<rect width="{w}" height="{h}" fill="{BG}"/>',text(65,62,'a.rede / ESTUDO TIPOGRÁFICO / R13 / '+num,23,INK,True),text(65,132,title,56,INK,False,True),text(65,188,sub,24),line(65,220,w-65,220,width=2)]
def finish(p,w,h,name):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'+''.join(p)+'</svg>'; (P/(name+'.svg')).write_text(s);cairosvg.svg2png(bytestring=s.encode(),write_to=str(P/(name+'.png')));print(name,flush=True)
def compare():
 chars='ilbhdpqnmz';w=2380;rh=203;h=340+rh*len(chars)+65;p=base(w,h,'01','Precisão sem perder o gesto.','R10 / R12 / R13 — mesmas alturas de referência, três pesos selecionados.');left=145;step=244;k=.205
 for j,wt in enumerate([300,600,900]):
  mid=left+(3*j+1.5)*step;p.append(text(mid,265,N[W.index(wt)]+' '+str(wt),25,INK,True,anchor='middle'))
  for i,ver in enumerate(['R10','R12','R13']):p.append(text(left+(3*j+i+.5)*step,303,ver,21,INK if ver=='R13' else SUB,ver=='R13',anchor='middle'))
  if j:p.append(line(left+3*j*step,245,left+3*j*step,h-65))
 for i,c in enumerate(chars):
  y=340+rh*i+157;p.append(text(65,y-60,c,38,INK,True));p.extend([line(128,y-500*k,w-55,y-500*k,dash=True),line(128,y,w-55,y,dash=True)])
  for j,wt in enumerate([300,600,900]):
   for z,ver in enumerate(['R10','R12','R13']):p.append(gp('redonda',c,wt,left+(3*j+z+.5)*step,y,k,True,ver)[0])
 p.append(text(65,h-28,'R10: máscaras originais calibradas. R12 e R13: vetores reais. O desenho da marca permanece intacto.',22));finish(p,w,h,'01-comparacao-seletiva')
def detail():
 w,h=2200,1580;p=base(w,h,'02','O encontro e a linha.','Light 300 e Black 900 — hastes contínuas, curvas de transição e terminais controlados.')
 for i,(c,wt) in enumerate([('h',300),('b',300),('p',300),('m',900),('n',900),('z',900)]):
  col=i%3;row=i//3;x=75+col*715;y=305+row*625;p.append(text(x,y,c+' / '+N[W.index(wt)],25,INK,True));p.append(text(x+145,y+55,'R12',21,anchor='middle'));p.append(text(x+485,y+55,'R13',21,anchor='middle'))
  bb=box('redonda',c,wt);sc=min(.47,290/(bb[2]-bb[0]));by=y+468 if c!='p' else y+390
  for j,ver in enumerate(['R12','R13']):p.append(gp('redonda',c,wt,x+145+j*340,by,sc,True,ver)[0])
  p.append(line(x,y+527,x+660,y+527,dash=True))
 p.append(text(65,h-30,'Correções localizadas: evitar abaulamento na haste, não retificar o gesto da curva.',22));finish(p,w,h,'02-detalhes')
def grid(chars,st,name,num,title,sub):
 w=2200;rh=187;h=335+rh*len(chars)+70;p=base(w,h,num,title,sub);left=150;step=220;k=.182
 for j,wt in enumerate(W):
  x=left+(j+.5)*step;p.extend([text(x,265,N[j],23,INK,True,anchor='middle'),text(x,296,str(wt),21,anchor='middle')])
 for i,c in enumerate(chars):
  y=335+rh*i+143;p.append(text(65,y-50,c,31,INK,True));p.extend([line(128,y-500*k,w-55,y-500*k,dash=True),line(128,y,w-55,y,dash=True)])
  for j,wt in enumerate(W):p.append(gp(st,c,wt,left+(j+.5)*step,y,k,True)[0])
 p.append(text(65,h-30,'Referências de concepção; ainda não são fontes compiladas nem mestres homologados.',22));finish(p,w,h,name)
def rhythm():
 w,h=2200,2110;p=base(w,h,'06','O ritmo entre as letras.','R12: intervalo uniforme. R13: respiro por forma e aproximações de pares, em escala constante.');s='mais possibilidades para as pessoas';k=.09
 for i,wt in enumerate(W):
  y=280+i*197;p.append(text(65,y,N[i]+' '+str(wt),23,INK,True))
  for j,ver in enumerate(['R12','R13']):
   p.append(text(65,y+58+j*72,ver,20,INK if j else SUB,j==1));end=comp(p,s,wt,'redonda',180,y+65+j*72,k,ver);assert end<2150,(wt,end)
  p.append(line(65,y+160,2135,y+160,dash=True))
 p.append(text(65,h-36,'Prova comparativa de composição por glifos. Espaçamentos são candidatos, não kerning OpenType.',22));finish(p,w,h,'06-ritmo-nove-pesos')
def three_words():
 w,h=2200,1510;p=base(w,h,'07','Da letra isolada ao texto.','Três momentos do patrimônio — altura-x e escala iguais; sem ajuste de largura por versão.');samples=[('habilidade e fluidez',300),('conhecimento e autonomia',400),('mais possibilidades para as pessoas',600),('precisao e liberdade',900)]
 for i,(s,wt) in enumerate(samples):
  y=275+i*295;p.append(text(65,y,N[W.index(wt)]+' '+str(wt),25,INK,True))
  for j,ver in enumerate(['R10','R12','R13']):
   by=y+77+j*64;p.append(text(65,by-10,ver,21,INK if j==2 else SUB,j==2));comp(p,s,wt,'redonda',205,by,.10,ver)
  p.append(line(65,y+240,2135,y+240,dash=True))
 p.append(text(65,h-34,'A R13 mantém a identidade e qualifica a distribuição dos espaços brancos.',22));finish(p,w,h,'07-ritmo-r10-r12-r13')
def ital_compare():
 w,h=2200,1430;p=base(w,h,'08','O itálico ganha inteireza.','Capitais e numerais de desenho próprio; R12 e R13 em escala equivalente.');groups=['B C D E F H I J K L','O P T U V W X Y Z','0 1 4 8']
 for i,s in enumerate(groups):
  y=290+i*330;p.append(text(65,y,'Capitais' if i<2 else 'Numerais',25,INK,True))
  for j,ver in enumerate(['R12','R13']):
   by=y+138+j*125;p.append(text(65,by-55,ver,21,INK if j else SUB,j==1));comp(p,s,600,'italico',205,by,.135,ver)
  p.append(line(65,y+292,2135,y+292))
 p.append(text(65,h-40,'As 13 formas itálicas específicas da R12 permanecem preservadas; 23 completam o repertório básico.',22));finish(p,w,h,'08-italico-comparacao')
def pairs_proof():
 w,h=2200,1510;p=base(w,h,'09','Relações que dão legibilidade.','Pares difíceis, pesos centrais e fortes, redonda e itálico.');groups=['il I 1   g 9   O 0   u w','AV VA Ta To Wa Yo','ar re ro ra ti fi fl','habilidade brilho paralelo','A liberdade de criar 2026']
 for i,s in enumerate(groups):
  y=280+i*227;p.append(text(65,y,['Distinção','Diagonais e caixa alta','Encontros e terminais','Hastes e contraformas','Gesto do itálico'][i],24,INK,True))
  for j,wt in enumerate([400,600,900]):
   st='italico' if i==4 else 'redonda';x=65+j*720;p.append(text(x,y+44,N[W.index(wt)],20));comp(p,s,wt,st,x,y+145,.075 if i<3 else .058)
  p.append(line(65,y+186,2135,y+186,dash=True))
 p.append(text(65,h-40,'Ajustes ópticos iniciais; distinguir caracteres e verificar pares na futura fonte compilada.',22));finish(p,w,h,'09-pares')
def serif_proof():
 if not a.serif_zip:return
 with zipfile.ZipFile(a.serif_zip) as z:
  names=z.namelist();reg=z.read(next(n for n in names if n.endswith('/SourceSerif4-Regular.ttf')));bold=z.read(next(n for n in names if n.endswith('/SourceSerif4-SemiBold.ttf')))
 def serif_line(s,x,y,size,strong=False):
  font=ImageFont.truetype(io.BytesIO(bold if strong else reg),size);bb=font.getbbox(s);im=Image.new('RGBA',(max(1,bb[2]-bb[0]+12),max(1,bb[3]-bb[1]+12)),(0,0,0,0));ImageDraw.Draw(im).text((6-bb[0],6-bb[1]),s,font=font,fill=INK);b=io.BytesIO();im.save(b,format='PNG');return f'<image xlink:href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}" x="{x}" y="{y}" width="{im.width}" height="{im.height}"/>'
 w,h=2200,1440;p=base(w,h,'10','Duas vozes, uma mesma cultura.','Source Serif 4 autêntica do arquivo enviado + a.rede R13 em composições vetoriais.');p.append(text(65,280,'01 / Editorial',23,INK,True));p.append(serif_line('Conhecimento e autonomia',65,315,92,True));comp(p,'mais possibilidades para as pessoas',400,'redonda',70,505,.12);p.append(serif_line('Uma experiência de trabalho que valoriza a clareza, a liberdade e a colaboração.',65,540,41));p.append(serif_line('A tecnologia deve ampliar as possibilidades das pessoas, não limitar sua criação.',65,595,41));p.append(line(65,680,2135,680));p.append(text(65,740,'02 / Comunicação',23,INK,True));comp(p,'Mais possibilidades',600,'redonda',65,890,.19);p.append(serif_line('Para as pessoas, em todos os seus contextos.',65,930,65));p.append(line(65,1040,2135,1040));p.append(text(65,1100,'03 / Documento e interface',23,INK,True));comp(p,'Projetos e relacionamentos',500,'redonda',65,1200,.107);p.append(serif_line('Uma nova forma de trabalhar, aprender e compartilhar conhecimento.',65,1235,43));p.append(text(65,h-40,'Prova com Source Serif 4 real, renderizada localmente; nenhum arquivo de fonte é incorporado ao acervo.',22));finish(p,w,h,'10-source-serif-4')
def measure():
 rows=[];alerts=[]
 for c in 'ilbdpqnhmzftuwjk':
  prev=0
  for w in W:
   out={}
   for ver in ['R12','R13']:
    m,_,_=D.raster(src('redonda',c,w,ver));a=np.asarray(m)/255.;mask=a>.5;out[ver]=(float(a.sum()),ndi.label(mask)[1],ndi.label(ndi.binary_fill_holes(mask)&~mask)[1])
   m0,k0,h0=out['R12'];m,k,h=out['R13'];expected=2 if c in 'ij' else 1;holes=1 if c in 'bdpq' else 0;ok=(m>prev and k==expected and h==holes);prev=m
   row=dict(glifo=c,peso=w,tinta_R12=round(m0,1),tinta_R13=round(m,1),variacao_pct=round((m/m0-1)*100,1),componentes_R12=k0,componentes_R13=k,contraformas_R12=h0,contraformas_R13=h,triagem='ok' if ok else 'rever');rows.append(row)
   if not ok:alerts.append(row)
 writecsv(ROOT/'MEDICOES-R13.csv',rows)
 metrics=[]
 for st in ['redonda','italico']:
  for w in W:
   for c in string.ascii_letters+string.digits:
    x,_,X,_=box(st,c,w);l,r=sb(c,w,st);metrics.append(dict(estilo=st,peso=w,glifo=c,largura=round(X-x,2),lateral_esquerda_proposta=round(l,2),lateral_direita_proposta=round(r,2),avanco_proposto=round(X-x+l+r,2)))
 writecsv(ROOT/'ESPACAMENTO-CANDIDATO.csv',metrics)
 pairs=[]
 for st in ['redonda','italico']:
  for w in W:
   for pair in PAIR:
    c,n=pair;g=gap(c,n,w,st);pairs.append(dict(estilo=st,peso=w,par=pair,intervalo_proposto=round(g,2),ajuste=round(g-sb(c,w,st)[1]-sb(n,w,st)[0],2)))
 writecsv(ROOT/'PARES-CANDIDATOS.csv',pairs)
 print('triagem',len(rows),len(alerts),alerts[:10],flush=True)
 # At 1x raster resolution isolated one-pixel voids may be sampling artifacts.
 # Count holes larger than 4 pixels and record discarded pixels separately.
 italrows=[];italalerts=[]
 for c in IC:
  prev=0
  for w in W:
   m,_,_=D.raster(src('italico',c,w));a=np.asarray(m)/255.;mask=a>.5;components=ndi.label(mask)[1];labs,_=ndi.label(ndi.binary_fill_holes(mask)&~mask);sizes=np.bincount(labs.ravel())[1:];holes=int((sizes>4).sum());tiny=int((sizes<=4).sum());expected=2 if c in 'B8' else 1 if c in 'DOP04' else 0;mass=float(a.sum());ok=components==1 and holes==expected and mass>prev;prev=mass
   row=dict(glifo=c,peso=w,componentes=components,contraformas=holes,esperadas=expected,vazios_ate_4px=tiny,tinta=round(mass,1),triagem='ok' if ok else 'rever');italrows.append(row)
   if not ok:italalerts.append(row)
 writecsv(ROOT/'MEDICOES-ITALICO-R13.csv',italrows)
 print('triagem italico',len(italrows),len(italalerts),italalerts[:10],flush=True)

 orig={str(p.relative_to(BASE/'vetores')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (BASE/'vetores').rglob('*.svg')};now={str(p.relative_to(V)):hashlib.sha256(p.read_bytes()).hexdigest() for p in V.rglob('*.svg')};diff=sorted(k for k in orig if orig[k]!=now.get(k));anchors=[str(dest('redonda',c,w).relative_to(V)) for c in 'aerAR' for w in W];assert all(orig[k]==now[k] for k in anchors);assert set(orig)==set(now)
 check=dict(total_referencias=len(now),alteradas=len(diff),preservadas=len(now)-len(diff),ancoras_redondas_intactas=len(anchors),triagem_amostras=len(rows),alertas_geometria=len(alerts),amostras_italico=len(italrows),alertas_italico=len(italalerts),nota='Triagem raster de componentes e massa; nao certifica contornos, interpolacao, kerning ou legibilidade.')
 (ROOT/'VERIFICACAO-R13.json').write_text(json.dumps(check,ensure_ascii=False,indent=2));print(check,flush=True)
measure();compare();detail();grid('ilbhdpqnmz','redonda','03-nove-pesos','03','A escala preserva a natureza.','Dez letras refinadas nos nove pesos — sem reabrir as formas acolhidas.');grid('ftuwjk','redonda','03b-outros-encontros','03b','O mesmo cuidado nas outras hastes.','Seis letras com hastes e barras mais precisas, mantendo as curvas.');grid(string.ascii_uppercase[:13],'italico','04-italico-a-m','04','Capitais do itálico / A–M.','Direção R12 preservada, construções restantes completadas.');grid(string.ascii_uppercase[13:],'italico','05-italico-n-z','05','Capitais do itálico / N–Z.','Gesto e continuidade em todos os pesos.');grid(string.digits,'italico','05b-italico-numerais','05b','Os numerais do itálico.','Dez cifras; relações próprias com a redonda.');rhythm();three_words();ital_compare();pairs_proof();serif_proof()
