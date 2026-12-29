"""Valeon 3D scenes. Usage: python3 scene.py OBJECT LAYOUT(A|B) OUT.png [samples] [scale%] [seed]"""
import bpy, math, random, sys, os
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
ORANGE=(0.973,0.159,0.0009,1)   # #fc6f03, linear
def mat(name,base,metal=1,rough=.28,emit=None,strength=0,trans=0,ior=1.45,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=base; p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough; p.inputs['IOR'].default_value=ior
    p.inputs['Transmission Weight'].default_value=trans; p.inputs['Coat Weight'].default_value=coat
    if emit: p.inputs['Emission Color'].default_value=emit; p.inputs['Emission Strength'].default_value=strength
    return m
def finish(o,m,bevel=0,smooth=False):
    o.data.materials.clear(); o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=4; b.limit_method='ANGLE'
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
    return o
def box(loc,size,m,bevel=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object
    o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,m,bevel)
def cyl(loc,r,h,m,bevel=.02,rot=(0,0,0),v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=v); o=bpy.context.object
    finish(o,m,bevel)
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return o
def torus(loc,R,r,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=128,minor_segments=24)
    return finish(bpy.context.object,m,0,True)
def mesh(name,v,f,m,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.validate(); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); finish(o,m,0,smooth)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    return o
def lathe(profile,m,seg=128):
    """profile: list of (r,z), revolved about z"""
    v=[];f=[];n=len(profile)
    for i in range(seg):
        a=2*math.pi*i/seg
        v+=[(r*math.cos(a),r*math.sin(a),z) for r,z in profile]
    for i in range(seg):
        for j in range(n-1):
            k=(i+1)%seg; f.append((i*n+j,k*n+j,k*n+j+1,i*n+j+1))
    return mesh('lathe',v,f,m)
def tube(pts,r,m,closed=False):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6
    s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=closed
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def text(s,loc,size,m,ext=.03,rot=(math.pi/2,0,0)):
    c=bpy.data.curves.new('x','FONT'); c.body=s; c.size=size; c.extrude=ext; c.bevel_depth=.006
    c.align_x='CENTER'; c.align_y='CENTER'; c.font=bpy.data.fonts.load(HERE+'/assets/archivo-expanded.ttf',check_existing=True)
    o=bpy.data.objects.new('x',c); o.location=loc; o.rotation_euler=rot; bpy.context.collection.objects.link(o); c.materials.append(m); return o
def area(loc,target,size,power,col,sy=None):
    d=bpy.data.lights.new('a','AREA'); d.energy=power; d.color=col; d.size=size
    if sy: d.shape='RECTANGLE'; d.size_y=sy
    o=bpy.data.objects.new('a',d); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    bpy.context.collection.objects.link(o); o.visible_camera=False; return o

# ---------- objects: stand on z=0, centred on x/y, about 3 units tall ----------
def calendar(M):
    t=math.radians(-8)
    root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); before=set(bpy.data.objects)
    box((0,0,.14),(2.9,1.25,.28),M['dark'],.05)
    box((0,-.6,.14),(2.5,.06,.05),M['glow'],.01)
    p=[]
    p.append(box((0,.12,1.62),(2.75,.34,2.6),M['dark'],.09))
    p.append(box((0,-.08,2.13),(2.4,.12,1.12),M['mid'],.05))
    p.append(box((0,-.08,.97),(2.4,.12,1.12),M['mid'],.05))
    p.append(text('01',(0,-.16,1.55),1.75,M['glow'],.03))
    p.append(box((0,-.2,1.55),(2.42,.10,.035),M['black'],0))
    for s in(-1,1): p.append(cyl((s*1.22,-.12,1.55),.075,.16,M['orange'],.01,(0,math.pi/2,0)))
    for x in(-.75,.75): p.append(torus((x,.1,2.95),.2,.05,M['steel'],(0,math.pi/2,0)))
    piv=bpy.data.objects.new('piv',None); bpy.context.collection.objects.link(piv); piv.location=(0,0,.28)
    bpy.context.view_layer.update()
    for o in p: o.parent=piv; o.matrix_parent_inverse=piv.matrix_world.inverted()
    piv.rotation_euler=(t,0,0)
    for o in set(bpy.data.objects)-before:
        if o.parent is None: o.parent=root
    root.rotation_euler=(0,0,math.radians(-20))
def hourglass(M):
    for z in(.13,3.27):
        cyl((0,0,z),1.12,.26,M['dark'],.05); torus((0,0,z),1.12,.03,M['glow'])
    for z in(.32,3.08): cyl((0,0,z),.92,.14,M['steel'],.03)
    for i in range(3):
        a=math.radians(30+120*i); x,y=.97*math.cos(a),.97*math.sin(a)
        cyl((x,y,1.7),.06,2.9,M['steel'],0)
        for z in(.5,1.7,2.9): cyl((x,y,z),.1,.14,M['orange'],.02)
    def R(z):
        u=abs(z-1.7)/1.3; return .07+.73*math.sin(min(1,u)*math.pi/2)**1.5 if u<.8 else .07+.73*math.sin(.8*math.pi/2)**1.5+.03*(u-.8)
    zs=[.4+2.6*i/90 for i in range(91)]
    out=[(R(z),z) for z in zs]; inn=[(R(z)-.035,z) for z in reversed(zs)]
    lathe(out+inn+[out[0]],M['glass'])
    top=[(max(.001,R(z)-.05),z) for z in[1.72+.68*i/30 for i in range(31)]]
    lathe([(.001,1.72)]+top+[(.35,2.33),(.001,2.24)],M['sand'])
    low=[(R(z)-.05,z) for z in[.42+.3*i/10 for i in range(11)]]
    lathe([(.001,.42)]+low+[(.35,.95),(.001,1.2)],M['sand'])
    cyl((0,0,1.45),.018,.62,M['sand'],0)
def shield(M):
    # half outline, x>0, from top centre to bottom tip
    half=[(0,1.55),(.35,1.52),(.75,1.40),(1.22,1.32)]
    for i in range(1,31):
        t=i/30; half.append((1.22*(1-t**2.3)**.8 if t<1 else 0, 1.32-t*2.92))
    ol=half+[(-x,z) for x,z in reversed(half[1:-1])]
    root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); before=set(bpy.data.objects)
    H=.42
    def dome(s,dy,m,k=1):
        n=len(ol);rings=24;v=[(0,dy-H*k,0)];f=[]
        for r in range(1,rings+1):
            t=r/rings; v+=[(x*s*t,dy-H*k*(1-t**2),z*s*t) for x,z in ol]
        for i in range(n): f.append((0,1+i,1+(i+1)%n))
        for r in range(rings-1):
            for i in range(n):
                a=1+r*n;b=a+n;j=(i+1)%n; f.append((a+i,b+i,b+j,a+j))
        return mesh('dome',v,f,m)
    # back plate
    n=len(ol); v=[(x*1.06,.0,z*1.06) for x,z in ol]+[(x*1.06,.22,z*1.06) for x,z in ol]
    mesh('back',v,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],M['dark'],False)
    dome(1.0,.0,M['mid']); dome(.80,-.17,M['dark'],.85)
    tube([(x*1.04,-.02,z*1.04) for x,z in ol],.085,M['steel'],True)
    tube([(x*.815,-.165,z*.815) for x,z in ol],.03,M['glow'],True)
    def y(x,z): # height of inner dome
        r=max(abs(x)/.98,abs(z)/1.26); return -.17-H*.85*(1-min(1,r)**2)-.02
    for dz,m,r in((.28,M['orange'],.075),(-.12,M['glow'],.06),(-.5,M['orange'],.045)):
        w=.62 if dz>0 else .5 if dz>-.3 else .34
        P=[]
        for i in range(-12,13):
            x=w*i/12; z=dz-abs(x)*.75+.25; P.append((x,y(x,z),z))
        tube(P,r,m)
    for x,z in((0,1.42),(1.02,1.2),(-1.02,1.2),(.98,.1),(-.98,.1),(0,-1.42)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.06,location=(x*.98,-.07,z*.98)); finish(bpy.context.object,M['steel'],0,True)
    # plinth
    box((0,.1,-1.78),(1.7,1.0,.3),M['dark'],.05); box((0,-.41,-1.78),(1.4,.04,.04),M['glow'],.01)
    for o in set(bpy.data.objects)-before: o.parent=root
    root.location=(0,0,1.93); root.rotation_euler=(0,0,math.radians(18)); root.scale=(.95,)*3
def compass(M):
    root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); before=set(bpy.data.objects)
    R=(math.pi/2,0,0)
    cyl((0,.1,0),1.45,.42,M['dark'],.07,R,160); torus((0,-.13,0),1.36,.075,M['steel'],R); torus((0,-.16,0),1.2,.02,M['glow'],R)
    cyl((0,-.09,0),1.2,.08,M['mid'],.01,R,160)
    for i in range(48):
        a=2*math.pi*i/48; big=i%4==0; L=.17 if big else .08; r=1.12-L/2
        box((r*math.sin(a),-.14,r*math.cos(a)),(.03 if big else .014,.02,L),M['steel'],0,(0,a,0))
    for t,a in(('N',0),('E',90),('S',180),('W',270)):
        a=math.radians(a); text(t,(.76*math.sin(a),-.15,.76*math.cos(a)),.3,M['glow'] if t=='N' else M['steel'],.015)
    na=math.radians(38); d=Vector((math.sin(na),0,math.cos(na))); n=Vector((math.cos(na),0,-math.sin(na)))
    for sg,m in((1,M['glow']),(-1,M['steel'])):
        tip=d*sg*.98; A=n*.15; y=-.27
        v=[(tip.x,y,tip.z),(A.x,y,A.z),(-A.x,y,-A.z),(0,y-.09,0)]
        mesh('needle',v,[(0,1,3),(0,3,2),(0,2,1),(1,2,3)],m,False)
    cyl((0,-.33,0),.09,.12,M['orange'],.02,R)
    cyl((0,.1,1.58),.13,.3,M['steel'],.03); torus((0,.1,1.93),.25,.055,M['orange'],R)
    for o in set(bpy.data.objects)-before: o.parent=root
    root.location=(0,0,1.72); root.rotation_euler=(math.radians(-9),0,math.radians(-16))
    box((0,.25,.12),(1.7,1.0,.24),M['dark'],.05,(0,0,math.radians(-16)))
    for s in(-1,1): box((s*.62,.17-s*.18,.33),(.2,.5,.3),M['steel'],.05,(0,0,math.radians(-16)))
def axe(M):
    # block with growth rings
    cyl((0,0,.5),1.3,1.0,M['dark'],.06); torus((0,0,.09),1.31,.028,M['glow'])
    for z in(.36,.66): torus((0,0,z),1.3,.02,M['steel'])
    for r in(.35,.65,.95): torus((0,0,1.0),r,.016,M['orange'])
    root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); before=set(bpy.data.objects)
    # local frame: cutting edge at x=0,z=0 facing -z; handle runs along +x
    out=[(-.62,.0),(-.3,-.09),(0,-.12),(.3,-.09),(.62,.0),(.46,.42),(.36,.8),(.36,1.32),(-.36,1.32),(-.36,.8),(-.46,.42)]
    th=[.012,.012,.012,.012,.012,.10,.17,.17,.17,.17,.10]; n=len(out)
    v=[(x,-t,z) for (x,z),t in zip(out,th)]+[(x,t,z) for (x,z),t in zip(out,th)]
    f=[(4,0,1),(4,1,2),(4,2,3),(0,4,5,10),(10,5,6,9),(9,6,7,8)]
    f=f+[tuple(n+i for i in q) for q in f]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    h=mesh('head',v,f,M['steel'],False)
    b=h.modifiers.new('b','BEVEL'); b.width=.02; b.segments=3; b.limit_method='ANGLE'
    for s in(-1,1): box((0,s*.165,1.06),(.5,.03,.30),M['dark'],.01); box((0,s*.185,1.06),(.36,.02,.05),M['glow'],0)
    pts=[(-.5+3.2*i/30,0,1.06+.10*math.sin(math.pi*i/30*1.6)) for i in range(31)]
    tube(pts,.115,M['mid']); tube(pts[21:31],.135,M['dark'])
    for i in(20,30): cyl(pts[i],.15,.08,M['orange'],.01,(0,math.pi/2,0))
    cyl(pts[0],.13,.08,M['orange'],.01,(0,math.pi/2,0))
    for o in set(bpy.data.objects)-before: o.parent=root
    root.location=(-.55,-.1,.86); root.rotation_euler=(0,math.radians(-28),math.radians(-14))
def lantern(M):
    cyl((0,0,.12),1.0,.24,M['dark'],.05); torus((0,0,.12),1.0,.028,M['glow'])
    cyl((0,0,.34),.78,.24,M['steel'],.05); cyl((0,0,.49),.86,.08,M['dark'],.02)
    prof=[(.55,.53),(.70,.75),(.78,1.05),(.78,1.35),(.68,1.7),(.54,1.95)]
    from mathutils.geometry import interpolate_bezier
    P=[]
    for i in range(41):
        t=i/40*(len(prof)-1); k=min(int(t),len(prof)-2); f=t-k; f=f*f*(3-2*f)*.4+f*.6
        P.append((prof[k][0]+(prof[k+1][0]-prof[k][0])*f,prof[k][1]+(prof[k+1][1]-prof[k][1])*f))
    lathe(P+[(r-.03,z) for r,z in reversed(P)]+[P[0]],M['glass'])
    fl=[(.001,.62)]+[(.27*math.sin(math.pi*(i/30)**.62)**1.0*(1-.25*i/30)+.001,.62+.95*i/30) for i in range(1,31)]
    lathe(fl,M['glow']); cyl((0,0,.58),.09,.14,M['steel'],.01)
    cyl((0,0,2.0),.68,.1,M['dark'],.02); cyl((0,0,2.14),.5,.2,M['steel'],.04); lathe([(.62,2.24),(.6,2.3),(.34,2.52),(.3,2.62),(.001,2.64)],M['dark']); torus((0,0,2.25),.6,.025,M['glow'])
    for i in range(4):
        a=math.radians(45+90*i); x,y=.88*math.cos(a),.88*math.sin(a); tube([(x,y,.46),(x,y,1.75),(x*.72,y*.72,2.02)],.035,M['steel'])
    torus((0,0,1.2),.88,.022,M['steel'])
    for s in(-1,1): cyl((s*.62,0,2.12),.09,.14,M['orange'],.02,(0,math.pi/2,0))
    tube([(.68*math.cos(math.pi*i/40),0,2.12+1.0*math.sin(math.pi*i/40)) for i in range(41)],.045,M['orange'])
def smooth(prof,k=8):
    """Catmull-Rom through (r,z) points"""
    P=[prof[0]]+list(prof)+[prof[-1]]; out=[]
    for i in range(1,len(P)-2):
        for j in range(k):
            t=j/k; out.append(tuple(max(.001,.5*(2*P[i][c]+(P[i+1][c]-P[i-1][c])*t+(2*P[i-1][c]-5*P[i][c]+4*P[i+1][c]-P[i+2][c])*t*t+(3*P[i][c]-P[i-1][c]-3*P[i+1][c]+P[i+2][c])*t**3)) if c==0 else .5*(2*P[i][c]+(P[i+1][c]-P[i-1][c])*t+(2*P[i-1][c]-5*P[i][c]+4*P[i+1][c]-P[i+2][c])*t*t+(3*P[i][c]-P[i-1][c]-3*P[i+1][c]+P[i+2][c])*t**3) for c in(0,1)))
    return out+[prof[-1]]
def chessqueen(M):
    cyl((0,0,.13),.98,.26,M['dark'],.06); torus((0,0,.2),.98,.03,M['glow']); cyl((0,0,.35),.82,.2,M['steel'],.07)
    lathe(smooth([(.74,.44),(.66,.58),(.46,.8),(.34,1.15),(.28,1.6),(.27,2.0),(.33,2.16)]),M['mid'])
    cyl((0,0,2.18),.52,.09,M['steel'],.035); torus((0,0,2.27),.40,.035,M['glow']); cyl((0,0,2.33),.42,.08,M['dark'],.03)
    lathe(smooth([(.30,2.36),(.29,2.5),(.36,2.75),(.54,3.02),(.56,3.06),(.48,3.05),(.30,2.98),(.001,2.98)]),M['mid'])
    for i in range(9):
        a=2*math.pi*i/9; bpy.ops.mesh.primitive_uv_sphere_add(radius=.075,location=(.53*math.cos(a),.53*math.sin(a),3.1)); finish(bpy.context.object,M['orange'],0,True)
    lathe(smooth([(.36,2.98),(.28,3.12),(.12,3.2),(.001,3.21)]),M['steel'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.12,location=(0,0,3.3),segments=48,ring_count=24); finish(bpy.context.object,M['glow'],0,True)
def lightbulb(M):
    cyl((0,0,.11),.95,.22,M['dark'],.05); torus((0,0,.13),.95,.028,M['glow'])
    cyl((0,0,.29),.42,.16,M['steel'],.03); cyl((0,0,.62),.36,.56,M['mid'],.03)
    for i in range(5): torus((0,0,.44+i*.1),.37,.035,M['steel'])
    cyl((0,0,.95),.42,.1,M['orange'],.02)
    p=smooth([(.36,.98),(.40,1.12),(.58,1.42),(.88,1.85),(.98,2.28),(.86,2.72),(.52,3.03),(.001,3.14)],10)
    lathe(p+[(max(.001,r-.03),z-(.03 if r<.5 and z>2 else 0)) for r,z in reversed(p)]+[p[0]],M['glass'])
    lathe(smooth([(.17,.96),(.13,1.2),(.07,1.5),(.001,1.55)]),M['steel'])
    for s in(-1,1): tube([(s*.05,0,1.4),(s*.16,0,1.7),(s*.36,0,2.05)],.016,M['steel'])
    tube([(-.36+.72*i/160,.075*math.sin(i*.78),2.05+.36*math.sin(math.pi*i/160)+.075*math.cos(i*.78)) for i in range(161)],.028,M['glow'])
OBJECTS=dict(chessqueen=chessqueen,lightbulb=lightbulb,lantern=lantern,calendar=calendar,hourglass=hourglass,shield=shield,compass=compass,axe=axe)

def build(obj,layout,out,samples=96,scale=100,seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; random.seed(seed)
    M=dict(dark=mat('dark',(.035,.036,.042,1),1,.24,coat=.3),mid=mat('mid',(.055,.056,.064,1),1,.3),
      steel=mat('steel',(.42,.43,.46,1),1,.2),black=mat('black',(.004,.004,.005,1),0,.5),
      orange=mat('orange',(.9,.17,.01,1),1,.22),glow=mat('glow',(0,0,0,1),0,.5,ORANGE,.98),
      sand=mat('sand',(.5,.08,.001,1),0,.8,ORANGE,.6),glass=mat('glass',(1,1,1,1),0,.0,trans=1,ior=1.3))
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.006,.006,.008,1)
    # floor + wall
    fl=mat('floor',(.006,.006,.007,1),0,.13,ior=1.7); 
    bpy.ops.mesh.primitive_plane_add(size=60); finish(bpy.context.object,fl)
    wall=mat('wall',(.0025,.0025,.003,1),0,.9); bpy.ops.mesh.primitive_plane_add(size=60,location=(0,9,0),rotation=(math.pi/2,0,0)); finish(bpy.context.object,wall)
    # swirl: convex metallic ribbons spiralling out from behind the object
    sil=mat('sil',(.50,.51,.54,1),1,.24); org=mat('org',(.93,.13,.002,1),1,.26); drk=mat('drk',(.03,.03,.035,1),1,.22)
    th0=random.uniform(0,2*math.pi); hand=random.choice((-1,1)); ph=random.uniform(0,6)
    pat=[org,sil,drk,org,sil,org,drk,sil,org]
    def ribbon(off,wd,m,k):
        NU,NV=420,10; v=[];f=[]
        for i in range(NU+1):
            u=i/NU; th=th0+hand*u*2*math.pi*1.55; g=min(1,u/.22)**1.3*(.45+.75*u)      # bands fan out along the spiral
            for j in range(NV+1):
                q=j/NV; r=.35+5.3*u**.95+(off+wd*q)*g*(1+.38*math.sin(7*u+ph))
                y=3.6+1.5*u-.95*math.sin(3.6*u*math.pi+ph+off*.55)*(.35+u)-math.sin(math.pi*q)*wd*g*.42+.05*k
                v.append((r*math.cos(th),y,1.75+r*math.sin(th)))
        for i in range(NU):
            for j in range(NV):
                n=i*(NV+1)+j; f.append((n,n+1,n+NV+2,n+NV+1))
        mesh('rib',v,f,m)
    o=0
    for k,m in enumerate(pat):
        wd=random.choice((.16,.34,.5,.62)) if m is not drk else .2
        ribbon(o,wd,m,k%2); o+=wd+.035
    area((-5,-1,6),(0,4,2),1.2,520,(1,.97,.94),6); area((5,-1,1.5),(0,4,2),1.0,360,(1,.97,.94),6); area((0,1.2,8),(0,4.5,2),3,260,(1,.9,.8))
    # particles
    pm=mat('pt',(0,0,0,1),0,1,ORANGE,1.6)
    for _ in range(45):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(.008,.026),subdivisions=2,location=(random.uniform(-4,4),random.uniform(-3.5,5),random.uniform(.1,7))); finish(bpy.context.object,pm)
    pre=set(bpy.data.objects); OBJECTS[obj](M)
    only=bpy.data.collections.new('lit')
    for o in set(bpy.data.objects)-pre:
        if o.type!='EMPTY': only.objects.link(o)
    c=(0,0,1.6)
    area((-4.5,-4.5,5),c,2.5,420,(1,.96,.92),5); area((4.5,-3,3.5),c,1.2,170,(1,.93,.88),5)
    
    for x in(-3.5,3.5): area((x,3,3),c,1.5,260,(1,.22,.02),5).light_linking.receiver_collection=only
    area((0,-1,7),c,3,200,(1,.95,.9))
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
    cam.lens=59 if layout=='A' else 49; cam.sensor_fit='HORIZONTAL'; co.location=(0,-10.2,2.5); co.rotation_euler=(Vector((0,0,1.6))-co.location).to_track_quat('-Z','Y').to_euler()
    cam.shift_y=.27 if layout=='A' else -.165
    cam.dof.use_dof=True; cam.dof.focus_distance=9.8; cam.dof.aperture_fstop=1.6
    S.render.engine='CYCLES'; S.cycles.samples=samples; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'
    S.cycles.max_bounces=10; S.cycles.transmission_bounces=8; S.cycles.transparent_max_bounces=16; S.cycles.sample_clamp_indirect=4; S.cycles.caustics_refractive=False
    S.render.resolution_x=1080; S.render.resolution_y=1350; S.render.resolution_percentage=scale
    S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.filepath=os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv; build(a[1],a[2],a[3],int(a[4]) if len(a)>4 else 96,int(a[5]) if len(a)>5 else 100,int(a[6]) if len(a)>6 else 1)
