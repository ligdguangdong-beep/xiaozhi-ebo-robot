# 固件说明

本仓库**不包含固件二进制文件**（体积大且随官方更新），请从官方渠道下载。

## 推荐固件

- 项目：[78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32)
- 版本：v2.5.2
- 板型：`zhengchen-1.54tft-wifi`（ESP32-S3N16R8 + 1.54 寸 ST7789 屏，淘宝常见套件）
- 直链：`https://github.com/78/xiaozhi-esp32/releases/download/v2.5.2/v2.5.2_zhengchen-1.54tft-wifi.zip`
-  releases 页：`https://github.com/78/xiaozhi-esp32/releases/tag/v2.5.2`

## 为什么用合并固件

解压后得到 `merged-binary.bin`（约 10MB），它把 bootloader + 分区表 + 应用打成一个文件。
烧录时偏移填 `0x0`，一个文件搞定，不易出错。

## 烧录工具（任选其一）

1. **网页烧录（最省事）**：https://espressif.github.io/esptool-js/
   - 选 COM 口 → 添加 `merged-binary.bin` → 地址 `0x0` → Program
2. **Flash Download Tool**：乐鑫官方 `flash_download_tool_3.9.7`，同样填 `0x0`
3. **命令行**：`esptool.py --port COMx --baud 921600 write_flash 0x0 merged-binary.bin`

板载 CH340K 串口芯片，电脑认不到端口需先装 CH340 驱动。

## 配网

烧录固件后还需要写入 WiFi 与自建 OTA 地址，详见 `../docs/03-固件烧录与配网.md`。
