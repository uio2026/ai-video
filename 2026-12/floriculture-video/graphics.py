"""Typesetting, title art and botanical motion graphics at 1080p."""
import os, math, functools
from pathlib import Path

import numpy as np
from PIL import Image, ImageFont, ImageDraw, ImageFilter, ImageOps
from fontTools.ttLib import TTFont
from shots import T, cues

W,H = 1920,1080
GOLD = '#f6ce87'
WHITE = '#fffaeb'
JADE = '#a1d8bb'
fonts = dict(roman='GARA.TTF', it='GARAIT.TTF', cn='msyh.ttc', song='simsun.ttc',
             en='seguisb.ttf', bold='GARABD.TTF')
used = {k:set() for k in fonts}


@functools.lru_cache(None)
def font(name,size):
    f = os.getenv('FLOWER_'+name.upper(),fonts[name])
    return ImageFont.truetype(f,size)


def check_fonts():
    for k,chars in used.items():
        face = TTFont(font(k,32).path,fontNumber=0)
        missing = chars-set(map(chr,face.getBestCmap()))
        assert not missing,(k,missing)
        face.close()


def write(im,x,y,text,face='roman',sz=52,color=WHITE,anchor='mm',width=None,spacing=0):
    used[face].update(text)
    f=font(face,sz)
    while width and f.getlength(text)+spacing*(len(text)-1)>width:
        sz-=1
        f=font(face,sz)
    d=ImageDraw.Draw(im)
    if spacing:
        if anchor=='mm':
            x -= sum(f.getlength(c)+spacing for c in text)/2-spacing/2
        for c in text:
            d.text((x,y),c,font=f,fill=color,anchor='lm')
            x+=f.getlength(c)+spacing
    else:
        left,top,right,bottom=d.textbbox((x,y),text,font=f,anchor=anchor)
        assert left>=0 and top>=0 and right<=im.width and bottom<=im.height,(text,left,top,right,bottom)
        d.text((x,y),text,font=f,fill=color,anchor=anchor)


def load(n):
    path = next(Path('assets').glob(str(n)+'.*'))
    return Image.open(path).convert('RGB')


def scaled(im,height):
    return im.resize((round(im.width*height/im.height),height),Image.Resampling.LANCZOS)


def ground(w=W,h=H):
    y,x = np.mgrid[0:h,0:w].astype('f')
    light = np.exp(-((x/w-.63)**2+(y/h-.37)**2)*3.9)
    col = np.array([6,22,23])+light[:,:,None]*np.array([18,32,23])
    col += np.random.default_rng(400).normal(0,1.4,(h,w,1))
    return Image.fromarray(col.astype('uint8'))


def compose(im,painting,x,y,height):
    art = scaled(painting,height)
    x -= art.width//2
    y -= art.height//2
    mask = Image.new('L',im.size)
    ImageDraw.Draw(mask).rectangle((x,y+8,x+art.width,y+height+8),175)
    im.paste((1,8,8),(0,0,*im.size),mask.filter(ImageFilter.GaussianBlur(25)))
    im.paste(art,(x,y))


def title_art(portrait=False):
    w,h = (1080,1920) if portrait else (1920,1080)
    im=ground(w,h)
    # let the bouquet emerge from shadow
    art=load('boss')
    if portrait:
        art=scaled(art,1590)
        im.paste(art,(0,-28))
        fade=np.clip((np.arange(h)-925)/475,0,1)
        fade=fade**2*(3-2*fade)
        mask=np.tile((fade*255).astype('uint8')[:,None],(1,w))
    else:
        art=scaled(art,1770)
        im.paste(art,(776,-56))
        fade=np.clip((1280-np.arange(w))/495,0,1)
        mask=np.tile((255*fade**2*(3-2*fade)).astype('uint8'),(h,1))
    return Image.composite(ground(w,h),im,Image.fromarray(mask))


def title_letters(im,portrait=False):
    x,y = (540,1518) if portrait else (475,522)
    write(im,x,y-226,'花历','song',76,GOLD,spacing=18)
    write(im,x,y-64,'The Flower','roman',162,WHITE,width=828)
    write(im,x,y+76,'Calendar','it',176,WHITE,width=810)
    write(im,x,y+224,'FLORICULTURE & FLORAL CULTURE','en',29,GOLD,spacing=4)
    write(im,x,y+281,'花卉栽培与花文化','cn',31,'#f3dfbf',spacing=9)


def covers():
    for flag in [False,True]:
        im=title_art(flag)
        title_letters(im,flag)
        Path('out').mkdir(exist_ok=True)
        im.save('out/cover'+('-vertical' if flag else '')+'.jpg',quality=96,subsampling=0)


def base(n):
    if n=='title':return title_art()
    if n=='paper':return ground()
    if n in ('intact','section'):
        a=load('bulb')
        w,h=a.size
        a=a.crop((0,0,w//2,h) if n=='intact' else (w//2,0,w,h))
        a=scaled(a,832)
        im=Image.new('RGB',(W,H),a.getpixel((0,0)))
        im.paste(a,(W//2-a.width//2 if n=='intact' else 900,40))
        return im
    if n in ('museum','silkpage','wishpage'):
        im=ground()
        compose(im,load('boss' if n=='museum' else '70535'),1355,482,867)
        return im
    return load(n)


def shadow(im,blur=4):
    m=im.getchannel('A')
    layer=Image.new('RGBA',im.size,(0,0,0,0))
    layer.putalpha(m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(blur)))
    layer.alpha_composite(im)
    return layer


@functools.lru_cache(16)
def sub(i):
    im=Image.new('RGBA',(W,160))
    if i>=0:
        _,_,en,cn=cues[i]
        write(im,960,39,en,'en',36,WHITE,width=1638)
        write(im,960,94,cn,'cn',32,'#ffdb99',width=1638)
        im=shadow(im,3)
    return im


def ramp(f):
    f=max(0,min(1,f))
    return f*f*(3-2*f)


def stage(t,a,b):
    return ramp((t-a)/(b-a))


def twig(im,t):
    """Grow two axillary shoots after the tip is removed."""
    d=ImageDraw.Draw(im)
    def line(p,q,w,c):
        d.line((p,q),fill=c,width=w)
    def leaf(x,y,vx,vy,s):
        # lobed margins, central vein and lateral veins
        def pt(u,v=0):
            return (x+(u*vx-v*vy)*s,y+(u*vy+v*vx)*s)
        for sign,col in [(-1,'#94bf76'),(1,'#589564')]:
            side=[(0,0),(.20,.025),(.29,.17),(.45,.24),(.43,.11),(.59,.225),(.71,.2),(.62,.084),(.8,.138),(.95,.065),(1,0)]
            d.polygon([pt(u,v*sign) for u,v in side],col)
            for u in [.27,.46,.63]:
                line(pt(u),pt(u+.15,.13*sign),2,'#a2c880')
        line(pt(0),pt(.94),3,'#c8d792')
    for y,b,c in [(766,232,'#87523c'),(742,252,'#c67b52'),(720,256,'#e5a26a')]:
        d.polygon([(1300-b/2,y),(1300+b/2,y),(1386,895),(1214,895)],c)
    d.rectangle((1170,722,1430,765),'#d6895f')
    d.ellipse((1170,689,1430,746),'#edb88a')
    d.ellipse((1183,698,1417,736),'#422c22')
    line((1300,717),(1300,374),13,'#94b269')
    for j,(y,k) in enumerate([(676,-1),(604,1),(537,-1),(453,1)]):
        leaf(1300,y,182*k,-63,1.)
        s=stage(t,3.55+j*.22,6.33+j*.20)
        if s:
            x2,y2=1300+k*(220-j*24)*s,y-(244+j*9)*s
            line((1300,y),(x2,y2),9,'#8bb667')
            leaf(x2,y2,90*k,-91,s)
            leaf(x2,y2,-58*k,-95,s)
            leaf((x2+1300)/2,(y2+y)/2,126*k,-30,s)
    drop=stage(t,3,3.75)
    if drop<1:
        x,y=1300+310*drop,374-105*math.sin(math.pi*drop)-180*drop
        line((x,y),(x,y-147),11,'#a4c67b')
        leaf(x,y-20,-140,-76,1.)
        leaf(x,y-86,98,-91,1.)
        leaf(x,y-128,-61,-109,1.)
    if 1.75<t<3.65:
        d.line((1184,374,1416,374),fill='#fcd888',width=4)
        d.ellipse((1288,362,1312,386),'#ffbd67')
    write(im,510,386,'Pinching','it',110)
    write(im,510,492,'摘心','song',56,GOLD,spacing=16)
    write(im,510,607,'Rooted cutting' if t<3.6 else 'Side shoots','roman',48,JADE)
    write(im,510,669,'已生根的扦插苗' if t<3.6 else '侧枝生长','cn',31,JADE)


def dial(im,lit,t):
    cx,cy,r=438,473,220
    d=ImageDraw.Draw(im)
    d.ellipse((cx-310,cy-310,cx+310,cy+310),'#0c2529')
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline='#557385',width=30)
    d.arc((cx-r,cy-r,cx+r,cy+r),16,164,'#ffcd74',width=30)
    if lit:
        a=24*ramp(t/1.08)
        d.arc((cx-r,cy-r,cx+r,cy+r),270-a,270+a,GOLD,width=30)
    for i in range(24):
        theta=math.pi*i/12
        def p(rad):return cx+rad*math.sin(theta),cy-rad*math.cos(theta)
        d.line((p(r+7),p(r+19 if i%6==0 else r+12)),fill='#dad9ba',width=2)
    a=math.pi*2*ramp(t/4.3)-math.pi*.5
    x,y=cx+(r-15)*math.sin(a),cy-(r-15)*math.cos(a)
    d.ellipse((x-10,y-10,x+10,y+10),WHITE)
    write(im,cx,211,'Midnight  ·  午夜','cn',23)
    write(im,cx,732,'Noon  ·  正午','cn',23)
    write(im,cx,435,'Night break' if lit else 'Long night','it',60)
    write(im,cx,513,'夜间补光' if lit else '连续长夜','cn',33,GOLD)


def overlay(t):
    for a,b,k in events:
        if a<=t<b:
            local=t-a
            v=round(local*24) if k in ['pinch','break','blackout','cool','wish'] else 0
            return plate(k,v),min(ramp(local/.48),ramp((b-t)/.45))
    return plate('',0),0


events=[
 (T['whole']+.04,T['winter']-.4,'whole'),
 (T['winter']+3.05,T['market']-.37,'title'),
 (T['scales'],T['calendar']-.5,'scales'),
 (T['calendar'],T['cold']+3.47,'cool'),
 (T['pinch']-.12,T['dark']-.33,'pinch'),
 (T['interrupt']-.1,T['cloth']-.23,'break'),
 (T['cloth']-.18,T['cloth']+5.13,'blackout'),
 (T['silk'],T['magnolia']-.32,'silk'),
 (T['magnolia']+.07,T['crab']-.44,'jade'),
 (T['crab'],T['peony']-.44,'hall'),
 (T['peony'],T['wish']-.35,'peony'),
 (T['wish'],T['bridge']-.36,'wish'),
 (T['credit']+.04,T['end']-.55,'credit')]


@functools.lru_cache(4)
def plate(k,v):
    im=Image.new('RGBA',(W,H))
    t=v/24
    def label(x,y,txt,sz,face='roman',col=WHITE):
        write(im,x,y,txt,face,sz,col)
    if k=='title': title_letters(im)
    if k=='whole':
        label(559,289,'1621',48,'roman',GOLD)
        label(559,427,'Bouquet of Flowers',87,'it')
        label(559,512,'in a Glass Vase',87,'it')
        label(559,630,'玻璃瓶中的花束',40,'song',GOLD)
        label(559,754,'Ambrosius Bosschaert',45)
    if k=='scales':
        label(526,386,'Fleshy scales',88,'it')
        label(526,490,'肉质鳞片',45,'song',GOLD)
        label(526,620,'Food reserves   ·   储存养分',34,'cn',JADE)
        ImageDraw.Draw(im).line([(750,446),(955,446),(1088,513)],GOLD,3)
        ImageDraw.Draw(im).ellipse((1078,503,1098,523),'#984c2b',GOLD,3)
    if k=='cool':
        label(960,266,'Cooling   ·   低温处理',44,'cn')
        label(960,384,'14 weeks',111,'it',GOLD)
        d=ImageDraw.Draw(im)
        for i in range(14):
            x=308+i*94
            c=stage(t,(13-i)*.308+.45,(13-i)*.308+1.1)
            d.rectangle((x,523,x+81,611),outline='#9dbaaf',width=2)
            if c:d.rectangle((x,611-88*c,x+81,611),fill='#c1e6db')
            label(x+40,659,str(i+1),30,'en',WHITE)
        label(960,754,'One example   ·   不同品种所需时间各异',30,'cn',GOLD)
    if k=='pinch':twig(im,t)
    if k in ['break','blackout']:dial(im,k=='break',t)
    if k=='silk':
        label(530,321,'Qing dynasty',60,'roman',GOLD)
        label(530,461,'Silk embroidery',92,'it')
        label(530,576,'清代丝绣',48,'song',GOLD)
    if k in ['jade','hall','peony']:
        ch,en={'jade':('玉兰   ·   玉','Magnolia   /   Jade'),'hall':('海棠   ·   堂','Crabapple   /   Hall'),
               'peony':('牡丹   ·   富贵','Peony   /   Wealth and honor')}[k]
        x=442 if k!='peony' else 1399
        label(x,347,ch,78,'song',GOLD)
        label(x,445,en,51,'it')
        return shadow(im)
    if k=='wish':
        for i,c in enumerate('玉堂富贵'):
            if t>.25+i*.39: label(306+i*148,420,c,126,'song',GOLD)
        if t>2.05: label(525,580,'A wish for prosperity',66,'it')
    if k=='credit':
        label(478,340,'The Flower Calendar',86,'it')
        label(478,455,'花历',51,'song',GOLD)
        label(478,592,'A film by Uio & Codex',51)
        label(478,680,'Thank you for watching',39,'it',GOLD)
        label(478,749,'感谢观看',29,'cn',GOLD)
        label(478,841,'Salamander Grand Piano V3  ·  Alexander Holm',26,'en')
        label(478,884,'Adapted samples  ·  CC BY 3.0',24,'en',JADE)
        label(960,1009,'The appearance of U.S. Department of War (DoW) visual information does not imply or constitute DoW endorsement.',24,'en')
    return im
