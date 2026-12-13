# 三个造型方向与板卡适配研究

## 当前阶段与结论
这不是又一轮“空壳STL交付”。本轮先比对真正的道具参考，再用官方板卡3D模型检查尺寸。尚未实物试装，不把外形通过等同于摄像头/语音功能通过。

首选A：哈利式自然木纹；B：赫敏式纤细藤纹；C：老魔杖式枝节。参考为The Noble Collection现有道具产品实拍；我们的中间轮廓为原创设计方向，不是道具1:1复刻。

## 官方外形参考
A The Wand of Harry Potter，编号7005：
https://noblecollection.com/Item--i-PRP-HP-7005
https://www.noblecollection.com/ItemImages/Large/PRP-HP-7005.jpg

B The Wand of Hermione，编号7021：
https://noblecollection.com/Item--i-PRP-HP-7021
https://www.noblecollection.com/ItemImages/Large/PRP-HP-7021.jpg

C Dumbledore's Wand，编号7145：
https://www.noblecollection.com/Item--i-PRP-HP-7145
https://www.noblecollection.com/ItemImages/Large/PRP-HP-7145.jpg

已取得并完整解码上述三张图片。Harry Potter Shop页面也已检索，但直接下载遇限流，所以采用授权道具生产商The Noble Collection的官方实拍，不使用来路不明的商品拼图或AI参考图。

## 造型方案（尺寸为本项目提案，不是原道具规格）

### A：哈利式自然木纹，推荐平衡方案
- 长350mm，局部握柄约30mm，杖尖5–6mm外径为外形目标。
- 深棕、局部粗糙握柄，自然收束到杖身；少纹理，不绕机械圆环。
- 更容易将握柄加厚解释为树皮/木结，而非把整个魔杖做成电动工具。
- 官方板卡完整包络纵向放入圆柱握柄的保守检查通过，但只在预留的局部等直径电子仓成立，不代表全部曲面内腔都通过。
- 镜头不能跟着整套板放在5mm杖尖；必须研究根部前向镜头/短FPC的布局，否则该外形不能实现目标。

### B：赫敏式纤细藤纹，外观优先方案
- 长365mm，局部握柄约26mm，细浅金棕配少量藤蔓。
- 三者最接近纤细传统魔杖，但不能说标准Sense总成有充足装配余量。
- 按2mm壁厚、每面0.6mm余量检查，标准板卡矩形包络不通过。
- 只能缩减硬件/连接器、重新布局或订制PCB；不能为让检查变绿而直接删光壳壁或取消装配余量。

### C：老魔杖式枝节，功能原型优先方案
- 长370mm，最大木结约34mm；木结间用细杆相连，而不是全长粗棍。
- 大木结藏电子仓，枝节藏接缝或功能孔，结构安排最宽裕。
- 板卡包络检查通过；大木结可以降低现成板安装难度，但仍非前向光学通过。
- 不是复制原作各节点尺寸，缩放比例仍需审美确认。

## 板卡实证：XIAO ESP32-S3 Sense

官方资料：
https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/
https://wiki.seeedstudio.com/xiao_esp32s3_sense_mic/
https://wiki.seeedstudio.com/xiao_esp32s3_pin_multiplexing/

官方机械模型原始下载：
https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/seeed-studio-xiao-esp32s3-sense-3d_model.zip

标称Sense尺寸21×17.8×15mm；官方提供的下载STEP包围盒实测约24.36×13.96×17.78mm（轴顺序取决于模型坐标，含突出结构）。不能只按21mm裸PCB来做壳。
官方页面提示出货相机版本会变化，下载的机械模型不保证对应当前OV5640版本，最终以采购批次和实物尺寸为准。

本轮实际执行：
1. 下载并导入官方STEP；模型包含103个实体。
2. 将最长24.36mm方向顺杖身放置，横截面约17.78×13.96mm。
3. 每面加0.6mm装配余量，外壳径向壁厚2mm，用保守矩形包络与圆形内腔做布尔差检查。
4. 此假设下外径下限约28.29mm：A 30mm通过，B 26mm不通过，C 34mm通过。
5. 已保存fit-results.json和三个STEP对照文件，程序compare_variants.py可重现结果。

注意：这不是最终壳体整体碰撞测试。尚未加入定位架、螺丝、弯线余量、侧面USB可插拔空间、天线及电池。A的尺寸余量很有限，需要选型后重新算。

## 最重要的光学问题

现成XIAO Sense摄像头光轴大致垂直于主板面。将板纵向放进细握柄后，原装摄像头会偏向侧面，而不是自动看向杖尖。

不能直接把“板子能塞进握柄”写成“指向摄像头已适配”。必须通过以下方式之一解决：
- 在握柄前端做不显眼的前向镜头/传感器安装位，使用已验证兼容的短FPC与匹配模组，同时验证前面的细杆不会遮挡视野。
- 若保持原装固定总成，重新设计光学折转/前向安装，但复杂度和外观代价必须独立评估。
- 将小型传感器放杖尖、主板放握柄则涉及较长DVP排线、线宽、供电与信号完整性，现阶段不作为已通过方案。

5–6mm杖尖是外观目标，未证明能容纳具体镜头；不能承诺隐藏相机后仍完全保持该尺寸。

## 语音和控制可行性边界

XIAO Sense含数字麦克风，但官方例程能录音不等于已经支持自定义中文咒语、按键直接唤醒或视觉＋语音满速并行。
建议工作流程：按键后低分辨率识别标记→锁定target→暂停/降低图像任务→短时固定命令词识别→确定性MQTT网关→HA受限动作→可信状态反馈。分时设计先于单芯片并行承诺。
保留外部局域网识别备选，但不把外包到云端作为默认快路径。

## 当前交付
- official-references.jpg：三个官方参考实拍。
- three-versions-and-board-fit.png：参考、原创轮廓与包络对照。
- official-board-envelope.json：官方STEP实测。
- fit-results.json：三种外径下的计算与布尔差结果。
- official_xiao_longitudinal.step：按杖身方向摆放的官方板卡模型。
- A/B/C_board_and_inner_envelope.step：局部内腔与官方板卡对照。

下一步先选择外观，再核实具体相机版本、短FPC和电池实物；不建议现阶段打印全部外壳或采购整套。
