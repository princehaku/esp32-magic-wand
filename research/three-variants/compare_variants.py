"""Compare three wand concepts against the official XIAO Sense STEP envelope.
Only a conservative geometric-envelope check, NOT hardware/optics acceptance.
"""
from pathlib import Path
import json,math
import build123d as b
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle,Ellipse
from PIL import Image
ROOT=Path(__file__).resolve().parent
shape=b.import_step(ROOT/'Seeed Studio XIAO-ESP32-S3-Sense.step')
bb=shape.bounding_box();dims=[bb.size.X,bb.size.Y,bb.size.Z]
# Put longest assembly dimension along wand; camera retains factory side-facing axis.
normalized=b.Pos(-bb.center().X,-bb.center().Y,-bb.center().Z)*shape
normalized=b.Rot(0,90,0)*normalized
b.export_step(normalized,ROOT/'official_xiao_longitudinal.step')
variants=[{'id':'A','name':'HARRY / NATURAL WOOD','length':350,'grip_od':30,'reference':'harry-reference.jpg','color':'#4d2c1b'},
          {'id':'B','name':'HERMIONE / FINE VINE','length':365,'grip_od':26,'reference':'hermione-reference.jpg','color':'#a18150'},
          {'id':'C','name':'ELDER / KNOTTED WOOD','length':370,'grip_od':34,'reference':'elder-reference.jpg','color':'#65584b'}]
rows=[]
for v in variants:
 # 2 mm radial wall, 0.6 mm each-face assembly clearance.
 transverse=[dims[2]+1.2,dims[1]+1.2]
 required=math.hypot(*transverse)+4
 axial=dims[0]+1.2
 cavity=b.Cylinder((v['grip_od']-4)/2,45)
 # Expanded conservative rectangular envelope, not just loose bounding box comparison.
 envelope=b.Box(transverse[0],transverse[1],axial)
 outside=envelope-cavity
 outsidevol=sum(s.volume for s in outside.solids()) if len(outside.solids()) else 0
 result={**v,'wall_mm':2,'clearance_per_face_mm':.6,'required_od_for_envelope_mm':required,'camera_factory_orientation':'SIDEWAYS - forward optical layout NOT verified','envelope_fit':outsidevol<.001,'outside_envelope_volume_mm3':outsidevol,'inner_diameter_mm':v['grip_od']-4,'official_step_dimensions_mm':dims,'optical_fit':False,'battery_fit':'Unselected; reserve a separate axial compartment, no unverified battery dimensions'}
 rows.append(result)
 b.export_step(b.Compound([normalized,cavity]),ROOT/(v['id']+'_board_and_inner_envelope.step'))
(ROOT/'fit-results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')

fig=plt.figure(figsize=(17,12),facecolor='#f3efe7')
fig.suptitle('ESP WANDER / THREE RESEARCH DIRECTIONS',fontsize=22,fontweight='bold',color='#29221c',y=.975)
fig.text(.045,.945,'LEFT: official product reference     CENTER: proposed silhouette     RIGHT: conservative electronics cross-section',fontsize=10,color='#65584b')
for i,(v,fit) in enumerate(zip(variants,rows)):
 ax=fig.add_axes([.035,.68-i*.285,.23,.23]);im=Image.open(ROOT/v['reference']);im.load();ax.imshow(im);ax.axis('off')
 ax.set_title(v['id']+' / '+v['name'],fontsize=10,color='#392e22')
 ax=fig.add_axes([.29,.68-i*.285,.47,.23]);ax.set_xlim(-12,385);ax.set_ylim(-30,30);ax.set_aspect('equal');ax.axis('off')
 z=np.linspace(0,v['length'],700);grip=v['grip_od']/2
 if v['id']=='A':
  r=np.interp(z,[0,8,25,58,85,118,180,280,350],[10,12,grip,grip*.95,12,7,5.2,3.5,2.8]);bend=.7*np.sin(z/65)
 elif v['id']=='B':
  r=np.interp(z,[0,12,58,100,140,240,365],[9,grip,grip*.95,8.5,6,4,2.7]);bend=.8*np.sin(z/90)
 else:
  r=np.interp(z,[0,25,85,125,200,290,370],[11,12,10,7,5,4,2.9])
  for loc,size,width in [(18,5.5,9),(61,6.2,9),(104,3.2,7),(160,1.9,6),(218,1.5,5),(270,1.2,4)]:r+=size*np.exp(-((z-loc)/width)**2)
  bend=.3*np.sin(z/60)
 ax.fill_between(z,bend-r,bend+r,color=v['color'],edgecolor='#312217',linewidth=.9)
 # Asymmetric shallow wood grain, rather than toy-like mechanical rings.
 for j in range(3):
  zz=np.linspace(8,125 if v['id']!='B' else 165,160)
  rr=np.interp(zz,z,r)
  yy=np.sin(zz/45+j*2.2)*rr*.6
  ax.plot(zz,yy,color='#c5a474' if v['id']=='B' else '#a0805a',alpha=.65,lw=.9)
 # Draw a notional longitudinal board block and distinct battery reserve below.
 ax.add_patch(Rectangle((60,-6),dims[0]+1.2,12,facecolor='#49a29a',alpha=.55,edgecolor='#216f65'))
 ax.text(5,-24,f"L {v['length']} mm  /  GRIP {v['grip_od']} mm  /  TIP 5-6 mm",fontsize=9,color='#4b4035')
 ax.text(65,22,'PCB in grip; forward camera mounting is a separate design gate',fontsize=8,color='#936437')
 ax=fig.add_axes([.79,.68-i*.285,.18,.23]);ax.set_xlim(-20,20);ax.set_ylim(-22,23);ax.set_aspect('equal');ax.axis('off')
 ax.add_patch(Ellipse((0,0),v['grip_od'],v['grip_od'],facecolor='#d4c2aa',edgecolor='#715338'))
 ax.add_patch(Ellipse((0,0),v['grip_od']-4,v['grip_od']-4,facecolor='#f3efe7',edgecolor='#ac9476'))
 tx,ty=dims[2]+1.2,dims[1]+1.2
 ax.add_patch(Rectangle((-tx/2,-ty/2),tx,ty,facecolor='#4fa79f',edgecolor='#205e59',alpha=.8))
 ax.text(0,19,'XIAO SENSE ENVELOPE',ha='center',fontsize=8,color='#392e22')
 ax.text(0,-20,'PASS (envelope only)' if fit['envelope_fit'] else 'FAIL / custom hardware',ha='center',fontsize=9,color='#236b48' if fit['envelope_fit'] else '#ad3d32')
fig.text(.04,.055,'Source images: The Noble Collection (Harry 7005 / Hermione 7021 / Dumbledore 7145). Center silhouettes are original proposals, not movie replicas.',fontsize=9,color='#65584b')
fig.text(.04,.033,'Fit uses the downloaded Seeed official STEP + 0.6 mm per-face clearance + 2 mm wall. Not verified: forward view, FPC, battery, heat, firmware or physical assembly.',fontsize=9,color='#65584b')
fig.savefig(ROOT/'three-versions-and-board-fit.png',dpi=160,facecolor=fig.get_facecolor())
print(json.dumps([{'variant':r['id'],'grip_od_mm':r['grip_od'],'required_od_mm':round(r['required_od_for_envelope_mm'],2),'envelope_fit':r['envelope_fit'],'optical_fit':r['optical_fit']} for r in rows],indent=2))
