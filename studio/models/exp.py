import sys; sys.path.insert(0,'.')
from lib import *; import lib,chars2,os
def export(name):
    sc=bpy.context.scene
    bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=sc.objects[0]; bpy.ops.object.convert(target='MESH')
    G={}
    for o in list(sc.objects):
        p=o.name.split('.')[0]
        if p=='arms':
            xs=[(o.matrix_world@v.co).x for v in o.data.vertices]; p='armL' if sum(xs)<0 else 'armR'
        G.setdefault(p,[]).append(o)
    for p,os_ in G.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in os_: o.select_set(True)
        bpy.context.view_layer.objects.active=os_[0]
        if len(os_)>1: bpy.ops.object.join()
        os_[0].name='P_'+p
    print(name,{o.name:len(o.data.polygons) for o in sc.objects})
    bpy.ops.export_scene.gltf(filepath=f'tr/m/{name}.glb',export_format='GLB',export_apply=True,export_yup=True,export_animations=False)
for n in ['vajran','airu','pixira','rudragni','tarangi','vayuveg','chayasura']:
    reset(); lib.PARTN='body'; getattr(chars2,n)(); export(n)
# vajra weapon + lettering
reset(); lib.PARTN='body'; g=mat('#F2AE1C',.28,.75,coat=.4); cy=mat('#8FEAFF',.1,em=1.6)
chars2.staff((0,0,0),(0,0,1),.42,.42,g,cy,1.5,r=.13); export('vajra')
reset(); src=open('logo.py').read(); a=src.index('import glob'); b=src.index("word('VAJRA'"); sc=bpy.context.scene; lib.PARTN='body'
exec(src[a:b]); word('VAJRA',4.0,.62,0); word('VERSE',3.1,-.5,0); export('logo')
