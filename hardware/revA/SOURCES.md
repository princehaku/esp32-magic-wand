# 原厂资料与核对范围

以下是本稿采用的原厂来源；数值和管脚应在锁定实际批次后再次核对。文档引用不是原厂对本设计的认证。

| 器件 | 原厂资料 | 本次用途 |
|---|---|---|
| ESP32-S3-PICO-1 | https://documentation.espressif.com/esp32-s3-pico-1_datasheet_en.pdf | SiP焊盘号、N8R8保留IO、集成晶振/存储、供电/启动/RF外围；已有PDF为v1.2 |
| 固定焦OV5640模组 | https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/new-res/OV5640_Camera_Module_Specification.pdf | 固定模组机械、24针顺序、电源域；不套用到其他同针数模组 |
| BQ24074 | https://www.ti.com/lit/ds/symlink/bq24074.pdf | 管脚、USB100/500、ISET/ITERM/TMR公式、NTC、动态电源路径 |
| TPS63802 | https://www.ti.com/lit/ds/symlink/tps63802.pdf | DLA管脚、反馈、电感、电容和布局限制 |
| TLV700 | https://www.ti.com/lit/ds/symlink/tlv700.pdf | DCK SC70-5封装、使能、去耦与固定电压版本 |
| SN74AXC8T245 | https://www.ti.com/lit/ds/symlink/sn74axc8t245.pdf | PW与其他封装不同；DIR1/DIR2真值表、掉电隔离 |
| SN74AXC1T45 | https://www.ti.com/lit/ds/symlink/sn74axc1t45.pdf | DBV管脚、方向控制、电源域和掉电隔离 |
| MP34DT06J | https://www.st.com/resource/en/datasheet/mp34dt06j.pdf | PDM、1.6–3.6V、1=Vdd/2=LR/3=CLK/4=DOUT/5=地环；原厂PDF直下载失败，已通过原厂文档的搜索索引核对这些内容，不声称PDF已归档 |
| DRV2605L | https://www.ti.com/lit/ds/symlink/drv2605l.pdf | DGS管脚、6脚可接VDD、REG去耦、ERM校准要求 |
| MAX17048 | https://www.analog.com/media/en/technical-documentation/data-sheets/max17048-max17049.pdf | TDFN与WLP区分、VDD/地/SCL/SDA脚号、CELL脚在单节型号不内部使用、EP接地 |
| USBLC6-2 | https://www.st.com/resource/en/datasheet/usblc6-2.pdf | USB ESD器件；实物封装/ESD布局仍待生产复核 |
| 新电池电气候选 | https://keeppower.com.cn/products_detail.php?id=661 | P1495U，950mAh/3.6V，连续放电1.8A，外部锂电充电器标准充电0.5A；机械尺寸未锁定 |
| 旧350mAh电池 | ../../materials/datasheets/battery-2750-350mAh.pdf | 原始最大连续放电525mA，不按“350mAh”推定足够峰值功率 |

本地 `datasheets/` 保存成功下载的TI/ADI资料。ESP32与相机原始PDF继续位于项目 `research/three-variants/`，不重复复制。中文描述和电路图是本项目原创工程初稿。

标准封装副本来自 KiCad 10.0.8 随附库，不代表这些封装已经独立复核。上游及许可：

- https://gitlab.com/kicad/libraries/kicad-footprints
- https://github.com/KiCad/kicad-footprints/blob/master/LICENSE.md

若制作正式PCB，应重新检查上游封装、厂商推荐焊盘和焊接工艺，不能仅依赖库文件能加载。
