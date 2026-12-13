"""Build BOM, print samples and a verified offline materials bundle."""
from pathlib import Path
import csv,json,re,shutil,zipfile,textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.font_manager import FontProperties
from PIL import Image,ImageOps
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
FONT=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
rows=[
('主板','Seeed XIAO ESP32-S3 Sense完整套装','1套','先准备','含扩展板/相机/麦克风；确认天线和批次','https://www.seeedstudio.com/XIAO-ESP32S3-Sense-p-5639.html'),
('USB','USB-C数据线','1条','先准备','必须支持数据',''),
('按键','常开瞬时轻触开关，调试用','3个','先准备','最终安装高度未定',''),
('调试','杜邦线＋小面包板','各1组/块','先准备','仅桌面调试',''),
('电池','参考Adafruit2750 / 3.7V 350mAh带保护','1块','待确认','36×19.6×5.2mm；最终以实际供货和电流验证为准','https://www.adafruit.com/product/2750'),
('震动','参考Adafruit1201 / 10×2.7mm ERM','1个','待确认','需电机驱动及抑制，不接GPIO直驱','https://www.adafruit.com/product/1201'),
('驱动','适配电机及3.3V逻辑的驱动和保护元件','1组','待确认','具体电路/料号未定',''),
('开关','满足实际负载的小滑动电源开关','1个','待确认','额定电流与接线需核实',''),
('灯光','3mm LED＋计算后的限流电阻','2组','可选','可先用板载指示灯',''),
('连接','电池连接器、绝缘线、热缩管','1组','待确认','核实极性，禁止直接焊电芯',''),
('光学','匹配实际Sense的镜头/短FPC/支架','待定','不要提前买','针序、转向、视野及挡杆问题未闭合',''),
('打印','普通PLA，木色或棕色','少量试样','可先准备','先打印局部；非必需木粉材料',''),
('装配','软垫、绝缘胶带、紧固件','1组','待确认','螺丝长度、检修结构未定',''),
('标记','tag36h11 ID0—5试验样张','6种','已附文件','需与最终解码器标签族一致','https://github.com/AprilRobotics/apriltag-imgs'),
('纸材','哑光白纸或哑光贴纸','适量','可先准备','保留完整图案与白区','')]
with (ROOT/'BOM.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['类别','规格或候选','数量','采购状态','注意','官方参考']);w.writerows(rows)

def wrap(text,limit=92):
 out=[]
 for para in text.splitlines():
  if not para:out.append('');continue
  line='';size=0
  for ch in para:
   n=2 if ord(ch)>255 else 1
   if size+n>limit:out.append(line);line='';size=0
   line+=ch;size+=n
  out.append(line)
 return out
# Full checklist including source links; readable offline.
lines=wrap((ROOT/'README.md').read_text())
with PdfPages(ROOT/'materials-checklist.pdf') as pdf:
 for start in range(0,len(lines),46):
  fig=plt.figure(figsize=(8.27,11.69),facecolor='white')
  for i,line in enumerate(lines[start:start+46]):fig.text(.055,.95-i*.019,line,fontproperties=FONT,fontsize=9.4,color='#252525')
  fig.text(.055,.035,'ESP WANDER · 制作清单 · 候选不等于已适配；未采购',fontproperties=FONT,fontsize=9,color='#777777')
  pdf.savefig(fig);plt.close(fig)
# Original PNGs are verified, enlarged using nearest-neighbor to preserve exact cells.
manifest=[]
for i in range(6):
 p=ROOT/'tags'/f'tag36_11_{i:05d}.png'
 im=Image.open(p).convert('RGB');im.load()
 gray=im.convert('L');bb=ImageOps.invert(gray).getbbox()
 enlarged=im.resize((600,600),Image.Resampling.NEAREST)
 enlarged.save(ROOT/'tags'/f'tag36h11_ID{i}_600px.png')
 manifest.append({'id':i,'family':'tag36h11','original_pixels':list(im.size),'black_bounds_pixels':list(bb),'decoder_validated':False})
(ROOT/'tags/tag-layout.json').write_text(json.dumps(manifest,indent=2)+'\n')
with PdfPages(ROOT/'tags/apriltag-A4-40-and-60mm.pdf') as pdf:
 for size in [40,60]:
  fig=plt.figure(figsize=(210/25.4,297/25.4),facecolor='white')
  fig.text(.065,.965,f'AprilTag tag36h11 / original-image square {size} mm',fontsize=12)
  fig.text(.065,.94,'Print at 100% / Actual size. Do not crop white margins or stretch.',fontsize=9)
  fig.text(.065,.921,'Test samples only; target device binding and decoder not yet configured.',fontsize=8)
  for i in range(6):
   if size==40: x=25+(i%3)*62;y=155-(i//3)*75
   else:x=24+(i%2)*98;y=190-(i//2)*83
   ax=fig.add_axes([x/210,y/297,size/210,size/297])
   im=Image.open(ROOT/'tags'/f'tag36_11_{i:05d}.png');ax.imshow(im,interpolation='nearest');ax.axis('off')
   fig.text(x/210,(y-7)/297,f'ID {i} / tag36h11',fontsize=9)
  # A physically dimensioned calibration line; printer scaling must be checked.
  ax=fig.add_axes([25/210,3/297,100/210,5/297]);ax.plot([0,100],[0,0],color='black',lw=1);ax.set_xlim(0,100);ax.set_ylim(-1,1);ax.axis('off')
  fig.text(25/210,10/297,'Calibration line below: 100 mm',fontsize=8)
  fig.savefig(ROOT/'tags'/f'print-preview-{size}mm.png',dpi=120,facecolor='white')
  pdf.savefig(fig);plt.close(fig)
# Include the previous cited research report, not another misleading final STL.
research=ROOT/'research';research.mkdir(exist_ok=True)
src=PROJECT/'research/three-variants'
for n in ['RESEARCH.md','HARDWARE.md','wand-three-variants-research.pdf','three-versions-and-board-fit.png','fit-results.json']:
 shutil.copy2(src/n,research/n)
archive=PROJECT/'esp-wander-materials-pack.zip'
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files:z.write(p,'esp-wander-materials/'+str(p.relative_to(ROOT)))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(files)
print(json.dumps({'bom_rows':len(rows),'verified_original_tag_images':len(manifest),'bundle_files':len(files),'archive':str(archive),'archive_bytes':archive.stat().st_size,'tag_print_pdf_pages':len(re.findall(rb'/Type\s*/Page\b',(ROOT/'tags/apriltag-A4-40-and-60mm.pdf').read_bytes())),'checklist_pdf_pages':len(re.findall(rb'/Type\s*/Page\b',(ROOT/'materials-checklist.pdf').read_bytes()))},ensure_ascii=False,indent=2))
