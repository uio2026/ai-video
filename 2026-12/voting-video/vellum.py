"""A page of vellum, ink and paint on it, and gold leaf that answers to the candle."""
import cv2
from cues import *
from gpu import GPU
INK, RED, BLUE, GREEN, OCHRE, BROWN, WHITE, PINK, GREY, ORANGE, SKIN = '2a1710', 'b2301d', '2c4d93', '4d7d4c', 'cf9440', '7d4b2a', 'f6eeda', 'd98f7c', '8d8678', 'cf6a26', 'eac3a0'
def S(pts, close=True, k=.5):
    """A smooth curve through the points."""
    p = [tuple(map(float, q)) for q in pts]; n = len(p); o = skia.Path(); o.moveTo(*p[0]); g = lambda i: p[i % n] if close else p[min(max(i, 0), n - 1)]
    for i in range(n if close else n - 1): a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o.cubicTo(b[0] + (c[0] - a[0]) * k / 3, b[1] + (c[1] - a[1]) * k / 3, c[0] - (d[0] - b[0]) * k / 3, c[1] - (d[1] - b[1]) * k / 3, *c)
    if close: o.close()
    return o
def Z(pts, close=True): o = skia.Path(); o.moveTo(*map(float, pts[0])); [o.lineTo(*map(float, q)) for q in pts[1:]]; close and o.close(); return o
def oval(x, y, a, b=None): b = b or a; o = skia.Path(); o.addOval(skia.Rect.MakeLTRB(x - a, y - b, x + a, y + b)); return o
def box(x, y, w, h, r=0): o = skia.Path(); o.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return o
class Pen:
    """Draws paint on one sheet and gold on another; both move together."""
    def __init__(s, c, g): s.c, s.g, s.lw = c, g, 4.
    def begin(s, w, h, cam=(0, 0, 1.)):
        s.cam = cam
        for c in (s.c, s.g): c.restoreToCount(1); c.resetMatrix(); c.clear(0); k = w / 1920; c.scale(k, k); c.translate(960, 540); c.scale(cam[2], cam[2]); c.translate(-960 - cam[0], -540 - cam[1])
    def push(s, x=0, y=0, k=1., r=0., kx=1.): [(c.save(), c.translate(x, y), c.rotate(math.degrees(r)), c.scale(k * kx, k)) for c in (s.c, s.g)]
    def pop(s): [c.restore() for c in (s.c, s.g)]
    def clip(s, path): [(c.save(), c.clipPath(path, skia.ClipOp.kIntersect, True)) for c in (s.c, s.g)]
    def paint(s, col, a=1., w=0., blur=0., cap=True):
        p = skia.Paint(AntiAlias=True, Color=hexc(col, a))
        if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p
    def hide(s, path): p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kClear); s.g.drawPath(path, p)      # paint laid over gold
    def fill(s, path, col, a=1., blur=0.): s.hide(path) if a > .9 and not blur else None; s.c.drawPath(path, s.paint(col, a, 0, blur))
    def line(s, path, col=INK, w=None, a=1.): path = path if isinstance(path, skia.Path) else S(path, False) if len(path) > 2 else Z(path, False); s.c.drawPath(path, s.paint(col, a, w or s.lw))
    def shape(s, path, col, w=None, a=1.): s.fill(path, col, a); s.line(path, INK, w)
    def gold(s, path, w=None, edge=True): s.g.drawPath(path, s.paint('ffffff')); edge and s.line(path, INK, w or 3.)
    def goldline(s, path, w): path = path if isinstance(path, skia.Path) else S(path, False); s.g.drawPath(path, s.paint('ffffff', 1., w))
    def hatch(s, path, col=INK, step=9., ang=.7, a=.35, w=2.):
        """Shading with parallel strokes, kept inside a shape."""
        b = path.getBounds(); s.c.save(); s.c.clipPath(path, skia.ClipOp.kIntersect, True); L = b.width() + b.height(); p = s.paint(col, a, w); d = -L
        while d < L: x = b.centerX() + d * math.cos(ang); y = b.centerY() + d * math.sin(ang); s.c.drawLine(x - L * math.sin(ang), y + L * math.cos(ang), x + L * math.sin(ang), y - L * math.cos(ang), p); d += step
        s.c.restore()
    def text(s, tx, x, y, size, col=INK, f='GrenzeGotisch', wt=600, align=.5, track=0., a=1.): text(s.c, tx, x, y, font(f, size, wt), hexc(col, a), align, track=track)
    def goldtext(s, tx, x, y, size, f='GrenzeGotisch', wt=800, align=.5, track=0., edge=3.):
        fo = font(f, size, wt); text(s.g, tx, x, y, fo, hexc('ffffff'), align, track=track); g = fo.textToGlyphs(tx); ws = fo.getWidths(g); x0 = x - (sum(ws) + track * (len(ws) - 1)) * align
        for a_, b in zip(g, ws): q = fo.getPath(a_); q and q.offset(x0, y); q and s.line(q, INK, edge); x0 += b + track
PAGE = """#version 430
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D ink; layout(binding=1) uniform sampler2D leaf; uniform vec2 res; uniform vec3 cam; uniform float t,dusk; uniform vec2 candle;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
void main(){ vec2 u=vec2(uv.x,1.-uv.y); vec2 s=u*vec2(1920.,1920.*res.y/res.x); vec2 c0=vec2(960.,960.*res.y/res.x); vec2 p=(s-c0)/cam.z+c0+cam.xy;
 float m=fbm(p/330.+3.),f=fbm(p/62.),v=vn(p/2.4); vec3 pg=mix(vec3(.905,.815,.620),vec3(.955,.890,.735),smoothstep(.25,.75,m)); pg*=.955+.07*f; pg*=.985+.03*v; float vein=smoothstep(.035,.0,abs(fbm(p/210.+40.)-.5)); pg*=1.-.035*vein; float hair=step(.9965,h(floor(p/3.)))*step(.45,fbm(p/240.+9.)); pg*=1.-.16*hair; vec2 e=min(p-vec2(-60.,-60.),vec2(1980.,1920.*res.y/res.x+60.)-p); float ed=min(e.x,e.y); pg*=mix(vec3(.72,.60,.44),vec3(1.),smoothstep(-30.,190.,ed+90.*(m-.5)));
 vec2 cv=(s-c0)/960.; float bend=1.-.10*cv.x*cv.x; vec4 k=textureLod(ink,u,0.); vec3 kc=k.a>.001?k.rgb/k.a:vec3(0); kc=pow(kc,vec3(2.2)); float soft=textureLod(ink,u,2.2).a; float pool=clamp(k.a-soft,0.,1.); float dry=.90+.20*vn(p/3.1)*.6+.10*(fbm(p/17.)-.5); kc=kc*(1.-.45*pool)*(.90+.18*fbm(p/28.)); vec3 col=mix(pow(pg,vec3(2.2)),kc,clamp(k.a*dry*1.06,0.,1.));
 vec2 L2=(candle-s)/900.; vec3 L=normalize(vec3(L2,.55)); float fl=1.+.045*sin(t*9.1)*sin(t*5.3)+.03*sin(t*17.); float d=length(L2); float lit=(.52+.62*exp(-d*d*.42)+.05*exp(-d*d*4.))*bend*fl; vec3 warm=mix(vec3(1.03,1.,.93),vec3(1.06,.80,.55),dusk); col*=lit*warm;
 float g=textureLod(leaf,u,0.).r; if(g>.01){ vec2 q=1./vec2(textureSize(leaf,0)); float r1=2.; vec2 gr=vec2(0); for(int i=0;i<3;i++){ float r=float(1<<i)*1.6; float w=1.2/(1.+float(i)); gr+=w*vec2(textureLod(leaf,u+vec2(r,0)*q,float(i)).r-textureLod(leaf,u-vec2(r,0)*q,float(i)).r,textureLod(leaf,u+vec2(0,r)*q,float(i)).r-textureLod(leaf,u-vec2(0,r)*q,float(i)).r); }
  vec2 dent=vec2(fbm(p/23.)-fbm(p/23.+vec2(.12,0)),fbm(p/23.)-fbm(p/23.+vec2(0,.12)))*1.1+(vec2(vn(p/5.),vn(p/5.+7.))-.5)*.07; vec3 n=normalize(vec3(-gr*.75+dent,1.)); vec3 V=vec3(-(s-c0)/2600.,1.); vec3 H=normalize(L+normalize(V)); float nh=max(dot(n,H),0.); float sp=pow(nh,26.)*1.5+pow(nh,170.)*3.2; vec3 rf=reflect(-normalize(V),n); float sky=smoothstep(-.35,.8,rf.y*-.7+rf.x*-.5+.1); vec3 G=vec3(1.,.70,.24); vec3 gc=G*(.17+.50*sky+sp*fl)*warm; float worn=smoothstep(.70,.82,fbm(p/19.+60.)); gc=mix(gc,vec3(.36,.07,.03)*lit,worn*.5); col=mix(col,gc,g); }
 o=vec4(col,1.); }"""
class Stage(GPU):
    def __init__(s, w, h):
        super().__init__(w, h); s.program('page', PAGE); s.a, s.sf = surface(w, h); s.ga, s.gs = surface(w, h); s.pen = Pen(s.sf.getCanvas(), s.gs.getCanvas()); s.ti = s.tex(w, h, 4, 'f1', True); s.tg = s.tex(w, h, 4, 'f1', True)
    def lay(s): s.sf.flushAndSubmit(); s.gs.flushAndSubmit(); s.ti.write(s.a); s.ti.build_mipmaps(); s.tg.write(s.ga); s.tg.build_mipmaps()
    def light(s, t, candle=None, dusk=0., fade=1.):
        c = candle or (960 + 760 * math.sin(t * .42 + 2.4), 240 + 170 * math.sin(t * .31)); s.shoot(lambda f, j: s.run('page', f, (s.ti, s.tg), res=(s.w, s.h), cam=s.pen.cam, t=t, dusk=dusk, candle=c), 1); return s.develop(round(t * FPS), focus=1., aper=0., vign=.42, bloom=.75, fade=fade, fadeC=(.03, .02, .012), grain=.006, expo=1.02, sat=1.05)
