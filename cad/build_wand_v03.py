"""V0.3 battery-equipped engineering prototype; mm; no physical fit claim."""
from pathlib import Path
import json,math,zipfile
import build123d as b
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'cad/v03';OUT.mkdir(parents=True,exist_ok=True)
A=(b.Align.CENTER,b.Align.CENTER,b.Align.MIN)
PROFILE=[(0,12),(4,14),(12,16),(50,16),(92,16),(105,15.8),(112,14),(120,8),(132,7.5),(165,6.5),(205,5.5),(255,4.3),(310,3.3),(350,2.8)]
def rad(z):return float(np.interp(z,*zip(*PROFILE)))
def box(x,y,z,z0,y0=0):return b.Pos(0,y0,z0)*b.Box(x,y,z,align=A)
def cyl(r,h,z=0,x=0,y=0):return b.Pos(x,y,z)*b.Cylinder(r,h,align=A)
def across(r,h,x,z,y):return b.Pos(x,y,z)*b.Rot(90,0,0)*b.Cylinder(r,h)
body=b.loft([b.Pos(0,0,z)*b.Circle(r) for z,r in PROFILE],ruled=True)
# Natural root relief; no separate camera barrel at thin tip.
for phase in [0,2.1,4.3]:
 profiles=[]
 for z in np.linspace(7,116,25):
  t=(z-7)/109;ang=phase+1.3*t+.12*math.sin(t*5)
  r=rad(z)-.6;th=.2+1.15*math.sin(math.pi*t)**.6
  profiles.append(b.Pos(r*math.cos(ang),r*math.sin(ang),float(z))*b.Circle(th))
 body+=b.loft(profiles,ruled=True)
# Camera root pod is part of the grip, not an oversized wand-tip cylinder.
pod=b.loft([b.Pos(0,y,z)*b.Circle(r) for z,y,r in [(102,7,4),(108,10,7),(115,12,9),(123,12,9),(128,12,6)]],ruled=True)
body+=pod
for phase in [.6,2.7,4.8]:
 profiles=[]
 for z in np.linspace(8,320,48):
  angle=phase+.7*z/320+.1*math.sin(z/43);r=rad(z)+.12
  profiles.append(b.Pos(r*math.cos(angle),r*math.sin(angle),float(z))*b.Circle(.32))
 body-=b.loft(profiles,ruled=True)
# Separate battery and electronics compartments.
battery_cavity=box(24,17,42,10,-1)
battery_cavity=b.fillet(battery_cavity.edges().filter_by(b.Axis.Z),2.5)
board_cavity=box(22.4,18.4,34,67)
board_cavity=b.fillet(board_cavity.edges().filter_by(b.Axis.Z),1.8)
body-=battery_cavity
body-=board_cavity
body-=box(7,9,18,51,-1)
body-=box(9,11,13,98,3)
# Vibration-motor pocket and a separate driver reserve behind the thumb control.
body-=across(5.4,4.2,0,59,-6.8)
body-=box(14,6,10,60,-1)
# Side indicator, including a lead route into the electronics compartment.
body-=b.Pos(-14,0,104)*b.Rot(0,90,0)*b.Cylinder(1.65,12)
body-=b.Pos(-5,0,104)*b.Rot(0,90,0)*b.Cylinder(1.2,18)
# Short camera-routing corridor, not a hundreds-of-mm DVP cable through the shaft.
body-=b.loft([b.Pos(0,y,z)*b.Circle(r) for z,y,r in [(94,1,3),(104,5,3),(112,10,3),(117,12,3)]],ruled=True)
body-=cyl(7.5,8,115,0,12)
body-=cyl(4.1,7,122,0,12)
# Thumb button side, sound apertures, charge port and rear switch opening.
body-=across(3,12,0,59,14)
body-=across(4.3,11.5,0,59,5.75)
for x in [-2,0,2]:body-=across(.7,13,x,95,14)
# No fake side USB port: factory USB faces axially in this orientation.
# V0.3 charging requires the removable top shell to be opened.
body-=b.Pos(0,14,6)*b.Box(8,10,3.2)
body-=b.Pos(0,7,6)*b.Box(8,7,4)
body-=cyl(2.5,10,5)
body-=across(1.7,13,0,6,6.5)
# Positive supporting ledges, touching trays without penetrating their volume.
for x in [-8,8]:
 body+=b.Pos(x,-7.9,31)*b.Box(3,3.6,35)
 body+=b.Pos(x,-9.1,84)*b.Box(3,.6,20)
# End stops locate the removable trays; opposing shell and soft pads retain them.
for z in [10.5,51.5]:body+=b.Pos(0,-7,z)*b.Box(24,5.4,1)
for z in [68.25,99.75]:body+=b.Pos(0,-8.9,z)*b.Box(22.4,.6,2.5)
# Four M2 seam fasteners; battery lane stays central, screws on the side ribs.
screw_positions=[(-13.4,20),(13.4,55),(-13.4,75),(13.4,102)]
for x,z in screw_positions:
 body-=across(.85,6,x,z,-3)
 body-=across(1.15,18,x,z,9)
 body-=across(2.15,12,x,z,12)
# Segment registration within the two grip shells.
for x in [-12.4,12.4]:
 for y in [-4,4]:body-=cyl(1.1,8,56,x,y)
# Shoulder and shaft butt joints use a hollow sleeve. Shaft has no powered tip module.
JOINTS=[(132,3.65,3.4,1.6,13),(207,2.85,2.6,1.2,11),(282,2.2,1.95,.8,9)]
for joint,socket_r,sleeve_r,bore_r,length in JOINTS:body-=cyl(socket_r,length+1,joint-(length+1)/2)
assert body.is_valid and len(body.solids())==1

# Actual vendor CAD in longitudinal orientation, centered in the electronics bay.
path=ROOT/'research/three-variants/Seeed Studio XIAO-ESP32-S3-Sense.step'
vendor=b.import_step(path);bb=vendor.bounding_box()
vendor=b.Pos(-bb.center().X,-bb.center().Y,-bb.center().Z)*vendor
vendor=b.Pos(0,0,84)*b.Rot(0,90,0)*vendor
# Mechanical proxy for the referenced 2750 battery: connector/foam remains separate.
battery=b.Pos(0,-1,31)*b.Box(19.6,5.2,36)
# Reference camera-head proxy only; FPC/heatsink complete envelope still unverified.
camera=b.Pos(0,12,119.6)*b.Box(8.5,8.5,5.2)
motor=across(5,2.7,0,59,-6.8)
driver=b.Pos(0,-1,65)*b.Box(12,4,8)
power_switch=b.Pos(0,13,6)*b.Box(6,4,3)
indicator=b.Pos(-14,0,104)*b.Rot(0,90,0)*b.Cylinder(1.5,4)
# Removable battery U-tray and main-board cradle (no pressure on cell faces).
tray=b.Pos(0,-5.5,31)*b.Box(23,1.2,40)
for x in [-10.9,10.9]:tray+=b.Pos(x,-1.2,31)*b.Box(1.2,7.4,40)
for z in [11.6,50.4]:tray+=b.Pos(0,-1.2,z)*b.Box(23,7.4,1.2)
# Clearance slots accept a narrow reusable strap; do not crush the pouch cell.
for z in [20,42]:tray-=b.Pos(0,-5.5,z)*b.Box(15,3,2.2)
cradle=b.Pos(0,-8.2,84)*b.Box(21,1.2,29)
for x in [-10,10]:cradle+=b.Pos(x,-3.8,84)*b.Box(1.2,7.6,29)
for z in [70.1,97.9]:cradle+=b.Pos(0,-3.8,z)*b.Box(21,7.6,1.2)
# Camera holder uses square pocket; thin corners require a fit coupon.
holder=cyl(7.15,6.2,116.1,0,12)-box(9.1,9.1,6.4,116,12)
# A simple plunger; stem + cap retained by assembled shell, exact switch unselected.
button=across(2.6,5,0,59,13.5)+across(4,1.2,0,59,10.7)

# Check actual imported board and candidate battery against actual shell and trays.
def volume(shape):return sum(s.volume for s in shape.solids())
def interference(a,c):return float(volume(a & c))
checks={'shell_battery_mm3':interference(body,battery),'shell_official_board_mm3':interference(body,vendor),'shell_camera_proxy_mm3':interference(body,camera),'tray_battery_mm3':interference(tray,battery),'cradle_official_board_mm3':interference(cradle,vendor),'holder_camera_proxy_mm3':interference(holder,camera),'shell_tray_mm3':interference(body,tray),'shell_cradle_mm3':interference(body,cradle),'shell_camera_holder_mm3':interference(body,holder)}
checks['shell_thumb_plunger_mm3']=interference(body,button)
for name,component in [('motor',motor),('driver_reserve',driver),('switch_reserve',power_switch),('indicator',indicator)]:checks['shell_'+name+'_mm3']=interference(body,component)
for name,left,right in [('motor_driver',motor,driver),('driver_plunger',driver,button),('driver_board',driver,vendor),('motor_battery',motor,battery)]:checks[name+'_mm3']=interference(left,right)
minimum_socket_wall=min(min(rad(z) for z in np.linspace(joint-(length+1)/2,joint+(length+1)/2,25))-socket_r for joint,socket_r,sleeve_r,bore_r,length in JOINTS)
assert minimum_socket_wall>1.2
for name,val in checks.items():assert val<.001,(name,val)

# Export independently printable shells <= 80mm long.
parts=[]
for name,z0,z1 in [('grip_rear',0,60),('grip_front_camera',60,132),('shaft_1',132,207),('shaft_2',207,282),('shaft_3',282,350)]:
 segment=body & box(90,90,z1-z0,z0)
 for side,y in [('upper',25),('lower',-25)]:
  part=segment & (b.Pos(0,y,175)*b.Box(90,50,352))
  assert part.is_valid and len(part.solids())==1,(name,side,len(part.solids()))
  parts.append((name+'_'+side,part,'shell'))
parts += [('battery_tray',tray,'tray'),('mainboard_cradle',cradle,'tray'),('camera_holder_trial',holder,'camera'),('thumb_plunger_trial',button,'button')]
# Hollow glue-in shaft connector, print three copies.
for index,(joint,socket_r,sleeve_r,bore_r,length) in enumerate(JOINTS,1):
 sleeve=cyl(sleeve_r,length)-cyl(bore_r,length+2,-1)
 parts.append((f'shaft_sleeve_{index:02d}_print_1',sleeve,'connector'))
pin=cyl(1,7.6)
parts.append(('grip_alignment_pin_print_4',pin,'connector'))
# All exported meshes are put on the build plate.
meshchecks=[]
for name,part,kind in parts:
 assert part.is_valid and len(part.solids())==1,(name,'invalid component')
 if kind=='shell':printed=b.Rot(90 if name.endswith('upper') else -90,0,0)*part
 elif kind=='tray':printed=b.Rot(90,0,0)*part
 elif kind=='button':printed=b.Rot(90,0,0)*part
 else:printed=part
 bb=printed.bounding_box();printed=b.Pos(-bb.min.X,-bb.min.Y,-bb.min.Z)*printed
 b.export_stl(printed,OUT/(name+'.stl'),tolerance=.05,angular_tolerance=.16)
 mesh=trimesh.load_mesh(OUT/(name+'.stl'))
 row={'part':name,'watertight':bool(mesh.is_watertight),'positive_volume':bool(mesh.volume>0),'components':len(mesh.split()),'print_size_mm':np.round(mesh.extents,2).tolist()}
 assert row['watertight'] and row['positive_volume'] and row['components']==1,row
 assert max(mesh.extents)<100,row
 meshchecks.append(row)
b.export_step(body,OUT/'wand_v03_shell_assembled.step')
b.export_step(b.Compound([body,tray,cradle,holder,vendor,battery,camera,motor,driver,power_switch,indicator]),OUT/'wand_v03_layout_with_official_board.step')
# Neutral proxies are NOT print files. Only STL components above are printable.
b.export_step(b.Compound([vendor,battery,camera,motor,driver,power_switch,indicator]),OUT/'reference_electronics_DO_NOT_PRINT.step')
# A camera-center ray test, explicitly not a full FOV acceptance test.
ray_clear=all(12>rad(z)+.5 for z in np.linspace(128.1,350,300))
assert ray_clear
report={'version':'v0.3','units':'mm','length_mm':350,'battery_reference':'Adafruit 2750 / 36x19.6x5.2mm; pouch + connector must be verified','board_reference':'official Seeed downloadable STEP, original camera included conservatively; exact purchased revision not verified','camera_proxy_mm':[8.5,8.5,5.2],'camera_location':'grip-root forward offset, y=12mm, not the thin tip','camera_center_ray_clear_of_shaft':bool(ray_clear),'full_camera_fov_verified':False,'interference_mm3':checks,'printable_stl_types':len(parts),'parts':meshchecks,'not_verified':['physical assembly','exact FPC connector and bend radius','camera complete optical window and view cone','USB alignment on purchased board','actual switch and button travel','battery connector, swelling allowance, temperature and power load','slicing and printing','firmware and home-assistant behavior']}
report['minimum_shaft_socket_wall_nominal_mm']=minimum_socket_wall
report['power_and_layout']={'battery_bay_mm':[24,17,42],'board_bay_mm':[22.4,18.4,34],'driver_reserve_mm':[12,4,8],'motor_proxy_mm':[10,2.7],'switch_proxy_mm':[6,4,3],'charging':'open removable upper shell to access original USB; no unverified external USB alignment'}
(OUT/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

# Render actual meshes with a depth buffer and electronics overlay.
def tess(shape,tol=.18):
 v,f=shape.tessellate(tol,.25)
 return np.array([[p.X,p.Y,p.Z] for p in v]),np.array(f)
shellmeshes=[(n,*tess(p),('#765035' if 'grip' in n else '#805d3f')) for n,p,k in parts if k=='shell']
interiors=[('battery',*tess(battery),'#d7ad39'),('mainboard',*tess(vendor,.25),'#3aa68c'),('camera',*tess(camera),'#4c5366'),('battery_tray',*tess(tray),'#a3a8ad'),('mainboard_cradle',*tess(cradle),'#a3a8ad'),('camera_holder',*tess(holder),'#a3a8ad')]
interiors += [('motor',*tess(motor),'#d4754e'),('driver_reserve',*tess(driver),'#58a4ba'),('switch_reserve',*tess(power_switch),'#707682'),('indicator',*tess(indicator),'#b34748')]
fig,axes=plt.subplots(3,1,figsize=(17,12),facecolor='#f2ede4')
fig.suptitle('ESP WANDER V0.3  /  BATTERY + ELECTRONICS ENCLOSURE',fontsize=21,color='#3b2c21',y=.97)
for ax,mode in zip(axes,['assembled','internals','layout']):
 selected=[row for row in shellmeshes if mode=='assembled' or row[0].endswith('lower')]
 if mode!='assembled':selected+=interiors
 xlim=(-10,365) if mode=='assembled' else (-4,142)
 ylim=(-24,32)
 width=1900;height=int(width*(ylim[1]-ylim[0])/(xlim[1]-xlim[0]))
 bg=np.array(to_rgb('#f2ede4'));image=np.zeros((height,width,3))+bg;depthbuffer=np.full((height,width),-np.inf)
 for label,v,f,color in selected:
  xyz=v.copy()
  # Straight cutaway on the last panel, oblique on the other two.
  shear=.25 if mode!='layout' else 0
  xy=np.column_stack((xyz[:,2]+shear*xyz[:,1],xyz[:,0]+.35*xyz[:,1]))
  tri=xyz[f];depth=tri[:,:,1]-.35*tri[:,:,0]-shear*tri[:,:,2]
  norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);vn=np.zeros_like(xyz)
  for corner in range(3):np.add.at(vn,f[:,corner],norm)
  vn/=np.maximum(np.linalg.norm(vn,axis=1)[:,None],1e-10)
  light=.55+.45*np.maximum(0,vn[f].mean(axis=1)@np.array([.15,.9,.4]))
  colors=np.clip(np.array(to_rgb(color))[None,:]*light[:,None],0,1)
  for poly,co,ds in zip(xy[f],colors,depth):
   pts=poly.copy();pts[:,0]=(pts[:,0]-xlim[0])/(xlim[1]-xlim[0])*(width-1);pts[:,1]=(pts[:,1]-ylim[0])/(ylim[1]-ylim[0])*(height-1)
   x0=max(0,int(np.floor(pts[:,0].min())));x1=min(width-1,int(np.ceil(pts[:,0].max())));y0=max(0,int(np.floor(pts[:,1].min())));y1=min(height-1,int(np.ceil(pts[:,1].max())))
   if x1<x0 or y1<y0:continue
   a,c,d=pts;den=(c[1]-d[1])*(a[0]-d[0])+(d[0]-c[0])*(a[1]-d[1])
   if abs(den)<1e-8:continue
   yy,xx=np.mgrid[y0:y1+1,x0:x1+1];w0=((c[1]-d[1])*(xx-d[0])+(d[0]-c[0])*(yy-d[1]))/den;w1=((d[1]-a[1])*(xx-d[0])+(a[0]-d[0])*(yy-d[1]))/den;w2=1-w0-w1
   value=w0*ds[0]+w1*ds[1]+w2*ds[2];window=depthbuffer[y0:y1+1,x0:x1+1]
   mask=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(value>window)
   window[mask]=value[mask];image[y0:y1+1,x0:x1+1][mask]=co
 ax.imshow(image,origin='lower',extent=(*xlim,*ylim));ax.set_aspect('equal');ax.axis('off')
 ax.set_title({'assembled':'350 mm / slim shaft / forward-offset camera in root of grip','internals':'CUTAWAY: battery (gold) / official XIAO CAD (green) / camera proxy (dark)','layout':'SERVICEABLE GRIP: separate battery tray, board cradle and camera holder'}[mode],fontsize=11,color='#594432')
 if mode=='layout':
  for text,x,y in [('350 mAh battery',31,-19),('board + cradle',84,-19),('camera ->',120,24),('button',59,24)]:
   ax.annotate(text,(x,0 if text!='camera ->' else 12),(x,y),ha='center',fontsize=9,color='#554338',arrowprops={'arrowstyle':'-','color':'#8b745b'})
fig.text(.045,.04,'Engineering prototype: battery is retained. Geometric checks are real, but FPC, physical fit, lens field of view and electronics operation are not yet verified.\nOriginal vendor board STEP is a conservative mechanical reference; no electronics STEP should be printed.',fontsize=10,color='#75614d')
fig.subplots_adjust(left=.03,right=.97,top=.93,bottom=.1,hspace=.12)
fig.savefig(OUT/'wand_v03_battery_layout.png',dpi=160,facecolor=fig.get_facecolor())
print(json.dumps({'output':str(OUT),'stl_types':len(parts),'interference_mm3':checks,'camera_center_ray_clear':bool(ray_clear)},indent=2))
