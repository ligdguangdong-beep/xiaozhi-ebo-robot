# 用 ESP32 小智板语音控制 EBO Max 机器人

> 把一块几十块钱的 ESP32-S3 语音板，变成 EBO Max 移动机器人的中文语音遥控器。
> 说一句「让 EBO 去客厅」，小智板听懂后通过 MCP 接口直接指挥机器人执行。

**语言 / Language：** 中文 | [English](README-EN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 演示视频

<video src="https://raw.githubusercontent.com/ligdguangdong-beep/xiaozhi-ebo-robot/main/assets/demo.mp4" controls width="100%"></video>

[如果视频无法播放，点这里下载观看](assets/demo.mp4) · 51 秒，展示对小智板说话后 EBO Max 实际执行动作。

---

## 这个项目解决什么问题

EBO Max 有自己的 App 和语音，但如果你想用一个**独立、可定制、能放在桌面的物理语音入口**控制它，
这个项目给出一条完整可复现的路径：

```
你说话 → ESP32 小智板拾音 → 自建语音后端 → 大模型理解意图
       → Function Calling → EBO MCP 接口 → 机器人执行动作
```

整套链路**不改动 EBO 本体**，只是通过它开放的 MCP HTTP 接口发指令。

- 硬件：ESP32-S3N16R8 开发板（淘宝常见的「小智 AI」1.54 寸屏套件）
- 后端：`xiaozhi-esp32-server`（ Docker 部署）
- 机器人：EBO Max，需要有自己的 MCP 访问凭证（见下文）
- 技术栈：WebSocket + MCP Streamable HTTP + Function Calling + 云端 ASR/LLM/TTS

### 硬件购买

实测使用的 ESP32-S3N16R8 / 1.54 寸屏小智 AI 套件（约 ¥71.9）：

[淘宝购买链接](https://item.taobao.com/item.htm?id=920737683178)

> 也可自行搜索「小智 AI ESP32-S3 1.54 寸屏」购买同类套件。
> 关键点：芯片是 **ESP32-S3N16R8**（16MB Flash + 8MB PSRAM），板型对应固件 `zhengchen-1.54tft-wifi`。
> 海外用户可搜索 `ESP32-S3 N16R8 1.54 inch TFT XiaoZhi AI dev board` 购买同类开发板。

### 如何获取 EBO MCP 接口凭证

在 **EBO Max 机器人配套 App** 中：

```
App 首页 → 编程 → MCP 接口
```

该页面会显示你的 MCP 服务地址（URL）和访问 Token，把它们填进
`deploy/data/.mcp_server_settings.json`。详见 `docs/04-EBO-MCP工具清单.md`。

---

## 效果

| 你说 | 机器人执行 |
|---|---|
| 「让 EBO 去客厅」 | 导航到客厅（需先建图） |
| 「让 EBO 拍张照片」 | 调用摄像头拍照 |
| 「EBO 巡逻」 / 「停止巡逻」 | 开始 / 停止巡逻 |
| 「EBO 回家」 | 返回充电座 |
| 「跟着我」 | 跟随模式 |
| 「EBO 还有多少电」 | 播报真实电量 |
| 「播首音乐」 / 「声音大点」 | 音乐播放与音量控制 |

> 实测：15 个 MCP 工具全部注册成功，`robot_take_photo`、`robot_status` 等调用正常。

---

## 目录结构

```
xiaozhi-ebo-robot/
├── README.md                      本文件（中文）
├── README-EN.md                   English version
├── assets/
│   └── demo.mp4                   演示视频（H.264，网页可直接播放）
├── docs/
│   ├── 01-架构与原理.md            链路是怎么打通的
│   ├── 02-后端部署.md              Docker 部署自建语音后端
│   ├── 03-固件烧录与配网.md        ESP32 烧录 + OTA 配网（含坑）
│   ├── 04-EBO-MCP工具清单.md       15 个工具的完整参数与枚举（实测）
│   ├── 05-提示词与体验优化.md      解决双语音叠加、ASR 慢、EBO 识别错误
│   ├── 06-FAQ.md                  常见问题
│   ├── 07-提示词模板-照着做.md     后端配置里的提示词（人设/热词模板）
│   ├── 08-给AI-Agent的一键提示词.md  ★ 小白入口：粘给 WorkBuddy/Codex 自动搞定
│   └── en/
│       └── 08-One-Prompt-for-AI-Agents.md  ★ 英文版 Agent 一键提示词
├── deploy/
│   ├── docker-compose.yml
│   └── data/
│       ├── .config.yaml.example         主配置模板（密钥用占位符）
│       ├── .mcp_server_settings.json.example  EBO MCP 配置模板
│       └── agent-base-prompt.txt         精简提示词模板
├── scripts/
│   ├── verify_ebo_mcp.py           验证 EBO MCP 连通性（纯标准库）
│   ├── verify_llm.py               验证大模型 Function Calling
│   └── 生成NVS配置.py              生成含 OTA 地址的 NVS 分区
└── firmware/
    └── README.md                   固件来源与说明
```

> 注：`docs/` 下的详细文档目前以中文为主，英文用户可用浏览器自动翻译阅读；
> `docs/en/08-One-Prompt-for-AI-Agents.md` 是完整英文版的一键提示词，可直接复制使用。

---

## 快速开始

### 🚀 最省事：让 AI Agent 替你做（推荐小白）

打开 **WorkBuddy** 或 **Codex**，新建对话，把
**[docs/08-给AI-Agent的一键提示词.md](docs/08-给AI-Agent的一键提示词.md)** 里的
「提示词正文」整段复制粘贴进去发送。之后 Agent 会引导你完成全部搭建，
你只需按提示提供 EBO Token、API Key、WiFi 密码，并在它要求时插 USB / 按 BOOT 键。

### 自己动手：手动流程

如果你想自己一步步来，按下面顺序读文档：

1. **准备硬件**：购买上方的 ESP32-S3 小智板套件
2. **获取 EBO MCP 凭证**：EBO Max App → 首页 → 编程 → MCP 接口，记下 URL 和 Token
3. **部署语音后端**：`deploy/` 下 `docker compose up -d`，填好两份配置模板（含提示词）
4. **烧录固件**：ESP32-S3 烧录官方 v2.5.2 合并固件
5. **配网指向自建后端**：通过 NVS 写入 OTA 地址，设备自动连上后端
6. **验证说话**：「让 EBO 拍张照片」

> ⚠️ **重要**：设备连的是 **OTA 地址**（`http://<你的电脑IP>:8003/xiaozhi/ota/`），
> 不是 WebSocket 地址。WebSocket 地址由后端在 OTA 响应里自动下发。

---

## 安全须知

- 本仓库**不含任何真实密钥**。所有 Token / API Key 均为占位符。
- `deploy/data/` 下的真实配置文件 `.config.yaml` 和 `.mcp_server_settings.json` 已被 `.gitignore` 排除，请**不要**提交。
- 如果你在别处分享配置，务必先删除 Authorization 和 api_key 字段。
- Token 等同于机器人控制权，不要发给陌生人，也不要粘贴到公开聊天/截图里。
- 本项目为个人实践，**与 EBO 官方、小智官方无关联**。

---

## 已知限制

- 需要 EBO 已建图，否则 `robot_navigate` / `robot_go_home` 等导航类工具会失败
- 后端默认跑在一台常开的电脑上；电脑关机后整套语音控制不可用（可迁移到 NAS / 云服务器）
- RTSP 视频回传到小智屏幕尚未实现，当前只做语音控制
- 语音识别依赖云端 API，需要联网
- 界面语言为中文；英文用户可使用一键提示词让 Agent 全程用英文引导

---

## 致谢

- [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) — ESP32 固件
- [xinnan-tech/xiaozhi-esp32-server](https://github.com/xinnan-tech/xiaozhi-esp32-server) — 语音后端
- MCP (Model Context Protocol) — 工具调用协议

## License

MIT © 2026
