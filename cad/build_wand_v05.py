"""V0.5: organic silhouette refinement + real battery-bay test coupons.

Not a completed electronic assembly. No implied camera/FPC or custom PCB approval.
"""
from pathlib import Path
import math,json,zipfile,hashlib
import build123d as b
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from wand_render import tessellate,render
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'cad/v05';OUT.mkdir(parents=True,exist_ok=True)
# Wide battery-study parameters; the primary silhouette scales the grip back to 22mm.
PROFILE=[(0,3.7),(1,6.6),(4,9.6),(10,11.6),(18,12.5),(36,12.5),(56,12.5),(68,11.6),(84,9.8),(103,7.9),(127,6.2),(162,4.9),(204,4.0),(247,3.3),(288,2.65),(321,2.2),(338,2.0)]
def center(z):
 t=z/340
 return (1.8*math.sin(math.pi*z/140)*math.exp(-z/300)+9*t*t-3.5*math.sin(math.pi*t)**2,.7*math.sin(math.pi*z/175))
def rot(z):return math.radians(9*math.sin((z-62)/78)) if z>62 else 0
def build_outer(grip_scale=1):
 profiles=[]
 for z,nominal_r in PROFILE:
  # Preserve a 22mm primary silhouette. The wider battery trial is separate.
  blend=1 if z<=56 else max(0,(127-z)/(127-56))
  r=nominal_r*(1+(grip_scale-1)*blend)
  x,y=center(z);ang=rot(z);fade=math.exp(-((z-53)/72)**2)
  points=[]
  for theta in np.linspace(0,2*math.pi,48,endpoint=False):
   wav=1+fade*(.018*math.sin(3*theta+.013*z)+.012*math.cos(5*theta-.008*z))
   xx=r*wav*math.cos(theta);yy=r*(.8+.15*(z/340))*wav*math.sin(theta)
   points.append((xx*math.cos(ang)-yy*math.sin(ang),xx*math.sin(ang)+yy*math.cos(ang)))
  wire=b.Spline(*points,periodic=True)
  profiles.append(b.Pos(x,y,z)*b.make_face(wire))
 shape=b.loft(profiles)
 cx,cy=center(338)
 shape+=b.Pos(cx,cy,338)*b.Sphere(2)
 assert shape.is_valid and len(shape.solids())==1
 return shape
outer=build_outer(1)
slim_outer=build_outer(.86)
assert slim_outer.bounding_box().size.X<22.2

def placed_box(size,origin,angle=0):return b.Pos(*origin)*b.Rot(0,angle,0)*b.Box(*size)
def volume(shape):return float(sum(s.volume for s in shape.solids()))
def outside(shape,container):return volume(shape-container)
# The referenced battery is unchanged: 36 x 19.6 x 5.2mm, not a fictitious mini cell.
zbat=37.2;cx,cy=center(zbat)
slope=(center(zbat+.05)[0]-center(zbat-.05)[0])/.1
angle=math.degrees(math.atan(slope));origin=(cx,cy,zbat)
battery=placed_box((19.6,5.2,36),origin,angle)
battery_clearance=placed_box((20.0,5.6,36.4),origin,angle)
cavity_local=b.Box(20.4,6.6,38)
cavity_local=b.fillet(cavity_local.edges().filter_by(b.Axis.Z),.5)
cavity=b.Pos(*origin)*b.Rot(0,angle,0)*cavity_local
# Offset the complete cavity: containment tests a minimum 1.2mm wall, not a nominal diameter.
wall_envelope=b.offset(cavity,amount=1.2)
checks={'battery_in_cavity_outside_mm3':outside(battery,cavity),'battery_plus_0_2mm_each_face_outside_cavity_mm3':outside(battery_clearance,cavity),'cavity_with_1_2mm_wall_outside_outer_mm3':outside(wall_envelope,outer)}
for name,value in checks.items():assert value<.001,(name,value)
shell=outer-cavity
assert shell.is_valid and len(shell.solids())==1
# A study envelope, not a manufactured PCB: keep it separate from functional claims.
zpcb=89;px,py=center(zpcb)
custom_board_study=placed_box((9.4,3.2,34),(px,py,zpcb))
board_envelope_outside_mm3=outside(custom_board_study,outer)
# No cavity is cut for this unselected custom PCB; no arbitrary camera window is drawn.

exports=[]
def export(name,shape,print_orientation=None,stage='reference'):
 assert shape.is_valid and len(shape.solids())==1,name
 if print_orientation is not None:
  shape=print_orientation*shape
  bb=shape.bounding_box();shape=b.Pos(-bb.min.X,-bb.min.Y,-bb.min.Z)*shape
 b.export_stl(shape,OUT/(name+'.stl'),tolerance=.04,angular_tolerance=.12)
 mesh=trimesh.load_mesh(OUT/(name+'.stl'))
 # OCCT sphere poles can emit a zero-area triangle; remove only degeneracies,
 # never fill a hole or fabricate a closing face, and reload the final export.
 keep=mesh.nondegenerate_faces();removed=int((~keep).sum())
 if removed:
  mesh.update_faces(keep);mesh.remove_unreferenced_vertices()
  mesh.export(OUT/(name+'.stl'))
  mesh=trimesh.load_mesh(OUT/(name+'.stl'))
 row={'file':name+'.stl','removed_zero_area_triangles':removed,'stage':stage,'watertight':bool(mesh.is_watertight),'positive_volume':bool(mesh.volume>0),'components':len(mesh.split()),'bounds_mm':mesh.extents.tolist()}
 assert row['watertight'] and row['positive_volume'] and row['components']==1,row
 if stage=='battery-fit-coupon':assert max(mesh.extents)<100
 exports.append(row)
export('wand_v05_primary_SLIM22_SOLID_APPEARANCE_REFERENCE_340mm',slim_outer)
export('wand_v05_WIDE_BATTERY_STUDY_ONLY_340mm',outer)
old_reference=OUT/'wand_v05_outer_SOLID_APPEARANCE_REFERENCE_340mm.stl'
if old_reference.exists():old_reference.unlink()
# Keep the sealed hollow study as STEP, not an unusable whole-body print STL.
failed_reference=OUT/'wand_v05_battery_bay_LAYOUT_REFERENCE_340mm.stl'
if failed_reference.exists():failed_reference.unlink()
# Short coupons verify the retained battery physically without printing another whole shell.
part=shell & (b.Pos(0,0,37.5)*b.Box(90,90,55))
for name,yy,angle_x in [('lower',cy-30,-90),('upper',cy+30,90)]:
 half=part & (b.Pos(0,yy,170)*b.Box(90,60,350))
 export('battery_fit_coupon_'+name,half,b.Rot(angle_x,0,0),'battery-fit-coupon')
dummy=b.Box(19.6,5.2,36)
export('battery_DIMENSION_DUMMY_DO_NOT_USE_AS_CELL',dummy,b.Rot(90,0,0),'battery-fit-coupon')
b.export_step(slim_outer,OUT/'wand_v05_outer_APPEARANCE.step')
b.export_step(b.Compound([shell,battery,custom_board_study]),OUT/'wand_v05_battery_and_custom_board_STUDY.step')
report={'version':'v0.5','stage':'appearance refinement and battery-only fit study; not a functional enclosure','length_mm':340,'outer_bounds_mm':[outer.bounding_box().size.X,outer.bounding_box().size.Y,outer.bounding_box().size.Z],'tip_cap_radius_mm':2,'battery_reference_mm':[19.6,5.2,36],'battery_reference_capacity_mAh':350,'battery_cavity_mm':[20.4,6.6,38],'minimum_tested_battery_cavity_wall_mm':1.2,'battery_each_face_additional_clearance_test_mm':.2,'geometric_checks':checks,'custom_board_study_only_mm':[9.4,3.2,34],'custom_board_study_outside_outer_mm3':board_envelope_outside_mm3,'custom_board_is_real_selected_part':False,'full_electronics_fit_verified':False,'camera_and_fpc_verified':False,'stl_files':exports,'remaining_requirements':{'battery':'candidate geometry with 1.2mm wall passed; connector/protection/swelling/charging not qualified','camera':'required; location, FPC and optical solution unresolved; no pretend window','audio':'required; mic and acoustic routing unresolved','controller':'requires fresh hardware layout; custom-board reserve is not a built PCB','button':'required; hidden control position not finalized','vibration_and_indicator':'required; placement and drive not finalized','charging_and_power':'required; no validated power path or external charging port','fasteners_and_service':'required; full enclosure split/retention deferred pending silhouette approval'},'not_verified':['physical print','physical cell and connector fit','electrical or battery safety','camera optical view and FPC','manufacturable custom PCB','full enclosure fixation and service','firmware and Home Assistant operation']}
slim_wall_intrusion=outside(wall_envelope,slim_outer)
assert slim_wall_intrusion>.001
report['primary_silhouette_bounds_mm']=[slim_outer.bounding_box().size.X,slim_outer.bounding_box().size.Y,slim_outer.bounding_box().size.Z]
report['battery_study_outer_bounds_mm']=report.pop('outer_bounds_mm')
report['primary_slim_retained_battery_reference_fits_with_1_2mm_wall']=False
report['battery_wall_envelope_outside_primary_slim_mm3']=slim_wall_intrusion
report['wide_battery_study_is_primary_design']=False
report['remaining_requirements']['battery']='22mm primary does not fit this candidate with wall allowance; a separate 25.6mm trial passes geometry only, not adopted as primary'
(OUT/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

font=next(p for p in [Path('/System/Library/Fonts/PingFang.ttc'),Path('/System/Library/Fonts/Supplemental/Songti.ttc')] if p.exists());fp=FontProperties(fname=str(font))
v,f=tessellate(slim_outer,.1);base=[(v,f,'#765035')]
cut=shell & (b.Pos(0,cy-30,170)*b.Box(90,60,350))
cut_objects=[(*tessellate(cut,.15),'#89654a'),(*tessellate(battery,.15),'#d5af51'),(*tessellate(custom_board_study,.15),'#96a5ae')]
fig=plt.figure(figsize=(15,12),facecolor='#f4efe6')
def text(x,y,t,size=12,**kw):return fig.text(x,y,t,fontproperties=fp,fontsize=size,color='#5e4936',**kw)
text(.05,.953,'V0.5  /  保持22mm细轮廓，不用硬件把它撑粗',25)
text(.05,.91,'去掉缠绕凸纹，改用非对称截面、自然扭转和圆润收尾；没有镜头鼓包。',13)
ax=fig.add_axes([.04,.73,.92,.14]);render(ax,base,(-8,350),(-18,23))
text(.05,.866,'主推外形：340mm，握柄约22mm；电池仍是要求，但此轮廓尚未装机。')
ax=fig.add_axes([.04,.56,.92,.14]);render(ax,base,(-8,350),(-18,23),angle=75)
text(.05,.702,'侧向：连续变细，无圆筒手柄分界；末端改为2mm半径圆头。')
ax=fig.add_axes([.04,.31,.57,.21]);render(ax,base,(-5,133),(-18,23),angle=23)
text(.05,.527,'主推握柄放大：保留细轮廓，不恢复外凸镜头仓。')
text(.66,.50,'电池没有取消，也不能硬塞。\n\n下方是另做的25.6mm加宽试验，\n不是上方22mm模型的内部。\n金色是候选电池，灰色仅为板卡包络。\n\n相机、充电和整机固定尚未解决。',11,va='top',linespacing=1.7)
ax=fig.add_axes([.04,.105,.70,.17]);render(ax,cut_objects,(-5,130),(-18,23))
text(.05,.285,'独立电池试验：25.6mm轮廓通过壳壁检查；未采用它替换上面的细版。')
text(.05,.057,'交付：细版STEP/STL + 独立电池试装小件；没有整机适配或实物打印通过的承诺。',11)
fig.savefig(OUT/'wand_v05_refinement_and_battery_zh.png',dpi=160,facecolor=fig.get_facecolor());plt.close(fig)
# An honest same-scale silhouette comparison, without lighting disguising dimensions.
old=b.import_step(ROOT/'cad/v04/wand_v04_APPEARANCE_ONLY.step');vo,fo=tessellate(old,.16)
fig=plt.figure(figsize=(15,5.5),facecolor='#f4efe6');text(.05,.91,'V0.4 → V0.5  /  同尺度对照，保持约22mm',22)
ax=fig.add_axes([.04,.50,.92,.23]);render(ax,[(vo,fo,'#9f9b94')],(-8,350),(-18,23));text(.05,.76,'V0.4：约22mm，少量凸起枝纹')
ax=fig.add_axes([.04,.15,.92,.23]);render(ax,base,(-8,350),(-18,23));text(.05,.41,'V0.5主推：仍约22mm；撤掉凸纹，调整曲线、截面和圆头')
text(.05,.05,'两版均未完成整机适配。另附的25.6mm电池试验是独立研究，不替换主推外形。',10)
fig.savefig(OUT/'v04_v05_same_scale.png',dpi=150,facecolor=fig.get_facecolor());plt.close(fig)
print(json.dumps({'output':str(OUT),'checks_in_separate_wide_battery_trial':checks,'stl_count':len(exports),'primary_slim_bounds_mm':report['primary_silhouette_bounds_mm'],'separate_battery_study_bounds_mm':report['battery_study_outer_bounds_mm'],'battery_wall_envelope_outside_primary_slim_mm3':slim_wall_intrusion},ensure_ascii=False,indent=2))
