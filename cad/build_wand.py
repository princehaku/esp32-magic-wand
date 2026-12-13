"""ESP Wander V0.1: camera wand enclosure concept, all dimensions mm.
Run with ../.venv/bin/python; no electronics dimension is certified.
"""
from pathlib import Path
import json, math, zipfile
import build123d as b
import trimesh
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'cad'/'v01'
OUT.mkdir(parents=True,exist_ok=True)
A=(b.Align.CENTER,b.Align.CENTER,b.Align.MIN)
def cyl(r,h,z=0):return b.Pos(0,0,z)*b.Cylinder(r,h,align=A)
def box(x,y,z,z0):return b.Pos(0,0,z0)*b.Box(x,y,z,align=A)
def transverse(r,length,x,z,y=0):
    return b.Pos(x,y,z)*b.Rot(90,0,0)*b.Cylinder(r,length)

# Main silhouette: grip, two tapered shaft lengths, front camera head.
body=cyl(17,108)
body+=b.Pos(0,0,108)*b.Cone(11,7,162,align=A)
body+=b.Pos(0,0,270)*b.Cone(7,19,7,align=A)
body+=cyl(19,23,277)
# Grip ornamentation kept modest for printability.
for z in [3,8,99,103]:body+=cyl(18,2,z)
for z in [21,30,39,66,75]:body+=cyl(17.7,1.4,z)
# Serviceable cavities and continuous wiring channel.
body-=box(20.6,20.6,69,9)
body-=box(24,12.6,26,79)
body-=cyl(3.2,276,24)
# Camera placeholder: 24.6 mm square cavity; 12 mm lens opening.
body-=box(24.6,24.6,20,278)
body-=cyl(6,4,297)
# Thumb button and USB opening on +Y half (not a certified PCB port location).
body-=transverse(3.2,25,0,93,17)
body-=b.Pos(0,17,15)*b.Box(10,14,5)
# Microphone perforations, kept clear of the main button.
for x in [-2,0,2]:body-=transverse(.65,20,x,103,17)

# Through M2 clearances and opposing pilot bores along the longitudinal seam.
# Pilot holes must be drilled/tested on a coupon, not blindly tapped over a cell.
screws=[(-13.5,14),(13.5,43),(-13.5,64),(13.5,97),(7.7,124),(6.2,183),(5.5,217),(4.8,258),(15.8,288)]
for x,z in screws:
    body-=transverse(.85,11,x,z,-5.4)
    body-=transverse(1.15,18,x,z,9)
    body-=transverse(2.15,14,x,z,14)

# Axial alignment sockets at segment boundaries: use matching 2 mm pins.
for z,r in [(54,13.5),(108,7.5),(198,5.6),(270,4.6)]:
    for x in [-r,r]:
        for y in [-1.8,1.8]:
            body-=b.Pos(x,y,z-4)*b.Cylinder(1.05,8,align=A)

assert body.is_valid,'Invalid assembled BREP'
# Five short longitudinal segments, split into removable upper/lower shells.
segments=[('grip_rear',0,54),('grip_front',54,108),('shaft_rear',108,198),('shaft_front',198,270),('camera_head',270,300)]
parts=[]
for name,z0,z1 in segments:
    segment=body & box(100,100,z1-z0,z0)
    for side,y in [('upper',25),('lower',-25)]:
        part=segment & (b.Pos(0,y,150)*b.Box(100,50,302))
        assert part.is_valid,(name,side,'invalid')
        assert len(part.solids())==1,(name,side,'disconnected shell',len(part.solids()))
        label=name+'_'+side
        part.label=label
        # Put split face on build plate; axis Z maps into print-bed Y.
        print_part=b.Rot(90 if side=='upper' else -90,0,0)*part
        bb=print_part.bounding_box()
        print_part=b.Pos(-bb.min.X,-bb.min.Y,-bb.min.Z)*print_part
        b.export_stl(print_part,OUT/(label+'.stl'),tolerance=.06,angular_tolerance=.18)
        b.export_step(part,OUT/(label+'.step'))
        parts.append((label,part))
b.export_step(body,OUT/'wand_assembled.step')
b.export_stl(body,OUT/'wand_assembled_reference_DO_NOT_PRINT.stl',tolerance=.06,angular_tolerance=.18)

# Mesh-based checks on actual exported files.
checks=[]
for label,part in parts:
    mesh=trimesh.load_mesh(OUT/(label+'.stl'))
    row={'part':label,'watertight':bool(mesh.is_watertight),'positive_volume':bool(mesh.volume>0),'components':len(mesh.split()),'print_size_mm':[round(float(v),2) for v in mesh.extents],'triangles':len(mesh.faces)}
    assert row['watertight'] and row['positive_volume'] and row['components']==1,row
    assert max(mesh.extents)<100,row
    checks.append(row)
(OUT/'validation.json').write_text(json.dumps({'version':'v0.1','units':'mm','assembled_length_mm':300,'part_count':len(parts),'parts':checks},indent=2)+'\n')

# Render actual CAD meshes: assembled, exploded and internal view.
colors=['#67432c','#76503a','#80543a','#966643','#3c4653']
fig=plt.figure(figsize=(16,10),facecolor='#111820')
fig.suptitle('ESP WANDER  /  CAMERA WAND  V0.1',color='white',fontsize=22,fontweight='bold',y=.97)
meshes={}
for label,part in parts:
    # Reuse print STL; transform back isn't needed: tessellate CAD directly.
    verts,faces=part.tessellate(.18,.3)
    meshes[label]=(np.array([[v.X,v.Y,v.Z] for v in verts]),np.array(faces))

def draw(ax,mode):
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import to_rgb
    triangles=[]
    shades=[]
    depths=[]
    for idx,(label,part) in enumerate(parts):
        if mode=='inside' and label.endswith('upper'):continue
        verts,faces=meshes[label]
        xyz=verts.copy()
        if mode=='explode':
            xyz[:,0]+=(-16 if label.endswith('lower') else 16)
            xyz[:,2]+=(idx//2)*7
        projected=np.column_stack((xyz[:,2]+.32*xyz[:,1],xyz[:,0]+.4*xyz[:,1]))
        tri=xyz[faces]
        normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-10)
        lighting=.55+.45*np.abs(normals @ np.array([.3,.8,.5]))
        base=np.array(to_rgb(colors[idx//2] if mode!='inside' else '#bd9665'))
        triangles.extend(projected[faces]);shades.extend(np.clip(lighting[:,None]*base,0,1))
        depths.extend(tri[:,:,1].mean(axis=1)+.4*tri[:,:,0].mean(axis=1))
    order=np.argsort(depths)
    ax.add_collection(PolyCollection(np.array(triangles)[order],facecolors=np.array(shades)[order],edgecolors='none',antialiased=False))
    ax.set_facecolor('#111820');ax.set_axis_off();ax.set_aspect('equal')
    ax.set_xlim(-15,345);ax.set_ylim(-48,48)
    title={'assembled':'ASSEMBLED  /  300 mm','explode':'SPLIT SHELLS  /  10 PRINTABLE PARTS','inside':'INTERNAL CAVITIES  /  HARDWARE PLACEHOLDERS'}[mode]
    ax.set_title(title,color='#d5e6ec',fontsize=12,pad=5)
for i,mode in enumerate(['assembled','explode','inside']):draw(fig.add_subplot(3,1,i+1),mode)
fig.text(.06,.035,'Camera aperture at tip  |  Thumb button + microphone at grip  |  Battery/PCB placeholders\nPrototype only: verify actual electronics, fasteners, clearances and camera field of view before printing.',color='#b9cbd1',fontsize=10)
fig.subplots_adjust(left=.01,right=.99,bottom=.08,top=.93,hspace=.02)
fig.savefig(OUT/'wand_preview.png',dpi=160,facecolor=fig.get_facecolor())
plt.close(fig)
print(json.dumps({'output':str(OUT),'parts':len(parts),'validated':checks},indent=2))
