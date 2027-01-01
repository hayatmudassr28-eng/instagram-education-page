# GLASS ANATOMY HEART - recipe for Claude to reuse. You do not need to run this yourself.
#
# Setup:  pip install bpy
# Models: https://github.com/Kevin-Mattheus-Moerman/BodyParts3D  (assets/BodyParts3D_data/stl/<ID>.stl)
#         Put these in bp/assets/BodyParts3D_data/stl/ :
#         FMA7274 FMA3736 FMA3768 FMA66326 FMA4720 FMA10951 FMA3818 FMA76994 FMA3895
#         FMA4706 FMA4707 FMA76751 FMA4713 FMA71567 FMA3802 FMA3840nsn FMA3862nsn FMA4685
# Credit required on every post:
#         BodyParts3D, (c) The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan
# Run:    python glass_heart.py /full/path/out.png 864 1080 24     (width, height, samples; about 1 minute)

import bpy,sys,glob,os
from mathutils import Vector as V, Matrix
out,w,h,sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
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
G={"FMA7274":wall,"FMA3736":art,"FMA3768":art,"FMA66326":blue,"FMA4720":blue,"FMA10951":blue}
V_={"FMA4706","FMA4707","FMA76751","FMA4713","FMA71567"}
objs=[]
for f in glob.glob("bp/assets/BodyParts3D_data/stl/*.stl"):
    k=os.path.basename(f)[:-4]; bpy.ops.wm.stl_import(filepath=f); o=bpy.context.object; objs.append(o)
    o.data.materials.clear(); o.data.materials.append(G.get(k) or (vei if k in V_ else cor))
    bpy.ops.object.shade_smooth(); s=o.modifiers.new("s","SMOOTH"); s.iterations=2
hw=[o for o in objs if o.data.materials[0]==wall][0]
b=[hw.matrix_world@V(c) for c in hw.bound_box]; lo=V(min(p[i] for p in b) for i in range(3)); hi=V(max(p[i] for p in b) for i in range(3)); c=(lo+hi)/2; sc=3/(hi.z-lo.z)
for o in objs: o.matrix_world=Matrix.Scale(sc,4)@Matrix.Translation(-c)@o.matrix_world
def area(loc,e,col,size):
    l=bpy.data.lights.new("a","AREA"); l.energy=e; l.color=col; l.size=size; o=bpy.data.objects.new("a",l); o.location=loc; o.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; S.collection.objects.link(o)
area((-4,-4,4),900,(.5,.7,1),1.5); area((4,-3,2),700,(1,.5,.4),1.5)
W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True; W.node_tree.nodes["Background"].inputs[0].default_value=(.002,.003,.007,1)
cam=bpy.data.cameras.new("c"); cam.lens=62; C=bpy.data.objects.new("cam",cam); C.location=(.6,-12.5,.9); C.rotation_euler=(V((0,0,.55))-C.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(C); S.camera=C
S.render.engine="CYCLES"; S.cycles.samples=sm; S.cycles.use_denoising=True; S.cycles.transparent_max_bounces=24
S.render.resolution_x=w; S.render.resolution_y=h; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - High Contrast"
S.render.filepath=out; bpy.ops.render.render(write_still=True)
