"""Adds glow, logo and text to renders. Usage: python3 compose.py posts.json RENDER_DIR OUT_DIR"""
import sys,json,os,base64,html
import numpy as np
from PIL import Image,ImageFilter
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__)); posts,rd,od=json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3]; os.makedirs(od,exist_ok=True)
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
def grade(p):
    a=np.asarray(Image.open(p).convert('RGB').resize((1080,1350),Image.LANCZOS)).astype(float)
    k=np.clip((a.max(2,keepdims=True)-150)/105,0,1); hi=Image.fromarray((a*k).astype('uint8'))
    for r,w in((8,.12),(30,.14),(80,.16)): a=a+np.asarray(hi.filter(ImageFilter.GaussianBlur(r))).astype(float)*w
    y,x=np.mgrid[0:1350,0:1080]; v=1-.35*np.clip(((x-540)/760)**2+((y-675)/950)**2,0,1); a*=v[...,None]
    a+=np.random.default_rng(1).normal(0,1.6,a.shape[:2])[...,None]
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save('/tmp/bg.png'); return b64('/tmp/bg.png')
CSS="""@font-face{font-family:Ar;src:url(data:font/woff2;base64,%s);font-weight:100 900;font-stretch:62%% 125%%}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;position:relative;font-family:Ar;color:#fff;background-size:cover;overflow:hidden}
.shade{position:absolute;inset:0}.A .shade{background:linear-gradient(#050506f0 0,#050506d8 36%%,#05050600 55%%)}.B .shade{background:linear-gradient(#050506f0 0,#050506b0 9%%,#05050600 18%%,#05050600 52%%,#050506e0 66%%,#050506f2)}
.brand{position:absolute;top:60px;display:flex;align-items:center;gap:22px;font-weight:750;font-stretch:125%%;font-size:32px;letter-spacing:.2em}.brand img{height:76px}
.t{position:absolute;display:flex;flex-direction:column}.brand{left:72px}.A .t{left:72px;top:180px;align-items:flex-start}
.B .t{left:60px;right:60px;bottom:72px;align-items:center;text-align:center}
.l{font-weight:880;font-stretch:125%%;line-height:1.02;letter-spacing:-.015em;white-space:nowrap}.o{color:#fc6f03}
.by{margin-top:30px;font-weight:750;font-stretch:125%%;font-size:32px;letter-spacing:.12em}.ti{margin-top:8px;font-size:28px;font-weight:450;font-stretch:110%%;color:#d2d2d6}
.btn{margin-top:36px;border:2px solid #fc6f03;border-radius:99px;padding:17px 34px;font-weight:700;font-stretch:120%%;font-size:25px;letter-spacing:.09em;background:#120a05e6}"""%b64(H+'/assets/archivo.woff2')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport=dict(width=1080,height=1350))
    for q in posts:
        e=html.escape; by=f'<div class=by>{e(q["name"])}</div><div class=ti>{e(q["title"])}</div>' if q.get('name') else ''
        ls=''.join(f'<div class="l {c}">{e(x)}</div>' for c,k in(('w','white'),('o','brand')) for x in q[k].split('\n'))
        pg.set_content(f'<style>{CSS}</style><body class={q["layout"]} style="background-image:url(data:image/png;base64,{grade(rd+"/"+q["id"]+".png")})"><div class=shade></div><div class=brand><img src="data:image/png;base64,{b64(H+"/assets/logo.png")}"></div><div class=t><div class=h>{ls}</div>{by}<div class=btn>{e(q["button"])}</div></div>')
        pg.evaluate("""async()=>{await document.fonts.ready;const L=[...document.querySelectorAll('.l')];let s=document.body.className=='B'?92:132;const f=()=>L.forEach(l=>l.style.fontSize=s+'px');f();
          const W=()=>Math.max(...L.map(l=>{const r=document.createRange();r.selectNodeContents(l);return r.getBoundingClientRect().width}));while(W()>936&&s>40){s-=2;f()}}""")
        pg.wait_for_timeout(150); pg.screenshot(path='/tmp/f.png'); Image.open('/tmp/f.png').convert('RGB').save(f'{od}/{q["id"]}.jpg',quality=93,subsampling=0)
        print(q['id'],pg.evaluate("[...document.querySelectorAll('.t,.l')].map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom),getComputedStyle(e).fontSize]})"))
