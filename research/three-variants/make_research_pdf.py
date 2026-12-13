from pathlib import Path
import textwrap,zipfile,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image
ROOT=Path(__file__).resolve().parent
FONT=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
summary='''三个造型＋板卡适配：研究结论

建议：A哈利式自然木纹做功能原型，C老魔杖式枝节留出更多电子空间；B赫敏式纤细藤纹保留为定制版。

A：长350mm，握柄局部30mm。减少纹理和机械分界，借自然树皮过渡隐藏体积。官方XIAO总成纵向保守包络检查通过，但尚未加入全部支架、电池、天线和接插空间。

B：长365mm，握柄局部26mm。视觉上更纤细。采用2mm壁厚、每面0.6mm余量后，现成XIAO总成保守包络不通过，不应把它宣称为现成板可直接装入。

C：长370mm，最大木结约34mm。木结藏电子仓，细杆连接；同样包络检查通过，整体更有原型空间，但不是原作道具尺寸的1:1复刻。

三种硬件：
1. XIAO ESP32-S3 Sense：官方标称21×17.8×15mm，带相机和数字麦克风；本轮导入官方STEP实测全体包围盒约24.36×13.96×17.78mm，不能只用裸PCB尺寸画壳。推荐作为功能验证平台，实际出货相机版本需确认。
2. Waveshare ESP32-S3-CAM-OV5640：官方机械图主板37×37mm，32.6mm是孔距；不适合本项目的细魔杖外壳。可以研究其音视频电路，但不推荐为它做大摄像头筒。
3. ESP32-S3-PICO-1-N8R8定制：约7×7×0.96mm指SiP封装，不是完整板。相机、麦克风、供电、充电、天线仍需设计。适合长期细杆定制路线，不是可直接购买装入的7mm摄像头系统。

关键纠正：板子能放进握柄，不等于摄像头看向杖尖。原装总成纵向安装后摄像头朝侧面；短FPC改向、镜头固定和前向完整视锥仍未验证。相机放握柄中线向前看时，长杆可能挡住目标，软件无法恢复被挡的内容。

镜头也有硬下限：Seeed固定焦模块头部8.5×8.5mm，方形对角线约12.02mm。12mm外径尖端没有完整包络、壳壁及装配余量；5–6mm尖端更不能直接塞入这个镜头。保留细尖端需研究握柄偏轴前视；真正前置镜头则需调整前端尺寸。

语音采用低分辨率按需选中＋固定咒语窗口，先测试分时工作，再讨论视觉与语音并行。ESP-SR具备中文命令能力，不代表任意咒语和无额外唤醒词已适配。电池未选定，续航、充电电流和温升不能预先承诺。

已完成：官方道具图片比对、官方STEP导入、三种局部电子仓的实体包络检查、Waveshare机械图核对、相机与SiP官方手册复核。
未完成：实物试装、完整光学适配、FPC弯折与信号测试、最终PCB/电池布局、温升和低延迟实测。当前不建议按本图下单整套或打印最终外壳。
'''
sources='''官方来源与可复核文件

造型参考：The Noble Collection官方产品图片，仅用于对比；中间轮廓为本项目原创提案。
Harry： https://noblecollection.com/Item--i-PRP-HP-7005
Hermione： https://noblecollection.com/Item--i-PRP-HP-7021
Dumbledore： https://www.noblecollection.com/Item--i-PRP-HP-7145

XIAO规格及3D模型下载入口：
https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/

Waveshare产品与机械尺寸资料：
https://www.waveshare.com/esp32-s3-cam-ov5640.htm
https://docs.waveshare.com/ESP32-S3-CAM-OVxxxx

Seeed固定焦OV5640机械/规格PDF：
https://files.seeedstudio.com/wiki/xiaos3-sscma/OV5640-8225N-120.pdf

乐鑫PICO-1数据手册：
https://documentation.espressif.com/esp32-s3-pico-1_datasheet_en.pdf

ESP-SR中文命令识别：
https://docs.espressif.com/projects/esp-sr/zh_CN/latest/esp32s3/speech_command_recognition/README.html

本地项目：~/apps/x2d/esp-wander/research/three-variants/
RESEARCH.md：造型/包络研究
HARDWARE.md：硬件结论及更完整官方来源
fit-results.json：A/B/C检查结果
compare_variants.py：可复现包络计算与预览
官方STEP、机械图、PDF均保存在同目录。
'''
def wrapped(text,width=58):
 lines=[]
 for para in text.splitlines():
  if not para:lines.append('');continue
  # approximate width with full-width CJK counting as two Latin characters
  line='';weight=0
  for ch in para:
   size=2 if ord(ch)>255 else 1
   if weight+size>width*2:lines.append(line);line='';weight=0
   line+=ch;weight+=size
  lines.append(line)
 return lines
pdf=ROOT/'wand-three-variants-research.pdf'
with PdfPages(pdf) as out:
 fig=plt.figure(figsize=(11.7,8.3),facecolor='white');ax=fig.add_axes([0,0,1,1]);ax.imshow(Image.open(ROOT/'three-versions-and-board-fit.png'));ax.axis('off');out.savefig(fig);plt.close(fig)
 for text in [summary,sources]:
  lines=wrapped(text,48)
  for start in range(0,len(lines),46):
   fig=plt.figure(figsize=(8.27,11.69),facecolor='white')
   for i,line in enumerate(lines[start:start+46]):
    fig.text(.065,.95-i*.019,line,fontproperties=FONT,fontsize=10.2,color='#302a24')
   fig.text(.065,.035,'ESP WANDER · 研究文件；非已完成装机验收',fontproperties=FONT,fontsize=9,color='#777777')
   out.savefig(fig);plt.close(fig)
# Structured research bundle, omit raw website HTML and multi-megabyte redundant vendor ZIP.
archive=ROOT.parent.parent/'esp-wander-three-variants-research.zip'
names=['RESEARCH.md','HARDWARE.md','wand-three-variants-research.pdf','three-versions-and-board-fit.png','official-references.jpg','official-board-envelope.json','fit-results.json','compare_variants.py','make_research_pdf.py','A_board_and_inner_envelope.step','B_board_and_inner_envelope.step','C_board_and_inner_envelope.step','waveshare-dimensions.jpg','camera-ov5640-fixed.pdf','esp32-s3-pico-1.pdf']
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for name in names:z.write(ROOT/name,'three-variants/'+name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('PDF:',pdf,pdf.stat().st_size)
print('ZIP:',archive,archive.stat().st_size)
print('PDF pages:',len(__import__('re').findall(rb'/Type\s*/Page\b',pdf.read_bytes())))
