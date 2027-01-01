# Beating heart, step 1: renders the frames. Needs the models listed in glass_heart.py, plus FMA3932nsn, FMA4058, FMA4694.
# Run: python beating_heart_1_frames.py /full/path/fr 720 1000 14 0,1,2,...,17
import bpy,sys,glob,os
from mathutils import Vector as V
out,w,h,sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
import bmesh
def holo(n,rim,core,rs,cs,alpha,blend):
    M=bpy.data.materials.new(n); M.use_nodes=True; t=M.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new
    o=N("ShaderNodeOutputMaterial"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=blend
    nz=N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=9; nz.inputs["Detail"].default_value=6
    bu=N("ShaderNodeBump"); bu.inputs["Strength"].default_value=.12; bu.inputs["Distance"].default_value=.05; L(nz.outputs[0],bu.inputs["Height"]); L(bu.outputs[0],lw.inputs["Normal"])
    e1=N("ShaderNodeEmission"); e1.inputs[0].default_value=(*core,1); e1.inputs[1].default_value=cs
    e2=N("ShaderNodeEmission"); e2.inputs[0].default_value=(*rim,1); e2.inputs[1].default_value=rs
    mx=N("ShaderNodeMixShader"); L(lw.outputs["Facing"],mx.inputs[0]); L(e1.outputs[0],mx.inputs[1]); L(e2.outputs[0],mx.inputs[2])
    tr=N("ShaderNodeBsdfTransparent"); gl=N("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value=.16; L(bu.outputs[0],gl.inputs["Normal"])
    a=N("ShaderNodeMapRange"); a.inputs["To Min"].default_value=alpha; a.inputs["To Max"].default_value=1; L(lw.outputs["Facing"],a.inputs[0])
    m2=N("ShaderNodeMixShader"); L(a.outputs[0],m2.inputs[0]); L(tr.outputs[0],m2.inputs[1]); L(mx.outputs[0],m2.inputs[2])
    m3=N("ShaderNodeMixShader"); m3.inputs[0].default_value=.10; L(m2.outputs[0],m3.inputs[1]); L(gl.outputs[0],m3.inputs[2]); L(m3.outputs[0],o.inputs[0]); return M
wall=holo("wall",(1,.16,.10),(.25,.012,.02),1.5,.35,.10,.35)
art=holo("art",(1,.30,.16),(.5,.03,.02),1.5,.5,.16,.35)
blue=holo("blue",(.12,.42,1),(.01,.05,.3),1.5,.5,.16,.35)
cor=holo("cor",(1,.75,.4),(1,.32,.10),5,4,1,.4)
vei=holo("vei",(.35,.75,1),(.05,.25,1),3,2.2,1,.4)
G={"FMA7274":wall,"FMA3736":art,"FMA3768":art,"FMA3932nsn":art,"FMA4058":art,"FMA4694":art,"FMA66326":blue,"FMA4720":blue,"FMA10951":blue}
V_={"FMA4706","FMA4707","FMA76751","FMA4713","FMA71567"}
SKIP={"FMA76994"}
objs=[]
for f in glob.glob("bp/assets/BodyParts3D_data/stl/*.stl"):
    k=os.path.basename(f)[:-4]
    if k in V_ or k in SKIP: continue
    bpy.ops.wm.stl_import(filepath=f); o=bpy.context.object; objs.append(o)
    o.data.materials.clear(); o.data.materials.append(G.get(k) or (vei if k in V_ else cor))
    bpy.ops.object.shade_smooth(); s=o.modifiers.new("s","SMOOTH"); s.iterations=2
hw=[o for o in objs if o.data.materials[0]==wall][0]
b=[hw.matrix_world@V(c) for c in hw.bound_box]; lo=V(min(p[i] for p in b) for i in range(3)); hi=V(max(p[i] for p in b) for i in range(3)); c=(lo+hi)/2; sc=3/(hi.z-lo.z); print("bbox",lo,hi)
from mathutils import Matrix
for o in objs: o.matrix_world=Matrix.Scale(sc,4)@Matrix.Translation(-c)@o.matrix_world
bpy.context.view_layer.update()
def cut(o,co,no):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); bm.free()
for o in objs:
    n=o.name
    if n.startswith("FMA66326"):
        cut(o,(.6,0,0),(1,0,0)); cut(o,(-.72,0,0),(-1,0,0)); cut(o,(0,0,.7),(0,0,-1)); cut(o,(0,0,2.1),(0,0,1))
        bm=bmesh.new(); bm.from_mesh(o.data); seen=set(); best=[]
        for v0 in bm.verts:                      # keep only the main trunk, drop loose twigs
            if v0 in seen: continue
            st=[v0]; comp=[]; seen.add(v0)
            while st:
                v=st.pop(); comp.append(v)
                for e in v.link_edges:
                    x=e.other_vert(v)
                    if x not in seen: seen.add(x); st.append(x)
            if len(comp)>len(best): best=comp
        keep=set(best); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in keep],context='VERTS'); bm.to_mesh(o.data); bm.free()
    elif n.startswith("FMA10951"): cut(o,(0,0,-1.45),(0,0,-1))
    elif n[:7] in("FMA3932","FMA4058","FMA4694","FMA4720"): cut(o,(0,0,3.3 if n[:7]!="FMA4720" else 2.2),(0,0,1))
    if n.startswith('FMA3932'): cut(o,(-.8,0,3.0),(-.75,0,.66))
    if n.startswith('FMA4694'): cut(o,(.3,0,3.1),(.7,0,.7))
    if o.data.materials[0]==cor:
        d=o.modifiers.new("d","DISPLACE"); d.strength=.02/sc; d.mid_level=0

import math
import numpy as np
bpy.context.view_layer.update()
A=np.array([.95,0.,-1.35]); B=np.array([-.1,0.,.65]); ax=A-B; Ln=np.linalg.norm(ax); ax/=Ln
def ss(x,a,b):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
R=[]
for o in objs:
    n=len(o.data.vertices); c=np.empty(n*3,'f'); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3)
    m=np.array(o.matrix_world); p=c@m[:3,:3].T+m[:3,3]; R.append((o,p,np.linalg.inv(m)))
def pose(t):
    v=float(ss(np.array(t),.20,.40)*(1-ss(np.array(t),.48,.72))); a=float(ss(np.array(t),.03,.12)*(1-ss(np.array(t),.16,.28)))
    for o,p,mi in R:
        d=p-B; s_=d@ax; w=ss(s_,.05,.75); top=1-ss(p[:,2],1.0,1.7); wa=(1-w)*top
        rad=d-np.outer(s_,ax); q=p-rad*(w*.15*v)[:,None]                      # ventricles squeeze
        q=q+np.outer(.13*v*(1-ss(s_,.2,Ln))*top,ax)                           # valve plane pulls toward apex
        ca=np.array([-.75,0,.35]); la=np.array([.75,0,.55]); c0=np.where((p[:,0]<0)[:,None],ca,la)
        f=wa*ss(np.abs(p[:,0]),.35,.8)*(.09*a-.03*v); q=q-(p-c0)*f[:,None]      # atria squeeze first, refill later
        ang=math.radians(6)*v*w*ss(s_,.3,Ln); r2=q-B-np.outer((q-B)@ax,ax); cr=np.cross(np.broadcast_to(ax,r2.shape),r2)
        q=q+cr*np.sin(ang)[:,None]+r2*(np.cos(ang)-1)[:,None]                   # gentle twist
        if o.name[:7] in("FMA3736","FMA3768"): c1=q.mean(0); q=q+(q-c1)*.02*v*np.array([1,1,0])
        l=q@mi[:3,:3].T+mi[:3,3]; o.data.vertices.foreach_set("co",l.astype('f').ravel()); o.data.update()
    return v
def area(loc,e,col,size):
    l=bpy.data.lights.new("a","AREA"); l.energy=e; l.color=col; l.size=size; o=bpy.data.objects.new("a",l); o.location=loc; o.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; S.collection.objects.link(o)
area((-4,-4,4),900,(.5,.7,1),1.5); area((4,-3,2),700,(1,.5,.4),1.5)
W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True; W.node_tree.nodes["Background"].inputs[0].default_value=(.002,.003,.007,1)
cam=bpy.data.cameras.new("c"); cam.lens=82; S.render.film_transparent=True; C=bpy.data.objects.new("cam",cam); C.location=(.6,-12.5,.75); C.rotation_euler=(V((-.02,0,.62))-C.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(C); S.camera=C
S.render.engine="CYCLES"; S.cycles.samples=sm; S.cycles.use_denoising=True; S.cycles.transparent_max_bounces=24
S.render.resolution_x=w; S.render.resolution_y=h; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - High Contrast"
S.render.use_persistent_data=True
N=24
for i in [int(x) for x in sys.argv[5].split(",")]:
    pose(i/N); S.render.filepath=f"{out}/{i:03d}.png"; bpy.ops.render.render(write_still=True)
