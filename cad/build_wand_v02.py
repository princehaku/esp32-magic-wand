"""V0.2 organic wooden camera wand. Original design, not a film prop replica."""
from pathlib import Path
import math,json,zipfile
import build123d as b
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'cad/v02';OUT.mkdir(parents=True,exist_ok=True)
A=(b.Align.CENTER,b.Align.CENTER,b.Align.MIN)
PROFILE=[(0,9),(5,11),(15,12.4),(32,13.8),(48,14),(64,12.8),(82,11.2),(98,9),(112,7.4),(135,6.5),(170,5.7),(210,4.8),(250,4.2),(278,4.4),(300,5.2),(315,6),(320,6)]
def rad(z):return float(np.interp(z,[p[0] for p in PROFILE],[p[1] for p in PROFILE]))
def center(z):return (1.0*math.sin(z/70)*min(z/80,1),.7*math.sin(z/60))
def section(z,r=None,x=None,y=None):
 cx,cy=center(z)
 return b.Pos(cx if x is None else x,cy if y is None else y,z)*b.Circle(rad(z) if r is None else r)
body=b.loft([section(z,r) for z,r in PROFILE],ruled=True)
# Low-relief root tendrils, sinking smoothly into the grip.
for branch,phase in enumerate([0,2.1,4.2]):
 profiles=[]
 for z in np.linspace(4+branch*3,115-branch*5,26):
  t=(z-4)/(111)
  angle=phase+1.9*t+.18*math.sin(t*5+branch)
  radius=rad(z)-.4
  x,y=center(z)
  thickness=.18+1.7*math.sin(math.pi*max(0,min(1,t)))**.6
  profiles.append(section(float(z),thickness,x+radius*math.cos(angle),y+radius*math.sin(angle)))
 root=b.loft(profiles,ruled=True)
 body+=root
# Fine shallow grain grooves taper toward shaft, not mechanical rings.
for phase in [.7,2.8,4.9]:
 profiles=[]
 for z in np.linspace(14,281,46):
  angle=phase+.9*z/280+.12*math.sin(z/45)
  x,y=center(z);r=rad(z)+.14
  profiles.append(section(float(z),.42,x+r*math.cos(angle),y+r*math.sin(angle)))
 body-=b.loft(profiles,ruled=True)
# Continuous wiring channel following the subtle curved centerline.
body-=b.loft([section(z,2.5) for z in [6,80,112,170,230,285,305,321]],ruled=True)
# Compact placeholder cavities, deliberately no bulky head for a large camera PCB.
body-=b.Pos(0,0,12)*b.Box(15,17,57,align=A)
body-=b.Pos(0,0,74)*b.Box(15,10,29,align=A)
x,y=center(304)
body-=b.Pos(x,y,304)*b.Cylinder(4.5,14,align=A)
x,y=center(318)
body-=b.Pos(x,y,318)*b.Cylinder(2.8,4,align=A)
# Recessed thumb control near top of handle; screwless exterior concept.
body-=b.Pos(0,10,91)*b.Rot(90,0,0)*b.Cylinder(2.4,12)
for z in [99,102]:body-=b.Pos(0,10,z)*b.Rot(90,0,0)*b.Cylinder(.6,12)
assert body.is_valid
assert len(body.solids())==1
b.export_step(body,OUT/'wand_v02_assembled.step')
b.export_stl(body,OUT/'wand_v02_reference_DO_NOT_PRINT.stl',tolerance=.06,angular_tolerance=.18)
parts=[]
for i,(z0,z1) in enumerate([(0,80),(80,160),(160,240),(240,320)],1):
 seg=body & (b.Pos(0,0,(z0+z1)/2)*b.Box(80,80,z1-z0))
 for side,y in [('front',25),('back',-25)]:
  part=seg & (b.Pos(0,y,160)*b.Box(80,50,322))
  assert part.is_valid and len(part.solids())==1,(i,side,len(part.solids()))
  label=f'segment_{i:02d}_{side}'
  printed=b.Rot(90 if side=='front' else -90,0,0)*part
  bb=printed.bounding_box();printed=b.Pos(-bb.min.X,-bb.min.Y,-bb.min.Z)*printed
  b.export_stl(printed,OUT/(label+'.stl'),tolerance=.06,angular_tolerance=.18)
  parts.append((label,part))
checks=[]
for label,part in parts:
 mesh=trimesh.load_mesh(OUT/(label+'.stl'))
 row={'part':label,'watertight':bool(mesh.is_watertight),'positive_volume':bool(mesh.volume>0),'components':len(mesh.split()),'size_mm':np.round(mesh.extents,2).tolist()}
 assert row['watertight'] and row['positive_volume'] and row['components']==1,row
 assert max(mesh.extents)<100
 checks.append(row)
(OUT/'validation.json').write_text(json.dumps({'length_mm':320,'parts':checks},indent=2))
# Render with per-triangle depth and diffuse shading from the real CAD geometry.
fig,axes=plt.subplots(3,1,figsize=(16,10),facecolor='#171613')
fig.suptitle('ESP WANDER  /  WOODLAND WAND  V0.2',color='#e9d9b5',fontsize=23,fontweight='bold',y=.97)
meshes=[]
for label,part in parts:
 v,f=part.tessellate(.14,.22)
 meshes.append((label,np.array([[p.X,p.Y,p.Z] for p in v]),np.array(f)))
for ax,mode in zip(axes,['assembled','detail','inside']):
 polygons=[];colors=[];depth=[]
 for label,v,f in meshes:
  if mode=='inside' and label.endswith('front'):continue
  xyz=v.copy()
  tri=xyz[f]
  normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
  vertex_normals=np.zeros_like(xyz)
  for corner in range(3):np.add.at(vertex_normals,f[:,corner],normals)
  vertex_normals/=np.maximum(np.linalg.norm(vertex_normals,axis=1)[:,None],1e-10)
  lighting_normals=vertex_normals[f].mean(axis=1)
  light=.48+.52*np.maximum(0,lighting_normals@np.array([.2,.9,.38]))
  # Warm wood variation follows geometry, not arbitrary fantasy hardware.
  tone=.91+.09*np.sin(tri[:,:,2].mean(axis=1)*.15+tri[:,:,0].mean(axis=1)*1.1)
  base=np.array(to_rgb('#96613b' if mode!='inside' else '#b58a58'))
  color=np.clip(base*light[:,None]*tone[:,None],0,1)
  xy=np.column_stack((xyz[:,2]+.32*xyz[:,1],xyz[:,0]+.38*xyz[:,1]))
  polygons.extend(xy[f]);colors.extend(color);depth.extend(tri[:,:,1]-.38*tri[:,:,0]-.32*tri[:,:,2])
 # True per-pixel depth buffer, avoiding painter-sort errors on long CAD faces.
 xmin,xmax,ymin,ymax=(-5,125,-22,22) if mode=='detail' else (-10,330,-24,24)
 width=2000;height=int(width*(ymax-ymin)/(xmax-xmin))
 image=np.empty((height,width,3));image[:]=np.array(to_rgb('#171613'))
 zbuf=np.full((height,width),-np.inf)
 for polygon,color,ds in zip(polygons,colors,depth):
  pts=polygon.copy();pts[:,0]=(pts[:,0]-xmin)/(xmax-xmin)*(width-1);pts[:,1]=(pts[:,1]-ymin)/(ymax-ymin)*(height-1)
  x0=max(0,int(np.floor(pts[:,0].min())));x1=min(width-1,int(np.ceil(pts[:,0].max())))
  y0=max(0,int(np.floor(pts[:,1].min())));y1=min(height-1,int(np.ceil(pts[:,1].max())))
  if x1<x0 or y1<y0:continue
  a,bp,c=pts;den=(bp[1]-c[1])*(a[0]-c[0])+(c[0]-bp[0])*(a[1]-c[1])
  if abs(den)<1e-8:continue
  yy,xx=np.mgrid[y0:y1+1,x0:x1+1]
  w0=((bp[1]-c[1])*(xx-c[0])+(c[0]-bp[0])*(yy-c[1]))/den
  w1=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;w2=1-w0-w1
  depths_here=w0*ds[0]+w1*ds[1]+w2*ds[2]
  window=zbuf[y0:y1+1,x0:x1+1]
  mask=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(depths_here>window)
  window[mask]=depths_here[mask];image[y0:y1+1,x0:x1+1][mask]=color
 ax.imshow(image,origin='lower',extent=(xmin,xmax,ymin,ymax),interpolation='bilinear')
 ax.set_aspect('equal');ax.axis('off');ax.set_facecolor('#171613')
 if mode=='detail':ax.set_xlim(-5,125);ax.set_ylim(-22,22)
 else:ax.set_xlim(-10,330);ax.set_ylim(-24,24)
 ax.set_title({'assembled':'SLENDER SILHOUETTE  /  320 mm  /  CONCEALED CAMERA AT TIP','detail':'GRIP DETAIL  /  ORGANIC ROOT RELIEF + SUBTLE GRAIN','inside':'INTERNAL VIEW  /  COMPACT HARDWARE PLACEHOLDERS'}[mode],color='#ccb990',fontsize=11)
fig.text(.055,.035,'Original woodland-inspired design; not a replica. Actual CAD render.\nV0.2 appearance prototype: electronics fit, fastening, lens field of view and print tolerances are not yet validated.',color='#b6a890',fontsize=10)
fig.subplots_adjust(left=.03,right=.97,top=.92,bottom=.1,hspace=.15)
fig.savefig(OUT/'wand_v02_preview.png',dpi=160,facecolor=fig.get_facecolor())
print(json.dumps({'output':str(OUT),'mesh_checks':checks},indent=2))
