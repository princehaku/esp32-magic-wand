from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,zipfile
ROOT=Path(__file__).resolve().parent
font='/System/Library/Fonts/Supplemental/Arial Unicode.ttf'
image=Image.new('RGB',(1920,2480),'#f5f6f3');d=ImageDraw.Draw(image)
ink='#1d302e';green='#276759';sub='#53645f';border='#b1c3b9'
def text(x,y,s,size=38,color=ink):d.text((x,y),s,font=ImageFont.truetype(font,size),fill=color)
def wrap(s,width,size):
 f=ImageFont.truetype(font,size);result=[]
 for paragraph in s.split('\n'):
  line=''
  for ch in paragraph:
   if d.textlength(line+ch,font=f)>width:result.append(line);line=ch
   else:line+=ch
  result.append(line)
 return result
def box(x,y,w,h,title,body,fill='white',title_size=41,body_size=32):
 d.rounded_rectangle((x,y,x+w,y+h),radius=18,fill=fill,outline=border,width=3)
 yy=y+24
 for line in wrap(title,w-48,title_size):text(x+24,yy,line,title_size);yy+=title_size+10
 yy+=8
 for line in wrap(body,w-48,body_size):
  assert yy+body_size<y+h-10,('box text overflow',title,yy,y+h)
  text(x+24,yy,line,body_size,sub);yy+=body_size+9
 return x+w/2,y+h/2
def arrow(points,color=green):
 d.line(points,fill=color,width=7)
 x,y=points[-1];px,py=points[-2]
 import math
 angle=math.atan2(y-py,x-px);r=23
 d.polygon([(x,y),(x-r*math.cos(angle-.43),y-r*math.sin(angle-.43)),(x-r*math.cos(angle+.43),y-r*math.sin(angle+.43))],fill=color)
text(80,54,'魔杖定制电路 · Rev A0',72)
text(80,151,'已画管脚级原理图；这是功能框图，不是PCB布线图。',38,sub)
box(80,270,460,195,'USB-C','5V输入＋USB数据\nCC下拉＋ESD保护')
box(730,270,460,195,'BQ24074','充电＋负载分路\nNTC温度保护')
box(1380,270,460,195,'TPS63802','升降压至3.3V\n主开关控制EN')
arrow([(540,367),(730,367)]);arrow([(1190,367),(1380,367)])
box(730,580,460,200,'受保护单节锂电','950mAh 14500候选\n额定连续放电1.8A')
arrow([(960,465),(960,580)]);arrow([(930,580),(930,465)]);text(1000,500,'电源双向',30,sub)
box(80,990,460,210,'OV5640相机','短FPC接主板前部\n2.8V / 1.5V供电')
box(730,990,460,210,'ESP32-S3 PICO','N8R8：8MB＋8MB\n视觉锁定＋本地咒语',fill='#e0ece4')
box(1380,990,460,210,'MP34DT06J','PDM麦克风\nGPIO41 / GPIO42')
arrow([(540,1095),(730,1095)]);text(553,1032,'电平转换',29,sub)
arrow([(1380,1095),(1190,1095)]);text(1228,1032,'PDM',30,sub)
arrow([(1610,465),(1610,860),(960,860),(960,990)])
text(1050,806,'3.3V系统电源',31,sub)
box(80,1340,460,190,'DRV2605L','驱动振动反馈\n需按实际电机校准')
box(730,1340,460,190,'MAX17048','电池电压与电量\n独立辅助I²C总线')
box(1380,1340,460,190,'施法按键','按需启动识别\n默认不保存图像')
box(80,1630,1760,155,'Wi-Fi → 本地 Home Assistant → 设备状态回读','只执行白名单；电视额度、空调手动接管等既有规则仍保留。',fill='#e0ece4',body_size=34)
v=json.loads((ROOT/'checks/verification.json').read_text())
box(80,1860,1760,180,'实际验证：原理图 ERC 0错误 / 0警告',f'6页原理图；独立核对{v["exported_connected_pin_assignments_verified"]}个连接引脚、{v["no_connect_assignments_verified"]}个NC定义。不是实物通电测试。',title_size=44,body_size=34)
box(80,2100,1760,260,'尺寸目标：16 × 90 mm / 四层板（尚未布线）','PCB尺寸仍是预算，电池/器件总装配尚未完成。\n还需锁定连接器与封装、相机时序、PCB布线/DRC、射频和热验证。\n不能直接送厂，也不能把以前的实心STL当作可装机外壳。',fill='#fff0dc',title_size=43,body_size=34)
text(80,2394,'交付：可编辑KiCad工程＋原理图PDF＋初步BOM＋管脚表＋校核记录',32,sub)
image.save(ROOT/'wand_revA_overview_zh.png')
image.save(ROOT/'overview.pdf',resolution=150)
print(ROOT/'wand_revA_overview_zh.png')
