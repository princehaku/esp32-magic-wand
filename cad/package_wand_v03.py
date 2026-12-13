from pathlib import Path
import json,zipfile,hashlib,importlib.metadata,textwrap
import numpy as np
import trimesh
import build123d as b
from PIL import Image,ImageDraw,ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.backends.backend_pdf import PdfPages
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'cad/v03'
report=json.loads((D/'validation.json').read_text())
names=[r['part'] for r in report['parts']]
assert len(names)==len(set(names))==18
# Independently re-open every intended artifact; do not sweep in stale outputs.
rows=[]
for name in names:
 p=D/(name+'.stl');mesh=trimesh.load_mesh(p)
 assert mesh.is_watertight and mesh.volume>0 and len(mesh.split())==1,name
 rows.append({'file':'STL/'+p.name,'quantity':4 if name=='grip_alignment_pin_print_4' else 1,'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
assert sum(r['quantity'] for r in rows)==21
# A second, conservative whole-envelope clearance check against exported shell.
shell=b.import_step(D/'wand_v03_shell_assembled.step')
board=b.import_step(ROOT/'research/three-variants/Seeed Studio XIAO-ESP32-S3-Sense.step')
bb=board.bounding_box();board=b.Pos(-bb.center().X,-bb.center().Y,-bb.center().Z)*board
board=b.Pos(0,0,84)*b.Rot(0,90,0)*board;bb=board.bounding_box()
boardbox=b.Pos(bb.center())*b.Box(bb.size.X+.6,bb.size.Y+.6,bb.size.Z+.6)
batterybox=b.Pos(0,-1,31)*b.Box(20.2,5.8,36.6)
clearances={}
for name,shape in [('board_envelope_plus_0_3mm_each_face',boardbox),('battery_envelope_plus_0_3mm_each_face',batterybox)]:
 vol=sum(s.volume for s in (shell & shape).solids());assert vol<.001,(name,vol);clearances[name]=vol
(D/'extra_clearance_checks.json').write_text(json.dumps(clearances,indent=2)+'\n')
# Phone-readable Chinese version of the actual CAD render.
image=Image.open(D/'wand_v03_battery_layout.png').convert('RGB')
fonts=[Path('/System/Library/Fonts/PingFang.ttc'),Path('/System/Library/Fonts/Supplemental/Songti.ttc'),Path('/System/Library/Fonts/STHeiti Light.ttc')]
fontpath=next(p for p in fonts if p.exists())
draw=ImageDraw.Draw(image)
def line(text,y,size=30,x=85):
 font=ImageFont.truetype(str(fontpath),size)
 draw.text((x,y),text,font=font,fill='#514032')
# Cover only title/annotation regions; retain every CAD pixel.
for y0,y1 in [(35,102),(123,187),(610,690),(1160,1240),(1785,1910)]:draw.rectangle((0,y0,2720,y1),fill='#f2ede4')
line('V0.3 含电池魔杖：真实CAD外观与拆盖布局',42,49,350)
line('全长350mm｜握柄约32mm｜细杖尖约5.6mm｜镜头改放握柄前端偏轴位置',128,30,340)
line('拆盖：金色为350mAh候选电池，绿色为完整官方板卡参照，右侧为前视镜头座',619,30,300)
line('分仓与检修：电池托盘、主板托架、振动电机/驱动空间，镜头座固定在上盖内',1170,30,300)
line('已完成STL及几何干涉检查；未完成排线、整幅视场、电气与实体装配验证。',1800,29)
line('图中主板保留原装相机作保守占位，不表示要安装两只相机；布局不等于实物适配通过。',1843,27)
image.save(D/'wand_v03_battery_layout_zh.png')
fp=FontProperties(fname=str(fontpath))
with PdfPages(D/'V03装配说明.pdf') as pdf:
 fig=plt.figure(figsize=(11.7,8.3));ax=fig.add_axes([.025,.03,.95,.94]);ax.imshow(image);ax.axis('off');pdf.savefig(fig);plt.close(fig)
 paragraphs=[
 '电池没有取消：后仓按350mAh、36×19.6×5.2mm候选电池建模，有独立托盘、支承导轨、端挡和束带槽。实际保护板、线缆及插头仍须核对。',
 '内部由尾部向前：开关预留 → 电池托盘 → 按键/振动电机/驱动预留 → XIAO完整板卡及托架 → 握柄前端偏轴相机。细杖身不塞大板和电池。',
 '先打印电池托、板托和前握柄下壳，用实物或绝缘假件试装；相机座和按键件为试验件，未按未知料号承诺通用适配。',
 '18种STL，按标注打印21件。所有外壳分件最长75mm；均已放平，实际是否加支撑和brim须在切片软件中确认。',
 '握柄同侧前后段用定位销点胶拼合，上下壳不要粘死；通过四个螺钉位闭合。拟用M2×12自攻螺钉，必须先验孔径、头型和长度。',
 '杖身分三段，各段上下半壳可粘合，再用对应大小的套筒连接。胶接是试验结构，不能当成已验证耐挥打的成品。',
 '本版打开上盖访问原板USB，没有虚构侧面充电孔。电源开关接法、保护、充电电流和负载峰值仍未验收，不承诺边充边用。',
 '相机仅验证了中心前视光线不撞杖身；完整视场和窗口暗角、排线针序、折弯与信号完整性仍未通过。官方完整板卡CAD中的原装相机只是保守参照。',
 '自动检查：18种STL均水密、正体积、单连通；18项所建模部件干涉为0；额外将板卡和电池外包络每面放大0.3mm，与导出的整装壳体仍无干涉。',
 '完整步骤与限制见PRINT_AND_ASSEMBLY_ZH.md；验证数据与生成源码一起附在包内。未实物试印、未通电、未部署HA或固件。']
 for start in range(0,len(paragraphs),5):
  fig=plt.figure(figsize=(8.3,11.7));fig.text(.07,.94,'V0.3 试装与打印说明',fontproperties=fp,fontsize=19)
  y=.89
  for idx,p in enumerate(paragraphs[start:start+5],start+1):
   lines=textwrap.wrap(f'{idx}. {p}',width=43)
   fig.text(.07,y,'\n'.join(lines),fontproperties=fp,fontsize=11,va='top',linespacing=1.6)
   y-=.025*len(lines)+.025
  assert y>.08,('PDF overflow',y)
  pdf.savefig(fig);plt.close(fig)
(D/'print_manifest.json').write_text(json.dumps({'stl_types':len(rows),'total_printed_pieces':sum(r['quantity'] for r in rows),'parts':rows},ensure_ascii=False,indent=2)+'\n')
versions='\n'.join(f'{p}=={importlib.metadata.version(p)}' for p in ['build123d','trimesh','numpy','matplotlib','pillow'])+'\n'
(D/'requirements.txt').write_text(versions)
artifacts=[]
for full in [False,True]:
 target=ROOT/('esp-wander-v03-full-model.zip' if full else 'esp-wander-v03-stl.zip')
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  for name in names:z.write(D/(name+'.stl'),'STL/'+name+'.stl')
  for name in ['PRINT_AND_ASSEMBLY_ZH.md','V03装配说明.pdf','validation.json','extra_clearance_checks.json','print_manifest.json','wand_v03_battery_layout_zh.png']:z.write(D/name,name)
  if full:
   for p in D.glob('*.step'):z.write(p,'STEP/'+p.name)
   z.write(ROOT/'cad/build_wand_v03.py','source/build_wand_v03.py')
   z.write(D/'requirements.txt','requirements.txt')
   vendorpath=ROOT/'research/three-variants/Seeed Studio XIAO-ESP32-S3-Sense.step'
   z.write(vendorpath,'research/three-variants/'+vendorpath.name)
 with zipfile.ZipFile(target) as z:
  assert z.testzip() is None
  assert len([n for n in z.namelist() if n.endswith('.stl')])==18
  for row in rows:assert hashlib.sha256(z.read(row['file'])).hexdigest()==row['sha256']
 artifacts.append({'file':str(target),'bytes':target.stat().st_size,'stl_types':18,'printed_pieces':21})
print(json.dumps({'artifacts':artifacts,'additional_clearance_checks_mm3':clearances,'longest_shell_piece_mm':max(max(r['print_size_mm']) for r in report['parts'] if r['part'].startswith(('grip_','shaft_'))),'actual_interference_checks':len(report['interference_mm3'])},ensure_ascii=False,indent=2))
