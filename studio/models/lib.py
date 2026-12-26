import bpy,math,random,sys
import numpy as np, triangle as tr
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
PARTN='body'; pi=math.pi; KEY=1; LENS=70
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return [x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
def mat(h,r=.55,m=0,em=0,sss=0,coat=0,fab=0,alpha=1,trans=0):
    k=f'{h}{r}{m}{em}{sss}{coat}{fab}{alpha}{trans}'
    if k in bpy.data.materials: return bpy.data.materials[k]
    a=bpy.data.materials.new(k); a.use_nodes=True; nt=a.node_tree; b=nt.nodes['Principled BSDF']; i=b.inputs
    i['Base Color'].default_value=lin(h); i['Roughness'].default_value=r; i['Metallic'].default_value=m
    if em: i['Emission Color'].default_value=lin(h); i['Emission Strength'].default_value=em
    if sss: i['Subsurface Weight'].default_value=sss; i['Subsurface Radius'].default_value=(.25,.09,.05); i['Subsurface Scale'].default_value=.3
    if coat: i['Coat Weight'].default_value=coat; i['Coat Roughness'].default_value=.12
    if trans: i['Transmission Weight'].default_value=trans; i['IOR'].default_value=1.25
    if fab:
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=60; n.inputs['Detail'].default_value=3
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=fab; bp.inputs['Distance'].default_value=.02
        nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],i['Normal']); i['Sheen Weight'].default_value=.08
    return a
def obj(vs,fs,m,T=None,smooth=True,ang=50,sol=0,bev=0,sub=0,offs=0):
    me=bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in vs],[],fs); me.validate()
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if T is not None: me.transform(T)
    if smooth:
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(ang))
    o=bpy.data.objects.new(PARTN,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if sol: d=o.modifiers.new('s','SOLIDIFY'); d.thickness=sol; d.offset=offs
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=3; d.limit_method='ANGLE'; d.angle_limit=math.radians(35)
    if sub: d=o.modifiers.new('u','SUBSURF'); d.levels=sub; d.render_levels=sub
    return o
def sph(fn,m,n=40,k=26,**a):
    vs=[fn(0,0,1)];fs=[]
    for j in range(1,k):
        p=pi*j/k
        for i in range(n):
            t=2*pi*i/n; vs.append(fn(math.sin(p)*math.cos(t),math.sin(p)*math.sin(t),math.cos(p)))
    vs.append(fn(0,0,-1)); L=len(vs)-1
    for i in range(n):
        q=(i+1)%n; fs.append((0,1+i,1+q)); fs.append((L,1+(k-2)*n+q,1+(k-2)*n+i))
        for j in range(k-2): a0=1+j*n; fs.append((a0+i,a0+n+i,a0+n+q,a0+q))
    return obj(vs,fs,m,ang=180,**a)
def ball(c,s,m,rot=(0,0,0),T=None,**a):
    from mathutils import Euler
    if not hasattr(s,'__len__'): s=(s,s,s)
    R=M.Translation(c)@Euler(rot).to_matrix().to_4x4(); R=T@R if T is not None else R
    return sph(lambda x,y,z:(x*s[0],y*s[1],z*s[2]),m,T=R,**a)
def cat(P,n):
    P=[np.array(p,float) for p in P]
    if len(P)==1: return P
    Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[P[-1]]
def tube(P,R,m,n=20,seg=8,flat=(1,1),up=(0,-1,0),cap=True,T=None,closed=False,rip=(0,0),**a):
    if not hasattr(R,'__len__'): R=[R]*len(P)
    if closed: P=list(P)+[P[0]]; R=list(R)+[R[0]]
    C=cat(P,seg); r=[max(float(x[0]),.002) for x in cat([[q] for q in R],seg)]
    C=[V(c) for c in C]; N=len(C); vs=[];fs=[]
    u=V(up)
    def ring(c,t,u,rr):
        s=t.cross(u).normalized(); w=s.cross(t).normalized()
        for i in range(n):
            q=2*pi*i/n; k=rr*(1+rip[0]*math.cos(rip[1]*q)); vs.append(c+s*math.cos(q)*k*flat[0]+w*math.sin(q)*k*flat[1])
    for i in range(N):
        if closed: t=(C[(i+1)%(N-1)]-C[(i-1)%(N-1)]).normalized()
        else: t=(C[min(i+1,N-1)]-C[max(i-1,0)]).normalized()
        if abs(t.dot(u))>.95: u=V((t.z,t.x,t.y))
        u=(u-t*u.dot(t)).normalized()
        if cap and i==0 and not closed:
            for h in(.05,.4,.75): ring(C[0]-t*r[0]*min(flat)*math.cos(math.asin(h)) ,t,u,r[0]*h)
        ring(C[i],t,u,r[i])
        if cap and i==N-1 and not closed:
            for h in(.75,.4,.05): ring(C[i]+t*r[i]*min(flat)*math.cos(math.asin(h)),t,u,r[i]*h)
    K=len(vs)//n
    for j in range(K-1):
        for i in range(n): q=(i+1)%n; fs.append((j*n+i,j*n+q,j*n+n+q,j*n+n+i))
    if not closed: fs.append(tuple(range(n))); fs.append(tuple(range((K-1)*n,K*n)))
    a.setdefault('ang',60)
    return obj(vs,fs,m,T=T,**a)
def loft(rings,m,n=64,seg=6,rip=(0,0),ex=1,T=None,**a):
    """rings: z,rx,ry,(cx,cy,ripple amp)"""
    R=cat([list(r)+[0]*(6-len(r)) for r in rings],seg); vs=[];fs=[]
    for z,rx,ry,cx,cy,ra in R:
        for i in range(n):
            q=2*pi*i/n;c,s=math.cos(q),math.sin(q); k=1+ra*math.cos(rip[1]*q+rip[0])
            vs.append((cx+rx*k*math.copysign(abs(c)**ex,c),cy+ry*k*math.copysign(abs(s)**ex,s),z))
    for j in range(len(R)-1):
        for i in range(n): q=(i+1)%n; fs.append((j*n+i,j*n+q,j*n+n+q,j*n+n+i))
    fs.append(tuple(range(n))); fs.append(tuple(range((len(R)-1)*n,len(R)*n)))
    return obj(vs,fs,m,T=T,**a)
def sheet(f,m,nu=28,nv=20,th=.035,**a):
    vs=[f(i/nu,j/nv) for i in range(nu+1) for j in range(nv+1)]
    fs=[(i*(nv+1)+j,i*(nv+1)+j+1,(i+1)*(nv+1)+j+1,(i+1)*(nv+1)+j) for i in range(nu) for j in range(nv)]
    return obj(vs,fs,m,sol=th,ang=180,**a)
def bvh(os):
    if not isinstance(os,(list,tuple)): os=[os]
    vs=[];ps=[]
    for o in os:
        k=len(vs); vs+=[o.matrix_world@v.co for v in o.data.vertices]; ps+=[[i+k for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,ps)
def hit(b,x,z,side=-1):
    for s in(1,.97,.93,.88,.8):
        h=b.ray_cast(V((x*s,side*9,z)),V((0,-side,0)))
        if h[0]: return h[0].y
    h=b.find_nearest(V((x,side*2,z))); return h[0].y
def decal(poly,b,m,off=.015,th=.04,area=.0015,bev=0,side=-1,**a):
    n=len(poly); t=tr.triangulate(dict(vertices=np.array(poly,float),segments=np.array([(i,(i+1)%n) for i in range(n)])),f'pq25a{area}')
    vs=[(x,hit(b,x,z,side)+side*off,z) for x,z in t['vertices']]
    return obj(vs,[tuple(map(int,f)) for f in t['triangles']],m,sol=th,ang=70,bev=bev,**a)
def line(pts,b,r,m,off=0,side=-1,**a):
    P=[p for p in cat([[x,z] for x,z in pts],6)]
    return tube([(x,hit(b,x,z,side)+side*off,z) for x,z in P],r if not hasattr(r,'__len__') else [float(q[0]) for q in cat([[k] for k in r],6)],m,seg=2,n=12,**a)
def shell(o,off,planes,m,th=.03,**a):
    if m.name[:7] in('#1C1622','#191420','#0B4A60'[:7]) : m=mat(m.name[:7],.95); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    for v in bm.verts: v.co+=v.normal*off
    for c,n in planes: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=c,plane_no=n,clear_outer=True)
    me=bpy.data.meshes.new('sh'); bm.to_mesh(me); bm.free()
    vs=[v.co[:] for v in me.vertices]; fs=[tuple(p.vertices) for p in me.polygons]
    return obj(vs,fs,m,sol=th,ang=180,**a)
def plate(poly,m,d=.08,T=None,bev=.02):
    n=len(poly); vs=[(x,-d/2,z) for x,z in poly]+[(x,d/2,z) for x,z in poly]
    fs=[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return obj(vs,fs,m,T=T,ang=30,bev=bev)
def gem(c,s,m,T=None,n=4):
    vs=[(0,0,s[2]),(0,0,-s[2])]+[(s[0]*math.cos(2*pi*i/n),s[1]*math.sin(2*pi*i/n),0) for i in range(n)]
    fs=[(0,2+i,2+(i+1)%n) for i in range(n)]+[(1,2+(i+1)%n,2+i) for i in range(n)]
    R=M.Translation(c); return obj(vs,fs,m,T=T@R if T is not None else R,smooth=False,bev=.012)
def torus(c,R,r,m,T=None,ax='y',n=48,flat=(1,1)):
    P=[(R*math.cos(2*pi*i/n),0,R*math.sin(2*pi*i/n)) if ax=='y' else (R*math.cos(2*pi*i/n),R*math.sin(2*pi*i/n),0) for i in range(n)]
    X=M.Translation(c); return tube(P,r,m,seg=2,n=14,closed=True,flat=flat,up=(0,-1,0) if ax=='y' else (0,0,1),T=T@X if T is not None else X)
def frame(p,z,y=(0,-1,0)):
    """matrix at p, local z along z, local -y toward y"""
    z=V(z).normalized(); y=-V(y); x=y.cross(z).normalized(); y=z.cross(x)
    return M.Translation(p)@M((x,y,z)).transposed().to_4x4()
def fist(p,axis,face,m,s=1,r=.085,mirror=1):
    T=frame(p,axis,face)@M.Diagonal((s*mirror,s,s,1))
    ball((.03,.075,0),(.15,.10,.185),m,T=T)
    for i in range(4):
        z=.135-.09*i; R=r+(.012 if i in(1,2) else 0)
        tube([((R+.03)*math.cos(a),(R+.03)*math.sin(a)-.01,z) for a in(1.0,.1,-.8,-1.7,-2.6,-3.4)],[.056,.06,.06,.058,.052,.045],m,n=12,seg=4,T=T)
    tube([(-.07,.10,.12),(-.15,.0,.1),(-.11,-.12,.07),(.0,-.17,.06)],[.06,.062,.056,.046],m,n=12,seg=4,T=T)
def limb(P,R,m,**a): return tube(P,R,m,n=24,seg=10,**a)
def shoe(x,m,sole,h=1.2,out=.12,top=None,s=1,y=0,z0=0,r=.25,T=None):
    T=T if T is not None else M.Translation((x,y,z0))@M.Rotation(out if x>0 else -out,4,'Z')
    loft([(0.0,.25*s,.43*s,0,-.17),(.05,.27*s,.45*s,0,-.17),(.11,.265*s,.445*s,0,-.17)],sole,T=T,ex=.85,seg=3,bev=.02)
    sph(lambda a,b,c:(a*.255*s,(b*.42-.17)*s-(.02),max(c*.30,-.05)+.15),m,T=T)
    loft([(.18,.2*s,.24*s,0,.0),(.4,.2*s,.23*s,0,.02),(h*.7,r*.92,r*.98,0,.02),(h,r*1.04,r*1.08,0,.02),(h+.02,r*.98,r*1.0,0,.02)],m,T=T)
    if top: torus((0,.02,h),r*1.06,.045,top,ax='z',T=T)
HZ=5.0
def head(skin,z=HZ,ears=True,s=1):
    def f(x,y,zz):
        k=1-.30*max(0,-zz)**1.6; j=1+.05*math.exp(-((zz+.25)/.25)**2)
        return (x*.80*k*j*s,(y*.76*(1-.12*max(0,-zz)**2)-.05*max(0,-zz)**2)*s,z+zz*.86*s)
    h=sph(f,skin,n=72,k=48); b=bvh(h)
    if ears:
        for q in(-1,1):
            ball((q*.80,.05,z-.05),(.09,.14,.2),skin,rot=(0,q*.18,q*-.35)); ball((q*.845,.0,z-.05),(.05,.08,.12),mat('#7A4528',.6),rot=(0,q*.18,q*-.35))
    ball((0,-.80,z-.17),(.085,.075,.075),skin)
    return h,b
def eyes(b,iris,z=HZ,sz=1,brow='#1D1410',lid=None,mad=0,white='#FBFBFF',glow=0):
    for q in(-1,1):
        x=q*.30; y=hit(b,x,z)
        T=M.Translation((x,y+.10,z))@M.Rotation(q*-.0+x*.75,4,'Z')
        ball((0,0,0),(.205*sz,.15,.235*sz),mat(white,.15,coat=1),T=T)
        ball((-q*.02,-.075,-.005),(.125*sz,.085,.145*sz),mat(iris,.2,coat=1,em=glow),T=T)
        ball((-q*.02,-.112,-.005),(.07*sz,.056,.082*sz),mat('#0B0B14',.1,coat=1),T=T)
        ball((-q*.02+.05,-.155,.06),(.032,.018,.036),mat('#FFFFFF',.1,em=2),T=T)
        tube([(-.21*sz,-.045,.07),(-.12,-.125,.2*sz),(0,-.15,.235*sz),(.12,-.125,.2*sz),(.21*sz,-.045,.07)],[.018,.03,.034,.03,.018],mat('#15101A',.5),n=10,T=T)
        line([(q*.13,z+.36-mad*.12),(q*.30,z+.41-mad*.02),(q*.50,z+.34+mad*.06)],b,[.035,.05,.02],mat(brow,.7),off=.02,flat=(1,1))
def smile(b,z=HZ,w=.17,m='#5A2A22',tilt=.03,d=.05):
    line([(-w,z-.42+tilt*-1),(-w*.4,z-.42-d),(w*.4,z-.42-d),(w,z-.42+tilt)],b,[.012,.022,.022,.014],mat(m,.6),off=.0)
def torso(m,wide=1,n=1):
    o=loft([(2.42,.44,.32),(2.6,.44,.32),(2.95,.45,.32),(3.35,.58*wide,.37),(3.7,.66*wide,.37),(3.92,.56*wide,.32),(4.06,.32,.25),(4.14,.2,.2)],m,ex=.92); return o,bvh(o)
def neck(m): return tube([(0,.02,3.9),(0,.0,4.4)],[.2,.19],m)
def hairlock(p,d,L,r,m,bend=(0,0,0),flat=(1,.7),up=(0,-1,0)):
    p=V(p);d=V(d).normalized();b=V(bend)
    return tube([p-d*.1,p+d*L*.35+b*.15,p+d*L*.7+b*.5,p+d*L+b],[r,r*.95,r*.55,.004],m,n=16,flat=flat,up=up,cap=True)
def finish(name,bg,W=900,H=1200,smp=48,cam=None,glb=True,rot=0,out=None,floor=True):
    sc=bpy.context.scene; os=[o for o in sc.objects if o.type=='MESH']
    if glb:
        bpy.ops.export_scene.gltf(filepath=f'{name}.glb',export_format='GLB',export_apply=True,export_yup=True,export_animations=False,export_draco_mesh_compression_enable=False)
    if rot:
        e=bpy.data.objects.new('e',None); sc.collection.objects.link(e)
        for o in os: o.parent=e
        e.rotation_euler[2]=rot
    if floor:
        bm=mat(bg,.8); P=[]
        prof=[(-14,0),(3.2,0)]+[(3.2+2.5*math.sin(a),2.5-2.5*math.cos(a)) for a in np.linspace(.1,pi/2,12)]+[(5.7,22)]
        vs=[(x,y,z) for y,z in prof for x in(-30,30)]; obj(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)],bm,ang=180)
    def area(loc,to,s,e,c='#FFFFFF'):
        l=bpy.data.lights.new('l','AREA'); l.size=s; l.spread=math.radians(95) if loc[1]>0 else pi; l.energy=e; l.color=lin(c)[:3]; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    area((-5,-6.5,8.5),(0,0,3),3.5,900*KEY,'#FFF3E2'); area((6,-5,4),(0,0,3),5,260,'#DCE6FF'); area((4.5,4,7.5),(0,0,4),2.5,480,'#FFFFFF'); area((-5,3.2,6),(0,0,4),2,500,bg)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.38
    c=bpy.data.cameras.new('c'); c.lens=LENS; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co)
    loc,to=cam or ((1.0,-15.6,4.0),(0,0,3.12)); co.location=loc; co.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); sc.camera=co
    r=sc.render; r.engine='CYCLES'; sc.cycles.samples=smp; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=5; sc.cycles.device='CPU'
    r.resolution_x=W; r.resolution_y=H; r.filepath=out or f'{name}.png'; r.image_settings.file_format='PNG'
    sc.view_settings.view_transform='Khronos PBR Neutral'
    r.film_transparent=not floor
    bpy.ops.render.render(write_still=True)
