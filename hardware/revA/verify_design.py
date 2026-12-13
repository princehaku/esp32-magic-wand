"""Verify exported KiCad connectivity independently of the schematic generator."""
from pathlib import Path
import json,collections,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
data=json.loads((ROOT/'circuit.json').read_text());components=data['components']
xml=ET.parse(ROOT/'checks/wand.xml').getroot()
assert {c['ref'] for c in components if c['kind']!='PWR_FLAG'}=={c.attrib['ref'] for c in xml.findall('./components/comp')},'Missing/extra exported components, possibly an unloaded child sheet'
assert len(xml.findall('./design/sheet'))==6,'Not all hierarchical sheets exported'
actual={}
for net in xml.findall('./nets/net'):
 for node in net.findall('node'):
  key=(node.attrib['ref'],node.attrib['pin'])
  assert key not in actual,('pin appears on multiple nets',key)
  actual[key]=net.attrib['name']
checked=0;nc_checked=0
for comp in components:
 if comp['kind']=='PWR_FLAG':continue # Logical-only ERC sources are intentionally absent from the PCB netlist.
 for pin,expected in comp['nets'].items():
  observed=actual.get((comp['ref'],pin))
  if expected is not None:
   assert observed==expected,(comp['ref'],pin,expected,observed)
   checked+=1
  else:
   assert observed is None or observed.startswith('unconnected-'),(comp['ref'],pin,'NC',observed)
   nc_checked+=1
kind=lambda name:next(c for c in components if c['kind']==name)
# Package-number cross-checks against primary datasheet pin tables.
assert kind('ESP32_S3_PICO_1_N8R8')['nets']['47']=='MIC_DATA'
assert kind('ESP32_S3_PICO_1_N8R8')['nets']['48']=='MIC_CLK_SOC'
assert kind('MAX17048')['nets']=={'1':'GND','2':'BAT','3':'BAT','4':'GND','5':None,'6':'GND','7':'AUX_SCL','8':'AUX_SDA','9':'GND'}
assert kind('DRV2605L')['nets']['6']=='+3V3'
assert kind('DRV2605L')['nets']['8']=='GND'
for comp in components:
 if comp['kind']=='SN74AXC8T245PW':
  assert comp['nets']['2']=='CAM_2V8' and comp['nets']['11']=='GND'
  assert comp['nets']['22']=='GND'
cam=kind('OV5640_FPC24')['nets']
assert cam['4']=='CAM_AVDD' and cam['10']=='CAM_1V5' and cam['11']=='CAM_2V8'
assert not any(n=='+3V3' for n in cam.values())
# Read real ERC output; no exclusion list or severity override is used.
erc=json.loads((ROOT/'checks/erc.json').read_text())
violations=[v for sheet in erc['sheets'] for v in sheet.get('violations',[])]
assert not violations,violations
calc=json.loads((ROOT/'calculations.json').read_text())
assert abs(calc['buck_voltage_nominal_V']-3.3)<1e-9
assert 0.245<calc['charge_current_nominal_A']<0.255
assert 6<calc['timer_hours_nominal']<7
budget_battery_A=3.3*.8/(3.0*.85)
assert budget_battery_A<calc['candidate_continuous_discharge_A']
assert budget_battery_A>calc['old_350mAh_battery_max_discharge_A']
summary={'status':'PASS: schematic connectivity only, NOT hardware qualification','erc_errors':0,'erc_warnings':0,'exported_connected_pin_assignments_verified':checked,'no_connect_assignments_verified':nc_checked,'component_count_including_2_power_flags':len(components),'physical_BOM_line_count':sum(c['kind']!='PWR_FLAG' for c in components),'net_count':len(xml.findall('./nets/net')),'design_peak_budget_3V3_A':.8,'assumed_min_battery_V':3.0,'assumed_conversion_efficiency':.85,'calculated_battery_current_budget_A':budget_battery_A,'does_not_prove':['footprint correctness','PCB routability or DRC','camera supply timing','DVP timing and signal integrity','RF impedance and antenna performance','battery compatibility and thermal safety','voice recognition or latency','mechanical assembly']}
(ROOT/'checks/verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
# Export real package pin to GPIO/net matrix, useful to subsequent firmware work.
mc=kind('ESP32_S3_PICO_1_N8R8');info=data['parts']['ESP32_S3_PICO_1_N8R8']
rows=['| SiP焊盘 | 信号 | 网络 |','|---|---|---|']
for pin,name,etype in info['pins']:
 rows.append(f'| {pin} | {name} | {mc["nets"][pin] or "NC / 不接"} |')
(ROOT/'GPIO.md').write_text('# MCU 管脚分配（SiP焊盘号，不是裸芯片封装号）\n\n'+'\n'.join(rows)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
