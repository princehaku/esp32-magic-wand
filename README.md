# ESP32-Magic-Wand

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Platform](https://img.shields.io/badge/platform-ESP32%20%7C%20ESP32--S3%20%7C%20ESP32--C3-green.svg)
![Framework](https://img.shields.io/badge/framework-ESP--IDF%20%7C%20Arduino-orange.svg)

**ESP32-Magic-Wand** 是一个基于乐鑫（Espressif）ESP32 系列芯片打造的开源体感智能魔杖项目。通过内置 IMU 姿态传感器实时捕捉挥动轨迹，结合手势识别算法（规则匹配 / TinyML）触发“咒语”，实现声光互动、红外遥控以及 Wi-Fi/BLE 智能家居控制（如接入 Home Assistant / MQTT）。

> **Keywords:** `esp32-magic-wand`, `ESP32`, `Magic Wand`, `智能魔杖`, `体感手势识别`, `IMU`, `TinyML`, `Smart Home`, `Home Assistant`, `开源硬件`

---

## 核心特性 (Key Features)

* **体感手势识别**：通过 6 轴/9 轴 IMU 采集加速度与角速度数据，支持自定义挥动轨迹（如画圈、Z字、上挑、下劈）。
* **声光反馈**：支持 WS2812B 幻彩灯珠与蜂鸣器/扬声器，不同咒语对应独立的灯效与音效。
* **多协议控制**：支持通过 Wi-Fi (MQTT / Webhook)、BLE 或红外发射管（IR）控制家电与智能设备。
* **低功耗与便携**：支持锂电池供电与自动休眠唤醒，适配 3D 打印魔杖外壳。

---

## 硬件清单与接线 (Hardware & Wiring)

| 组件 | 推荐型号 | 接口 | 默认引脚 (示例) | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| **主控** | ESP32-C3 / ESP32-S3 Mini | - | - | 推荐超小体积封装，方便塞入杖身 |
| **姿态传感器** | MPU6050 / QMI8658 / LSM6DS3 | I2C | `SDA: GPIO8`, `SCL: GPIO9` | 用于捕捉挥动轨迹 |
| **灯效模块** | WS2812B RGB LED | GPIO | `DIN: GPIO4` | 杖尖发光反馈 |
| **红外发射 (可选)** | 940nm 红外发射管 | GPIO | `IR: GPIO5` | 模拟传统遥控器信号 |
| **按键/触摸** | 轻触开关 / 电容触摸 | GPIO | `BTN: GPIO2` | 按住施法或唤醒设备 |
| **电源** | 3.7V 锂电池 (如 14500/软包) | - | - | 配合充放电管理模块 |

---

## 咒语与手势映射 (Spell Mapping)

| 手势轨迹 | 咒语名称 | 灯光效果 | 触发动作 (示例) |
| :--- | :--- | :--- | :--- |
| **向上挑起** | Lumos (荧光闪烁) | 暖白光渐亮 | 打开客厅主灯 (MQTT) |
| **向下挥动** | Nox (诺克斯) | 灯光熄灭 | 关闭客厅主灯 (MQTT) |
| **画圆 (顺时针)** | `[自定义]` | 蓝色呼吸灯 | 切换空调/风扇开关 (IR) |
| **Z 字挥动** | `[自定义]` | 紫色闪烁 | 触发 Home Assistant 场景 |

---

## 快速开始 (Quick Start)

### 1. 环境准备
* **开发工具**：VS Code + PlatformIO（或 Arduino IDE `>= 2.0` / ESP-IDF `>= v5.0`）
* **核心依赖**：`[例如：Adafruit_MPU6050, FastLED, PubSubClient]`

### 2. 编译与烧录
```bash
# 克隆仓库
git clone [https://github.com/](https://github.com/)<你的用户名>/esp32-magic-wand.git
cd esp32-magic-wand

# 修改 Wi-Fi、MQTT 及引脚配置
cp include/config.example.h include/config.h

# 编译并烧录固件
pio run --target upload

# 查看串口调试日志
pio device monitor -b 115200
