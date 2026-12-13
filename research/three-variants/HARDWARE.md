# 三款造型的硬件适配结论

## 选型建议

A哈利式自然木纹＋XIAO ESP32-S3 Sense用于第一轮功能验证；C老魔杖枝节有更多空间余量；B赫敏式纤细藤纹应按定制PCB路线研究。尚未完成实物、摄像头视场或语音性能验收。不要把“包络检查通过”理解成“能做完并装进这个壳”。

## 三种硬件路线

| 候选 | 官方尺寸/已验证测量 | 音视频基础 | 适配判断 |
|---|---|---|---|
| Seeed XIAO ESP32-S3 Sense | 标称21×17.8×15mm；已下载官方STEP，实际全体包围盒约24.36×13.96×17.78mm | 8MB Flash＋8MB PSRAM，PDM麦克风，相机批次可能不同 | 推荐原型；先在握柄纵向布局，再解决镜头前向安装 |
| Waveshare ESP32-S3-CAM-OV5640 | 官方机械图37×37mm；32.6mm是孔中心距，不是PCB宽度 | 官方资料列OV5640、双麦、ES7210/ES8311；不是已经实现中文离线咒语的固件 | 不推荐装入三款细魔杖，适合作为桌面开发参考 |
| ESP32-S3-PICO-1-N8R8定制PCB | SiP器件约7×7×0.96mm；不是整块板尺寸；本项目尚无定制PCB | 8MB Flash＋8MB PSRAM；相机、麦克风、电源、天线等另设计 | B款的研究路线，不是现成替代板，也不保证最终板有多小 |

## 已实际核验

1. 下载并导入Seeed官方完整STEP，记录103个实体和全体包围盒；沿长轴摆放后，以矩形保守包络做实体布尔差。
2. 壁厚2mm、每面间隙0.6mm假设下，该包络需要圆形握柄外径约28.29mm。A 30mm和C 34mm通过局部包络检查，B 26mm不通过。余量尚未包含定位架、接插件、曲面内壁、电池、天线以及USB插拔空间。
3. 已下载并查看Waveshare官方机械图，确认37mm主板和32.6mm孔距，不能把孔距误作尺寸。
4. 已下载并读取Seeed固定焦OV5640规格PDF，性能表明确写8.5×8.5×4.5mm（±0.1mm）；其视场资料存在表格/图示不一致，不能选一个角度直接定窗口。
5. 已下载并读取乐鑫PICO-1官方数据手册：SiP整合Flash/PSRAM及部分外围，但不是带相机、充电和天线的完整7mm系统。

## 尖端约束：之前的细杖尖方案不能直接装现成镜头

按8.5mm方形摄像头头部的保守包络，方形对角线约12.02mm；外径12mm的圆管连完整方形包络都没有余量，更没有壁厚。完整机械图的FPC尾端还宽约12.5mm。

外径12mm、径向壁厚1mm时内径10mm，完整正方形包络边长最多约7.07mm。这只是几何界限，不等于相机安装承诺。

因此：
- 若用这个OV5640模块做前视杖尖，必须接受前端尺寸与造型调整，按实际模组、排线和壁厚重新画，不再承诺5–6mm尖端。
- 若要保留细尖端，可研究握柄前方偏轴镜头，独立支架和短FPC静态弯曲，验收细杆是否挡住瞄准中心以及视差标定。
- 相机塞握柄中线、朝前看，但长杆也在该中线上，会挡住目标；不能靠软件消除真实遮挡。
- 不直接做数百毫米DVP排线；当前没有信号完整性测试证据。

厂家并未为本项目具体短FPC提供90度折弯适配保证。不能沿加强板、金手指或器件区域折弯，也不能仅凭“24Pin”把不同品牌模组互插。

## 语音与响应

官方ESP-SR文档支持离线中文命令识别；固定咒语仍需训练/配置并测混淆率，按键直接进入命令窗口仍需验证。

建议分阶段调度：按键选中时低分辨率视觉→绑定目标会话→短时间固定咒语识别→HA执行→可信状态反馈。减少视觉任务后仍需通过超时、IMU或重新确认避免转向后控制旧目标。

摄像头与PDM麦克风在S3上不能简单认为必然抢同一个I2S，但CPU、内存带宽、DMA、PSRAM、Wi-Fi仍需联合实测；不要把录音例程、拍照例程分别成功说成联合低延迟已通过。

## 电池与安全

没有选定电池，不承诺续航。XIAO板版本与Waveshare版本的充电电流/供电电路不同，采购后必须核对实际PCB原理图，不能拿旧版参数指导小电池充电。

XIAO当前V1.51原理图有分立USB/电池供电切换，不能误称完全没有电源路径；也不能当作已验证的完整动态负载管理。Waveshare的板版本会改变充电电阻及充电电流，需特别注意小容量电池。

PICO方案需自行设计充电、3.3V稳压、电池保护及电源路径；满电4.2V锂电不能直连其3.0–3.6V供电。全部以实际BOM、充电电流、温升和峰值负载试验验收。

## 原型验收顺序

1. A或C方向选一个；B保留作外观优先的定制版。
2. 买/借一套明确版本XIAO Sense，桌面完成标记识别、语音门控及HA受限动作；未验证前不采购全套。
3. 在无遮挡支架上确认前视镜头、短FPC和杆体完整视锥，不只检查中心线。
4. 核实实物尺寸，建立板、镜头、电池、USB、天线、声孔和固定架完整装配，再重画外壳。
5. 打印局部验证件；机械/温升/断网/误选测试通过后才打印完整壳并封装电池。

## 官方资料来源

Seeed规格、相机批次、机械模型：
https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/
https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/seeed-studio-xiao-esp32s3-sense-3d_model.zip

Seeed麦克风：
https://wiki.seeedstudio.com/xiao_esp32s3_sense_mic/

Seeed固定焦相机机械与规格（本地已下载）：
https://files.seeedstudio.com/wiki/xiaos3-sscma/OV5640-8225N-120.pdf

Seeed另售长FPC自动对焦模块，不能与随板固定焦版混为一谈：
https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/new-res/OV5640_Camera_Module_Specification.pdf

Seeed V1.51原理图：
https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/new-res/202003753_XIAO%20ESP32S3%20Sense_V1.51_SCH_260611.pdf

Waveshare产品、机械图和版本信息：
https://www.waveshare.com/esp32-s3-cam-ov5640.htm
https://docs.waveshare.com/ESP32-S3-CAM-OVxxxx
https://www.waveshare.com/img/devkit/ESP32-S3-CAM-OVxxxx/ESP32-S3-CAM-OVxxxx-details-size.jpg
https://files.waveshare.com/wiki/ESP32-S3-CAM-OVxxxx/ESP32-S3-CAM-OVxxxx_Rev1.1.pdf

Espressif SiP官方手册（本地已下载）：
https://documentation.espressif.com/esp32-s3-pico-1_datasheet_en.pdf

Espressif相机驱动、I2S、语音：
https://github.com/espressif/esp32-camera
https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2s.html
https://docs.espressif.com/projects/esp-sr/zh_CN/latest/esp32s3/speech_command_recognition/README.html

这些来源支持器件能力与尺寸，不支持本项目已经达到低延迟、可靠识别或实物装配通过。
