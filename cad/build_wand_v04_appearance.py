"""V0.4: silhouette-first appearance CAD, not a fitted electronic enclosure."""
from pathlib import Path
import math,json,zipfile
import build123d as b
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.colors import to_rgb
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'cad/v04';OUT.mkdir(parents=True,exist_ok=True)
P=[(0,6.6),(.9,8.2),(4,9.4),(12,10.6),(23,11),(40,10.8),(62,10.2),(80,9.1),(100,7.7),(125,6.1),(165,4.9),(215,3.8),(270,2.9),(315,2.25),(334,1.8),(339,1.2),(340,.45)]
def radius(z):return float(np.interp(z,*zip(*P)))
def center(z):
 t=z/340
 return (-2.7*math.sin(math.pi*t)+6.5*t*t+1.4*math.sin(2*math.pi*t),1.3*math.sin(math.pi*t)+.7*math.sin(2*math.pi*t))
def ellipse_y(z):return .84+.12*(z/340)
profiles=[]
for z,r in P:
 x,y=center(z)
 profiles.append(b.Pos(x,y,z)*b.Rot(0,0,7*math.sin(z/70))*b.Ellipse(r,r*ellipse_y(z)))
body=b.loft(profiles)
# Two irregular low roots die into the taper; no concentric rings or tool-grip ridge.
for start,end,phase,turn,peak in [(7,96,.25,.8,1.1),(18,115,2.75,-.7,.85)]:
 profiles=[]
 for z in np.linspace(start,end,26):
  t=(z-start)/(end-start);ang=phase+turn*t+.13*math.sin(5*t)
  r=radius(z);x,y=center(z)
  localx=(r-.48)*math.cos(ang);localy=(r*ellipse_y(z)-.48)*math.sin(ang)
  rot=math.radians(7*math.sin(z/70));cx=localx*math.cos(rot)-localy*math.sin(rot);cy=localx*math.sin(rot)+localy*math.cos(rot)
  h=.13+peak*math.sin(math.pi*t)**.8
  profiles.append(b.Pos(x+cx,y+cy,float(z))*b.Circle(h))
 body+=b.loft(profiles,ruled=True)
# A shallow, nonperiodic bark scar rather than screw-like texture.
profiles=[]
for z,r in [(31,.15),(35,.65),(42,.95),(48,.7),(53,.12)]:
 x,y=center(z);ang=4.25+.012*(z-31);rr=radius(z)
 profiles.append(b.Pos(x+(rr+.2)*math.cos(ang),y+(rr*ellipse_y(z)+.2)*math.sin(ang),z)*b.Circle(r))
body-=b.loft(profiles,ruled=True)
assert body.is_valid and len(body.solids())==1
b.export_step(body,OUT/'wand_v04_APPEARANCE_ONLY.step')
b.export_stl(body,OUT/'wand_v04_APPEARANCE_ONLY_340mm.stl',tolerance=.035,angular_tolerance=.1)
m=trimesh.load_mesh(OUT/'wand_v04_APPEARANCE_ONLY_340mm.stl')
assert m.is_watertight and m.volume>0 and len(m.split())==1
# Rasterize true triangles; no AI-generated appearance / no hidden layout claims.
v0,f=body.tessellate(.07,.15);vertices=np.array([[p.X,p.Y,p.Z] for p in v0]);faces=np.array(f)
fp=FontProperties(fname='/System/Library/Fonts/PingFang.ttc' if Path('/System/Library/Fonts/PingFang.ttc').exists() else '/System/Library/Fonts/Supplemental/Songti.ttc')
def render(ax,v,f,xlim,ylim,color='#795337',angle=0):
 a=math.radians(angle);v=v.copy();xx=v[:,0].copy();v[:,0]=xx*math.cos(a)-v[:,1]*math.sin(a);v[:,1]=xx*math.sin(a)+v[:,1]*math.cos(a)
 xy=np.column_stack((v[:,2]+.18*v[:,1],v[:,0]+.3*v[:,1]));depth=v[:,1]-.3*v[:,0]-.18*v[:,2]
 width=2000;height=max(200,int(width*(ylim[1]-ylim[0])/(xlim[1]-xlim[0])))
 image=np.zeros((height,width,3))+np.array(to_rgb('#f4efe6'));db=np.full((height,width),-np.inf)
 tris=v[f];norm=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]);vn=np.zeros_like(v)
 for col in range(3):np.add.at(vn,f[:,col],norm)
 vn/=np.maximum(1e-10,np.linalg.norm(vn,axis=1))[:,None]
 light=.46+.54*np.maximum(0,vn[f].mean(axis=1)@np.array([-.25,.85,.42]));colors=np.array(to_rgb(color))*light[:,None]
 for pts,ds,co in zip(xy[f],depth[f],colors):
  p=pts.copy();p[:,0]=(p[:,0]-xlim[0])/(xlim[1]-xlim[0])*(width-1);p[:,1]=(p[:,1]-ylim[0])/(ylim[1]-ylim[0])*(height-1)
  x0=max(0,int(np.floor(p[:,0].min())));x1=min(width-1,int(np.ceil(p[:,0].max())));y0=max(0,int(np.floor(p[:,1].min())));y1=min(height-1,int(np.ceil(p[:,1].max())))
  if x1<x0 or y1<y0:continue
  a,c,d=p;den=(c[1]-d[1])*(a[0]-d[0])+(d[0]-c[0])*(a[1]-d[1])
  if abs(den)<1e-9:continue
  yy,xx=np.mgrid[y0:y1+1,x0:x1+1];w0=((c[1]-d[1])*(xx-d[0])+(d[0]-c[0])*(yy-d[1]))/den;w1=((d[1]-a[1])*(xx-d[0])+(a[0]-d[0])*(yy-d[1]))/den;w2=1-w0-w1
  val=w0*ds[0]+w1*ds[1]+w2*ds[2];sub=db[y0:y1+1,x0:x1+1];mask=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(val>sub);sub[mask]=val[mask];image[y0:y1+1,x0:x1+1][mask]=co
 ax.imshow(image,origin='lower',extent=(*xlim,*ylim));ax.axis('off');ax.set_aspect('equal')
fig=plt.figure(figsize=(15,10),facecolor='#f4efe6')
fig.text(.05,.95,'V0.4  /  先把它做成一根魔杖',fontproperties=fp,fontsize=25,color='#3e3024')
fig.text(.05,.905,'去掉镜头鼓包、圆筒手柄和突变肩部；保留连续收细与轻微自然弯曲。',fontproperties=fp,fontsize=13,color='#77634e')
a=fig.add_axes([.04,.69,.92,.17]);render(a,vertices,faces,(-8,351),(-17,19),angle=0)
fig.text(.05,.855,'新轮廓 · 全长340mm，握柄约22mm级',fontproperties=fp,fontsize=12,color='#594432')
a=fig.add_axes([.04,.47,.92,.17]);render(a,vertices,faces,(-8,351),(-17,19),angle=75)
fig.text(.05,.635,'另一侧 · 非圆截面，少量不规则枝纹，不再绕一圈圈凸环',fontproperties=fp,fontsize=12,color='#594432')
a=fig.add_axes([.04,.16,.57,.27]);render(a,vertices,faces,(-5,135),(-19,19),angle=22)
fig.text(.05,.415,'握柄细节（放大）',fontproperties=fp,fontsize=12,color='#594432')
fig.text(.66,.39,'这张是实际CAD，不是生成效果图。\n\n电池、镜头和主板仍是功能要求；\n本版只研究外形方向，内部未适配。\n\n不承诺原XIAO整板能装进去；\n细长PCB、电池规格和相机位置\n要服从这条轮廓重新设计。',fontproperties=fp,fontsize=12,linespacing=1.75,color='#6d5843',va='top')
fig.text(.05,.065,'外形样件｜STL为实心外观参考，不是可装机壳体，也不是已拆分的打印套件。',fontproperties=fp,fontsize=11,color='#806b56')
fig.savefig(OUT/'wand_v04_silhouette_zh.png',dpi=150,facecolor=fig.get_facecolor())
report={'stage':'appearance CAD only; not a hardware enclosure','length_mm':340,'mesh_bounds_mm':m.extents.tolist(),'watertight':bool(m.is_watertight),'positive_volume':bool(m.volume>0),'components':len(m.split()),'electronics_fit_verified':False,'battery_retained_as_requirement':True,'camera_location_verified':False,'solid_appearance_model_not_split_for_printer':True}
(OUT/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(OUT/'README_ZH.md').write_text('# V0.4 外形方向样件\n\n本版响应对粗握柄和外凸镜头的否定，先重做细长、非圆、渐变和略弯的实际外观CAD。不是用假窗口暗示光学已经解决。\n\n电池没有取消，但当前不含电池仓、相机座或主板固定；原XIAO完整板卡不保证适用，必须重新做硬件布局，必要时使用定制细长PCB。不能把本版称为含电池装机完成版。\n\nSTL为毫米、340mm完整实心外观件；不是已分体打印套件，不建议直接打印整件。STEP可编辑，生成脚本可复现，几何检查见validation.json。\n')
archive=ROOT/'esp-wander-v04-appearance.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in OUT.iterdir():
  if p.is_file():z.write(p,p.name)
 z.write(Path(__file__),'source/'+Path(__file__).name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print(json.dumps({'zip':str(archive),'bytes':archive.stat().st_size,'preview':str(OUT/'wand_v04_silhouette_zh.png'),'validation':report},ensure_ascii=False,indent=2))
