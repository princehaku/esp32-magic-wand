"""Generate a real, editable KiCad schematic draft, not fabrication output.
Pin assignments are explicitly recorded and checked; physical footprints/routing are not qualified.
"""
from pathlib import Path
import uuid,json,math,csv,collections,shutil,subprocess,os
ROOT=Path(__file__).resolve().parent
KICAD=Path(os.environ.get('KICAD_CLI') or shutil.which('kicad-cli') or '/Volumes/KiCad/KiCad/KiCad.app/Contents/MacOS/kicad-cli')
OUT=ROOT/'kicad';OUT.mkdir(exist_ok=True)
DOC=ROOT/'checks';DOC.mkdir(exist_ok=True)
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'esp-wander/revA/'+s))
def q(x):return json.dumps(str(x),ensure_ascii=False)
parts={};components=[];counts=collections.Counter()
def part(name,pins,footprint='',url=''):
 parts[name]={'pins':[(str(n),label,t) for n,label,t in pins],'footprint':footprint,'url':url}
def passive(name,labels=('1','2')):part(name,[(i+1,p,'passive') for i,p in enumerate(labels)])
for name in ['R','C','L','FB','SW','LED']:passive(name)
part('TP',[(1,'TP','passive')],'TestPoint:TestPoint_Pad_D1.0mm')
part('PWR_FLAG',[(1,'POWER_SOURCE','power_out')])
part('JST2',[(1,'POS','passive'),(2,'NEG','passive')],'Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical')
part('NTC2',[(1,'TS','passive'),(2,'GND','passive')])
part('UFL',[(1,'RF','passive'),(2,'GND','passive'),(3,'GND','passive')],'Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical')
part('USB2',[(n,p,'passive') for n,p in [('A1','GND'),('A4','VBUS'),('A5','CC1'),('A6','D+'),('A7','D-'),('A9','VBUS'),('A12','GND'),('B1','GND'),('B4','VBUS'),('B5','CC2'),('B6','D+'),('B7','D-'),('B9','VBUS'),('B12','GND'),('SH','SHIELD')]])
part('USBLC6',[(1,'IO1_IN','passive'),(2,'GND','power_in'),(3,'IO2_IN','passive'),(4,'IO2_OUT','passive'),(5,'VBUS','power_in'),(6,'IO1_OUT','passive')],'Package_TO_SOT_SMD:SOT-23-6','https://www.st.com/resource/en/datasheet/usblc6-2.pdf')
bq=[('TS','passive'),('BAT','power_out'),('BAT','passive'),('nCE','input'),('EN2','input'),('EN1','input'),('nPGOOD','open_collector'),('VSS','power_in'),('nCHG','open_collector'),('OUT','power_out'),('OUT','passive'),('ILIM','passive'),('IN','power_in'),('TMR','input'),('ITERM','input'),('ISET','passive'),('EP_VSS','passive')]
part('BQ24074',[(i+1,*p) for i,p in enumerate(bq)],'Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm','https://www.ti.com/lit/ds/symlink/bq24074.pdf')
part('TPS63802',[(1,'EN','input'),(2,'MODE','input'),(3,'AGND','power_in'),(4,'FB','input'),(5,'PG','open_collector'),(6,'VOUT','power_out'),(7,'L2','passive'),(8,'GND','power_in'),(9,'L1','passive'),(10,'VIN','power_in')],url='https://www.ti.com/lit/ds/symlink/tps63802.pdf')
# PICO package numbers, not ESP32-S3 bare-die pin numbers.
pico={1:('LNA_IN','bidirectional'),2:('VDD3P3','power_in'),3:('VDD3P3','power_in'),4:('CHIP_PU','input')}
for io in range(15):pico[io+5]=(f'GPIO{io}','bidirectional')
pico[20]=('VDD3P3_RTC','power_in')
for pin,io in [(21,15),(22,16),(23,17),(24,18),(25,19),(26,20),(27,21)]:pico[pin]=(f'GPIO{io}','bidirectional')
pico[28]=('SPICS1_RESERVED_N8R8','no_connect');pico[29]=('VDD_SPI','power_out')
for pin in range(30,36):pico[pin]=('NC','no_connect')
for pin,name in [(36,'GPIO48_NOT_USED'),(37,'GPIO47_NOT_USED')]:pico[pin]=(name,'bidirectional')
for pin,io in zip(range(38,43),range(33,38)):pico[pin]=(f'GPIO{io}_RESERVED_N8R8','no_connect')
for pin,io in [(43,38),(44,39),(45,40),(47,41),(48,42),(49,43),(50,44),(51,45),(52,46)]:pico[pin]=(f'GPIO{io}','bidirectional')
pico[46]=('VDD3P3_CPU','power_in');pico[53]=('NC','no_connect');pico[54]=('NC','no_connect');pico[55]=('VDDA','power_in');pico[56]=('VDDA','power_in');pico[57]=('EP_GND','power_in')
assert set(pico)==set(range(1,58))
part('ESP32_S3_PICO_1_N8R8',[(n,*pico[n]) for n in range(1,58)],url='https://documentation.espressif.com/esp32-s3-pico-1_datasheet_en.pdf')
for name in ['TLV70028','TLV70015']:part(name,[(1,'IN','power_in'),(2,'GND','power_in'),(3,'EN','input'),(4,'NC','no_connect'),(5,'OUT','power_out')],'Package_TO_SOT_SMD:SOT-353_SC-70-5','https://www.ti.com/lit/ds/symlink/tlv700.pdf')
camnames=['NC','AGND','SIOD','AVDD','SIOC','RESETn','VSYNC','PWDN','HREF','DVDD','DOVDD','D7','XCLK','D6','DGND','D5','PCLK','D4','D0','D3','D1','D2','NC','NC']
part('OV5640_FPC24',[(i+1,p,'passive') for i,p in enumerate(camnames)],url='https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/new-res/OV5640_Camera_Module_Specification.pdf')
# PW (TSSOP) pin map, NOT RHL/RJW alternatives.
# Application-specific ERC model: hard-strapped DIR1=HIGH/DIR2=LOW makes every A an input and B an output.
axc8=[(1,'VCCA','power_in'),(2,'DIR1','input')]+[(i+3,f'A{i+1}','input') for i in range(8)]+[(11,'DIR2','input'),(12,'GND','power_in'),(13,'GND','power_in')]+[(21-i,f'B{i+1}','output') for i in range(8)]+[(22,'nOE','input'),(23,'VCCB','power_in'),(24,'VCCB','power_in')]
part('SN74AXC8T245PW',sorted(axc8),'Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm','https://www.ti.com/lit/ds/symlink/sn74axc8t245.pdf')
part('SN74AXC1T45DBV',[(1,'VCCA','power_in'),(2,'GND','power_in'),(3,'A','input'),(4,'B','output'),(5,'DIR','input'),(6,'VCCB','power_in')],'Package_TO_SOT_SMD:SOT-23-6','https://www.ti.com/lit/ds/symlink/sn74axc1t45.pdf')
part('MP34DT06J',[(1,'VDD','power_in'),(2,'LR','input'),(3,'CLK','input'),(4,'DOUT','output'),(5,'GROUND_RING','power_in')],url='https://www.st.com/resource/en/datasheet/mp34dt06j.pdf')
part('DRV2605L',[(1,'REG','passive'),(2,'SCL','input'),(3,'SDA','bidirectional'),(4,'IN_TRIG','input'),(5,'EN','input'),(6,'VDD_NC','power_in'),(7,'OUT_PLUS','output'),(8,'GND','power_in'),(9,'OUT_MINUS','output'),(10,'VDD','power_in')],'Package_SO:TSSOP-10_3x3mm_P0.5mm','https://www.ti.com/lit/ds/symlink/drv2605l.pdf')
part('MAX17048',[(1,'CTG','input'),(2,'CELL_UNUSED_1S','passive'),(3,'VDD','power_in'),(4,'GND','power_in'),(5,'nALRT','open_collector'),(6,'QSTRT','input'),(7,'SCL','input'),(8,'SDA','bidirectional'),(9,'EP_GND','passive')],url='https://www.analog.com/media/en/technical-documentation/data-sheets/max17048-max17049.pdf')
def add(kind,nets,page,value=None,ref=None,note=''):
 prefix={'R':'R','C':'C','L':'L','FB':'FB','SW':'SW','LED':'D','TP':'TP','PWR_FLAG':'#FLG','JST2':'J','NTC2':'J','UFL':'J','USB2':'J','OV5640_FPC24':'J'}.get(kind,'U')
 if ref is None:counts[prefix]+=1;ref=f'{prefix}{counts[prefix]}'
 expected={p[0] for p in parts[kind]['pins']};nets={str(n):v for n,v in nets.items()}
 assert set(nets)==expected,(kind,ref,expected-set(nets),set(nets)-expected)
 assert not any(c['ref']==ref for c in components),ref
 c={'ref':ref,'kind':kind,'value':value or kind,'nets':nets,'page':page,'note':note,'footprint':parts[kind]['footprint']}
 components.append(c);return c
# Small helpers record real components, not just functional boxes.
def R(a,z,value,page=1):return add('R',{1:a,2:z},page,value)
def C(a,value,page=1):return add('C',{1:a,2:'GND'},page,value)
def TP(a,page):return add('TP',{1:a},page,a)
# 1 USB-C, charging and system power.
add('PWR_FLAG',{1:'GND'},1);add('PWR_FLAG',{1:'VBUS'},1)
usbnets={p:('GND' if n in ['GND','SHIELD'] else {'VBUS':'VBUS','CC1':'CC1','CC2':'CC2','D+':'USB_DP','D-':'USB_DM'}[n]) for p,n,_ in parts['USB2']['pins']}
add('USB2',usbnets,1,'USB-C USB2.0 receptacle; MPN/contact orientation REVIEW')
R('CC1','GND','5.1k 1%');R('CC2','GND','5.1k 1%');C('VBUS','1uF 10V')
add('USBLC6',{1:'USB_DP',2:'GND',3:'USB_DM',4:'USB_DM',5:'VBUS',6:'USB_DP'},1,'USBLC6-2SC6')
add('JST2',{1:'BAT',2:'GND'},1,'Protected 1S cell / keyed JST-PH; verify polarity')
add('NTC2',{1:'BAT_TS',2:'GND'},1,'10k 103AT-2 thermistor on cell; NOT fixed bypass')
add('BQ24074',{1:'BAT_TS',2:'BAT',3:'BAT',4:'GND',5:'GND',6:'USB500_EN',7:'CHG_PGOODn',8:'GND',9:'CHG_STATUSn',10:'SYS',11:'SYS',12:'CHG_ILIM',13:'VBUS',14:'CHG_TMR',15:'CHG_ITERM',16:'CHG_ISET',17:'GND'},1,'BQ24074RGTR')
R('CHG_ISET','GND','3.57k 1% / nominal 249mA');R('CHG_ILIM','GND','3.24k 1% / fallback only');R('CHG_TMR','GND','49.9k 1%');R('CHG_ITERM','GND','1.21k 1% / USB500 nominal 10mA');R('USB500_EN','GND','100k default USB100')
C('BAT','4.7uF 10V');C('SYS','10uF 10V');TP('CHG_PGOODn',1)
R('VBUS','CHG_LED_A','2.2k');add('LED',{1:'CHG_LED_A',2:'CHG_STATUSn'},1,'Charge indicator LED')
# Physical OFF disables downstream regulator, not the charger: off-state charging remains possible.
R('MAIN_EN','GND','100k');add('SW',{1:'SYS',2:'MAIN_EN'},1,'Main ON/OFF; switch regulator EN only')
add('TPS63802',{1:'MAIN_EN',2:'GND',3:'GND',4:'BUCK_FB',5:'BUCK_PG',6:'+3V3',7:'BUCK_L2',8:'GND',9:'BUCK_L1',10:'SYS'},1,'TPS63802DLAR')
add('L',{1:'BUCK_L1',2:'BUCK_L2'},1,'0.47uH shielded / Isat>=5A; MPN REVIEW')
R('+3V3','BUCK_FB','560k 1%');R('BUCK_FB','GND','100k 1%');R('+3V3','BUCK_PG','100k');TP('BUCK_PG',1)
C('SYS','10uF 10V');C('+3V3','22uF 10V X5R');C('+3V3','22uF 10V X5R')
# 2 MCU, RF, boot, reset and USB.
mcu:dict[str,str|None]={str(p):None for p in pico}
for p in [2,3,20,46,55,56]:mcu[str(p)]='+3V3'
mcu.update({'1':'RF_SOC','4':'MCU_EN','5':'BOOT0','6':'CAM_SDA','7':'CAM_SCL','8':'STRAP_GPIO3','17':'CAM_XCLK_CPU','18':'CAM_PCLK_CPU','19':'CAM_VSYNC_CPU','21':'CAM_HREF_CPU','22':'CAM_PWDN_CPU','23':'CAM_RESETn_CPU','24':'CAM_PWR_EN','25':'USB_DM_SOC','26':'USB_DP_SOC','27':'SPELL_BTN','29':'VDD_SPI','43':'AUX_SDA','44':'AUX_SCL','45':'USB500_EN','47':'MIC_DATA','48':'MIC_CLK_SOC','49':'UART_TX','50':'UART_RX','51':'STRAP_GPIO45','52':'STRAP_GPIO46','57':'GND'})
for bit in range(8):mcu[str(bit+9)]=f'CAM_D{bit}_CPU'
add('ESP32_S3_PICO_1_N8R8',mcu,2,'ESP32-S3-PICO-1-N8R8')
for _ in range(6):C('+3V3','100nF local at each supply',2)
C('+3V3','22uF local bulk',2);C('VDD_SPI','100nF per reference',2)
R('+3V3','MCU_EN','10k',2);C('MCU_EN','1uF',2)
R('+3V3','BOOT0','10k',2)
for net in ['STRAP_GPIO3','STRAP_GPIO45','STRAP_GPIO46']:R(net,'GND','10k',2)
add('SW',{1:'MCU_EN',2:'GND'},2,'RESET service button');add('SW',{1:'BOOT0',2:'GND'},2,'BOOT service button')
R('USB_DM','USB_DM_SOC','22R; final SI tune',2);R('USB_DP','USB_DP_SOC','22R; final SI tune',2)
R('RF_SOC','RF_ANT','0R 0402 tuneable RF series',2)
add('C',{1:'RF_SOC',2:'GND'},2,'DNP RF tuning');add('C',{1:'RF_ANT',2:'GND'},2,'DNP RF tuning')
add('UFL',{1:'RF_ANT',2:'GND',3:'GND'},2,'External 2.4GHz antenna / U.FL')
for net in ['UART_TX','UART_RX','GND','BOOT0','MCU_EN']:TP(net,2)
# 3 Camera voltages and actual 24-pin pinout; IO is NOT blindly connected to 3.3V.
add('TLV70028',{1:'+3V3',2:'GND',3:'CAM_PWR_EN',4:None,5:'CAM_2V8'},3,'TLV70028DCKR')
add('TLV70015',{1:'+3V3',2:'GND',3:'CAM_PWR_EN',4:None,5:'CAM_1V5'},3,'TLV70015DCKR')
R('CAM_PWR_EN','GND','100k',3)
C('+3V3','1uF LDO input',3);C('CAM_2V8','1uF',3);C('CAM_1V5','1uF',3)
add('FB',{1:'CAM_2V8',2:'CAM_AVDD'},3,'600R@100MHz, low DCR, >150mA; MPN REVIEW')
C('CAM_AVDD','1uF',3);C('CAM_AVDD','100nF',3);C('CAM_1V5','100nF at FPC',3);C('CAM_2V8','100nF at FPC',3)
R('CAM_2V8','CAM_SDA','4.7k',3);R('CAM_2V8','CAM_SCL','4.7k',3)
# Camera outputs connect to low-voltage receiver sides, not the MCU.
cam:dict[int,str|None]={i+1:None for i in range(24)}
cam.update({2:'GND',3:'CAM_SDA',4:'CAM_AVDD',5:'CAM_SCL',6:'CAM_RESETn_2V8',7:'CAM_VSYNC_2V8',8:'CAM_PWDN_2V8',9:'CAM_HREF_2V8',10:'CAM_1V5',11:'CAM_2V8',12:'CAM_D7_2V8',13:'CAM_XCLK_2V8',14:'CAM_D6_2V8',15:'GND',16:'CAM_D5_2V8',17:'CAM_PCLK_2V8',18:'CAM_D4_2V8',19:'CAM_D0_2V8',20:'CAM_D3_2V8',21:'CAM_D1_2V8',22:'CAM_D2_2V8'})
add('OV5640_FPC24',cam,3,'OV5640 fixed module FPC24; connector MPN/orientation REVIEW',note='Pin map bound to Seeed fixed-module specification; not generic OV5640/OV2640')
# 4 Level translation. DIR1=VCCA, DIR2=GND selects A->B; second half is not tied HIGH.
for idx,signals in enumerate([[f'D{i}' for i in range(8)],['PCLK','VSYNC','HREF']],1):
 pins:dict[str,str|None]={str(n):None for n,_,_ in parts['SN74AXC8T245PW']['pins']}
 pins.update({'1':'CAM_2V8','2':'CAM_2V8','11':'GND','12':'GND','13':'GND','22':'GND','23':'+3V3','24':'+3V3'})
 for i in range(8):
  pins[str(i+3)]=f'CAM_{signals[i]}_2V8' if i<len(signals) else 'GND'
  pins[str(21-i)]=f'CAM_{signals[i]}_CPU' if i<len(signals) else None
 add('SN74AXC8T245PW',pins,4,'SN74AXC8T245PWR')
 C('CAM_2V8','100nF translator A',4);C('+3V3','100nF translator B',4)
for signal in ['XCLK','PWDN','RESETn']:
 add('SN74AXC1T45DBV',{1:'+3V3',2:'GND',3:f'CAM_{signal}_CPU',4:f'CAM_{signal}_SHIFT',5:'+3V3',6:'CAM_2V8'},4,'SN74AXC1T45DBVR')
 R(f'CAM_{signal}_SHIFT',f'CAM_{signal}_2V8','22R source damping',4)
 C('+3V3','100nF translator A',4);C('CAM_2V8','100nF translator B',4)
R('CAM_2V8','CAM_RESETn_2V8','10k',4);R('CAM_PWDN_2V8','CAM_2V8','100k default powerdown',4)
# 5 PDM microphone, ERM driver, protected-battery voltage/SOC and physical spell button.
R('MIC_CLK_SOC','MIC_CLK','33R source damping',5)
add('MP34DT06J',{1:'+3V3',2:'GND',3:'MIC_CLK',4:'MIC_DATA',5:'GND'},5,'MP34DT06JTR')
C('+3V3','1uF mic local',5);C('+3V3','100nF mic local',5)
R('+3V3','AUX_SDA','4.7k',5);R('+3V3','AUX_SCL','4.7k',5)
add('DRV2605L',{1:'HAPTIC_REG',2:'AUX_SCL',3:'AUX_SDA',4:'GND',5:'+3V3',6:'+3V3',7:'MOTOR_PLUS',8:'GND',9:'MOTOR_MINUS',10:'+3V3'},5,'DRV2605LDGSR')
C('HAPTIC_REG','1uF',5);C('+3V3','1uF haptic local',5);C('+3V3','22uF haptic bulk',5)
add('JST2',{1:'MOTOR_PLUS',2:'MOTOR_MINUS'},5,'10x2.7mm ERM motor; firmware voltage/clamp calibration REQUIRED')
# MAX17048: CELL pin is unused for the single-cell variant; do not wire it as MAX17049.
add('MAX17048',{1:'GND',2:'BAT',3:'BAT',4:'GND',5:None,6:'GND',7:'AUX_SCL',8:'AUX_SDA',9:'GND'},5,'MAX17048G+T10')
C('BAT','100nF gauge local',5)
R('+3V3','SPELL_BTN','10k',5);C('SPELL_BTN','100nF',5);add('SW',{1:'SPELL_BTN',2:'GND'},5,'Momentary spell button; switch MPN REVIEW')
for net in ['+3V3','CAM_2V8','CAM_1V5','SYS','BAT']:TP(net,5)
# Independent net-level design assertions.
mc=next(c for c in components if c['kind']=='ESP32_S3_PICO_1_N8R8')
for p in [28,30,31,32,33,34,35,38,39,40,41,42,53,54]:assert mc['nets'][str(p)] is None
assert mc['nets']['25']=='USB_DM_SOC' and mc['nets']['26']=='USB_DP_SOC'
assert cam[10]=='CAM_1V5' and cam[11]=='CAM_2V8' and cam[4]=='CAM_AVDD'
assert len({c['ref'] for c in components})==len(components)
# Strict no-connect identification is explicit in KiCad, not left floating silently.
for c in components:
 for number,name,kind in parts[c['kind']]['pins']:
  if kind=='no_connect':assert c['nets'][number] is None
(ROOT/'circuit.json').write_text(json.dumps({'stage':'schematic draft only; NOT fabrication-ready','parts':parts,'components':components},ensure_ascii=False,indent=2)+'\n')
with (ROOT/'BOM.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f);writer.writerow(['Reference','Value_or_MPN','Symbol','Footprint','Sheet','Note'])
 for c in components:
  if c['kind']=='PWR_FLAG':continue
  writer.writerow([c['ref'],c['value'],c['kind'],c['footprint'] or 'REVIEW_NOT_ASSIGNED',c['page'],c['note']])
# Self-contained native symbols. Pin types remain real electrical types for ERC.
def lib(name,info):
 if name in ['R','C']:
  drawing='(rectangle (start -3.81 1.27) (end 3.81 -1.27) (stroke (width 0.254) (type default)) (fill (type none)))' if name=='R' else '(polyline (pts (xy -1.27 2.54) (xy -1.27 -2.54)) (stroke (width 0.254) (type default)) (fill (type none))) (polyline (pts (xy 1.27 2.54) (xy 1.27 -2.54)) (stroke (width 0.254) (type default)) (fill (type none)))'
  plen=3.81 if name=='R' else 6.35
  return f'(symbol {q("Wand:"+name)} (pin_names hide) (exclude_from_sim no) (in_bom yes) (on_board yes) (property "Reference" "U" (at 0 5.81 0) (effects (font (size 1.27 1.27)))) (property "Value" {q(name)} (at 0 -5.81 0) (effects (font (size 1.27 1.27)))) (symbol {q(name+"_0_1")} {drawing}) (symbol {q(name+"_1_1")} (pin passive line (at -7.62 0 0) (length {plen}) (name "1" (effects (font (size 0.85 0.85)))) (number "1" (effects (font (size 0.85 0.85))))) (pin passive line (at 7.62 0 180) (length {plen}) (name "2" (effects (font (size 0.85 0.85)))) (number "2" (effects (font (size 0.85 0.85)))))))'
 n=len(info['pins']);h=max(5.08,(n+1)*2.54);lines=[f'(symbol {q("Wand:"+name)} (pin_names (offset 0.7)) (exclude_from_sim no) (in_bom yes) (on_board yes)',f'(property "Reference" "U" (at 0 {h/2+2} 0) (effects (font (size 1.27 1.27))))',f'(property "Value" {q(name)} (at 0 {-h/2-2} 0) (effects (font (size 1.27 1.27))))',f'(symbol {q(name+"_0_1")} (rectangle (start -10.16 {h/2}) (end 10.16 {-h/2}) (stroke (width 0.254) (type default)) (fill (type background))))',f'(symbol {q(name+"_1_1")}']
 for i,(num,label,kind) in enumerate(info['pins']):
  y=(n-1)*1.27-i*2.54
  lines.append(f'(pin {kind} line (at -12.7 {y} 0) (length 2.54) (name {q(label)} (effects (font (size 0.85 0.85)))) (number {q(num)} (effects (font (size 0.85 0.85)))))')
 return '\n'.join(lines)+'))'
rootid=uid('root');pages={1:'power',2:'mcu_rf',3:'camera_rails',4:'camera_levels',5:'audio_haptics_gauge'}
page_titles={1:'USB-C + protected 1S battery + power-path + 3V3 buck-boost',2:'ESP32-S3-PICO-1-N8R8 / no external flash or crystal',3:'OV5640 FPC24 + switched 2V8 / 1V5 camera rails',4:'Camera voltage translation: no 3V3 direct drive into 2V8 IO',5:'PDM microphone + haptic driver + fuel gauge + spell button'}
for page,filename in pages.items():
 sheetid=uid('sheet/'+filename);docid=uid('doc/'+filename)
 selected=[c for c in components if c['page']==page];used={c['kind'] for c in selected}
 content=[f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {docid}) (paper "User" 297 420)',f'(title_block (title {q(filename.replace("_"," "))}) (rev "A0 / DRAFT NOT FOR FAB"))','(lib_symbols '+ '\n'.join(lib(n,parts[n]) for n in sorted(used))+')']
 x=55.88;y=45.72;col=0
 for c in selected:
  count=len(parts[c['kind']]['pins']);height=max(5.08,(count+1)*2.54);slot=height+17.78
  if y+slot>370:col+=1;x=55.88+col*96.52;y=45.72
  assert x<280,(page,'sheet overflow',x)
  center_y=y+height/2;c['schematic_xy']=[x,center_y]
  sid=uid('component/'+c['ref']);props=[]
  for key,val,py,hide in [('Reference',c['ref'],center_y-height/2-4,False),('Value',c['value'],center_y+height/2+3,False),('Footprint',c['footprint'],center_y,True),('Datasheet',parts[c['kind']]['url'],center_y,True)]:
   props.append(f'(property {q(key)} {q(val)} (at {x} {py} 0) (effects (font (size {0.9 if key=="Value" else 1.1} {0.9 if key=="Value" else 1.1}))'+(' (hide yes)' if hide else '')+'))')
  pins_text=' '.join(f'(pin {q(p[0])} (uuid {uid(c["ref"]+"/pin/"+p[0])}))' for p in parts[c['kind']]['pins'])
  content.append(f'(symbol (lib_id {q("Wand:"+c["kind"])}) (at {x} {center_y} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if c["kind"]=="PWR_FLAG" else "yes"}) (on_board {"no" if c["kind"]=="PWR_FLAG" else "yes"}) (dnp {"yes" if "DNP" in c["value"] else "no"}) (uuid {sid}) '+''.join(props)+' '+pins_text+f' (instances (project "wand" (path "/{rootid}/{sheetid}" (reference {q(c["ref"])}) (unit 1)))))')
  for i,(num,label,kind) in enumerate(parts[c['kind']]['pins']):
   special=c['kind'] in ['R','C']
   pinx=(x+(-7.62 if i==0 else 7.62)) if special else x-12.7
   piny=center_y if special else center_y-(count-1)*1.27+i*2.54;net=c['nets'][num]
   if net is None:content.append(f'(no_connect (at {pinx} {piny}) (uuid {uid(c["ref"]+"/nc/"+num)}))');continue
   right=special and i==1;lx=pinx+(5.08 if right else -5.08)
   content.append(f'(wire (pts (xy {pinx} {piny}) (xy {lx} {piny})) (stroke (width 0) (type default)) (uuid {uid(c["ref"]+"/wire/"+num)}))')
   content.append(f'(global_label {q(net)} (shape bidirectional) (at {lx} {piny} {180 if right else 0}) (effects (font (size 0.9 0.9)) (justify {"right" if right else "left"})) (uuid {uid(c["ref"]+"/label/"+num)}))')
  y+=slot
 content.append('(embedded_fonts no))');(OUT/(filename+'.kicad_sch')).write_text('\n'.join(content)+'\n')
# A navigable multi-sheet project root.
root=[f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {rootid}) (paper "A3") (lib_symbols)', '(title_block (title "ESP Wander custom circuit / REV A0") (rev "DRAFT NOT FOR FAB"))']
for page,filename in pages.items():
 x=25.4+(page-1)%2*180;y=40.64+(page-1)//2*63.5;sid=uid('sheet/'+filename)
 root.append(f'(sheet (at {x} {y}) (size 150 35.56) (stroke (width 0.254) (type default)) (fill (color 0 0 0 0)) (uuid {sid}) (property "Sheetname" {q(page_titles[page])} (at {x} {y-2} 0) (effects (font (size 1.0 1.0)) (justify left bottom))) (property "Sheetfile" {q(filename+".kicad_sch")} (at {x} {y+38} 0) (effects (font (size 1.0 1.0)) (justify left top))) (instances (project "wand" (path "/{rootid}" (page {q(page+1)})))))')
root.append('(text "SCHEMATIC DRAFT ONLY - NO ROUTED PCB / NO GERBERS / NO HARDWARE TEST" (at 25.4 260 0) (effects (font (size 1.5 1.5)) (justify left))) (embedded_fonts no))')
(OUT/'wand.kicad_sch').write_text('\n'.join(root)+'\n')
# The names in the embedded cache and local library must match for ERC comparison.
libout=['(kicad_symbol_lib (version 20250114) (generator "kicad_symbol_editor")']
for n in sorted(parts):libout.append(lib(n,parts[n]).replace(q('Wand:'+n),q(n),1))
libout.append(')');(OUT/'Wand.kicad_sym').write_text('\n'.join(libout)+'\n')
(OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Wand") (type "KiCad") (uri "${KIPRJMOD}/Wand.kicad_sym") (options "") (descr "Local reviewed-pin schematic draft symbols")))\n')
(OUT/'wand.kicad_pro').write_text(json.dumps({'meta':{'filename':'wand.kicad_pro','version':1}},indent=2)+'\n')
# Bundle referenced standard footprint files, preserving library names; this does not qualify physical land patterns.
fp_root=KICAD.parent.parent/'SharedSupport'/'footprints';fp_libs=set()
for info in parts.values():
 if not info['footprint']:continue
 family,footprint=info['footprint'].split(':',1);src=fp_root/(family+'.pretty')/(footprint+'.kicad_mod')
 if not src.exists():src=OUT/'footprints'/(family+'.pretty')/(footprint+'.kicad_mod')
 assert src.exists(),str(src)
 target=OUT/'footprints'/(family+'.pretty')/src.name;target.parent.mkdir(parents=True,exist_ok=True)
 if src.resolve()!=target.resolve():shutil.copy2(src,target)
 fp_libs.add(family)
(OUT/'fp-lib-table').write_text('(fp_lib_table (version 7) '+''.join(f'(lib (name {q(family)}) (type "KiCad") (uri "${{KIPRJMOD}}/footprints/{family}.pretty") (options "") (descr "Stock library copy; NOT production-qualified"))' for family in sorted(fp_libs))+')\n')
# Electrical calculations, not a measured current or runtime claim.
calcs={'charge_current_nominal_A':890/3570,'termination_USB500_nominal_A':.030*1210/3570,'termination_USB100_nominal_A':.010*1210/3570,'buck_voltage_nominal_V':.5*(1+560000/100000),'timer_hours_nominal':49.9*10*48/3600,'supply_design_intent':'3V3 regulator capability is not permission to exceed battery discharge rating','old_350mAh_battery_max_discharge_A':.525,'new_candidate':'KeepPower P1495U 3.6V 950mAh protected 14500','candidate_continuous_discharge_A':1.8,'candidate_external_charger_standard_A':.5,'candidate_manufacturer_url':'https://keeppower.com.cn/products_detail.php?id=661','candidate_mechanical_dimensions_not_locked':True,'battery_requires_measured_worst_case_current_and_thermal_validation':True,'camera_IO_V':2.8,'camera_core_V':1.5,'usb_input_default_mA':100,'usb_input_after_host_configuration_mA':500,'board_outline_budget_mm':[16,90],'layers_budget':4,'board_outline_and_routing_validated':False}
(ROOT/'calculations.json').write_text(json.dumps(calcs,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'project':str(OUT/'wand.kicad_sch'),'schematic_components':len(components),'part_types':len(parts),'pages_including_root':6,'calculations':calcs},ensure_ascii=False,indent=2))
