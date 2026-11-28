# Voice-Control an EBO Max Robot with an ESP32 XiaoZhi Board

> Turn a ~$10 ESP32-S3 voice board into a physical, customizable Chinese/English voice remote
> for the EBO Max mobile robot. Say "EBO, take a photo" and the board understands you and
> commands the robot through its MCP API.

**Language / 语言：** [中文](README.md) | English

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## Demo video

![Demo preview (looping GIF)](assets/demo-preview.gif)

[▶ Open the full video (51 s, with audio, 6 MB MP4)](assets/demo.mp4) · Real voice commands driving the EBO Max robot.

> The GIF is a silent preview; the full MP4 includes the spoken commands and the robot's actions.

---

## What this project solves

EBO Max has its own app and voice assistant, but if you want a **separate, customizable,
desk-ready physical voice interface** to control it, this project provides a complete,
reproducible path:

```
You speak → ESP32 XiaoZhi board picks up audio → self-hosted voice backend → LLM understands intent
          → Function Calling → EBO MCP API → robot executes the action
```

The whole chain **does not modify the EBO robot itself** — it simply sends commands through
the MCP HTTP interface that EBO already exposes.

- **Hardware**: ESP32-S3N16R8 board (the common "XiaoZhi AI" 1.54-inch TFT kit on Taobao)
- **Backend**: `xiaozhi-esp32-server` (Docker deployment)
- **Robot**: EBO Max, requiring your own MCP access credentials (see below)
- **Stack**: WebSocket + MCP Streamable HTTP + Function Calling + cloud ASR/LLM/TTS

### Hardware purchase

The exact kit used for testing: ESP32-S3N16R8 with a 1.54-inch TFT display (~¥71.9):

[Taobao purchase link](https://item.taobao.com/item.htm?id=920737683178)

> Taobao ships internationally in many countries; you can also search for
> `ESP32-S3 N16R8 1.54 inch TFT XiaoZhi AI dev board` on AliExpress or other retailers.
> Key requirement: **ESP32-S3N16R8** (16MB Flash + 8MB PSRAM). The firmware board type is
> `zhengchen-1.54tft-wifi`.

### How to get your EBO MCP credentials

In the **EBO Max companion App**:

```
App home → Programming (编程) → MCP Interface (MCP接口)
```

That page shows your MCP server URL and access token. Put them into
`deploy/data/.mcp_server_settings.json`. See `docs/04-EBO-MCP工具清单.md` for details
(Chinese document; browser auto-translate works well).

---

## What you can say

| You say | Robot does |
|---|---|
| "EBO, go to the living room" | Navigate to the living room (mapping required) |
| "EBO, take a photo" | Take a photo with its camera |
| "EBO, patrol" / "Stop patrolling" | Start / stop patrol |
| "EBO, go home" | Return to the charging dock |
| "Follow me" | Enter follow mode |
| "How much battery does EBO have?" | Report the real battery level |
| "Play some music" / "Turn it up" | Music playback and volume control |

> Verified: all 15 MCP tools registered successfully; `robot_take_photo`, `robot_status`,
> and others were called successfully.

---

## Repository layout

```
xiaozhi-ebo-robot/
├── README.md                       Chinese version (this project's primary README)
├── README-EN.md                    English version
├── assets/
│   ├── demo.mp4                    Full demo video (H.264, 51 s, with audio)
│   └── demo-preview.gif           Looping preview embedded in the READMEs
├── docs/
│   ├── 01-架构与原理.md             How the chain works
│   ├── 02-后端部署.md              Docker deployment of the voice backend
│   ├── 03-固件烧录与配网.md        ESP32 flashing + OTA provisioning (pitfalls included)
│   ├── 04-EBO-MCP工具清单.md       All 15 tools with full parameters and enums (measured)
│   ├── 05-提示词与体验优化.md      Fix double-audio, slow ASR, EBO misrecognition
│   ├── 06-FAQ.md                  Frequently asked questions
│   ├── 07-提示词模板-照着做.md     Copy-paste prompts for the backend config
│   ├── 08-给AI-Agent的一键提示词.md   One-click prompt for WorkBuddy/Codex (Chinese)
│   └── en/
│       └── 08-One-Prompt-for-AI-Agents.md  ★ One-click prompt in English
├── deploy/
│   ├── docker-compose.yml
│   └── data/
│       ├── .config.yaml.example               Main config template (placeholders only)
│       ├── .mcp_server_settings.json.example  EBO MCP config template
│       └── agent-base-prompt.txt              Concise persona prompt
├── scripts/
│   ├── verify_ebo_mcp.py           Verify EBO MCP connectivity (stdlib only)
│   ├── verify_llm.py               Verify LLM Function Calling
│   └── 生成NVS配置.py              Generate the NVS partition containing the OTA URL
└── firmware/
    └── README.md                   Firmware source and notes
```

> Note: most detailed docs under `docs/` are currently in Chinese. Browser auto-translation
> handles them well. The `docs/en/08-One-Prompt-for-AI-Agents.md` file is a complete English
> one-click prompt you can copy directly into an AI agent.

---

## Quick start

### 🚀 Easiest: let an AI agent do it for you (recommended for beginners)

Open **WorkBuddy** or **Codex**, start a new conversation, and paste the entire
"Prompt" block from
**[docs/en/08-One-Prompt-for-AI-Agents.md](docs/en/08-One-Prompt-for-AI-Agents.md)**
(use the Chinese version [here](docs/08-给AI-Agent的一键提示词.md) if you prefer).

The agent will guide you through the whole setup. You only need to provide your EBO token,
an LLM API key, your WiFi password, and physically plug in USB / press the BOOT button when asked.

### Manual setup

If you prefer to do it yourself, follow the docs in this order:

1. **Get the hardware**: buy the ESP32-S3 XiaoZhi board kit linked above.
2. **Get EBO MCP credentials**: EBO Max App → Home → Programming → MCP Interface; note the URL and token.
3. **Deploy the voice backend**: run `docker compose up -d` in `deploy/`, fill in the two config templates.
4. **Flash the firmware**: flash the official v2.5.2 merged firmware to the ESP32-S3.
5. **Point provisioning at your backend**: write the OTA URL into NVS; the device will connect automatically.
6. **Test the voice**: say "EBO, take a photo".

> ⚠️ **Important**: the device connects to the **OTA address**
> (`http://<your-computer-IP>:8003/xiaozhi/ota/`), not the WebSocket address.
> The backend automatically delivers the WebSocket address in the OTA response.

---

## Security notes

- This repository contains **no real credentials**. All tokens and API keys are placeholders.
- The real config files `.config.yaml` and `.mcp_server_settings.json` under `deploy/data/`
  are excluded by `.gitignore` — please **do not** commit them.
- Before sharing a config elsewhere, remove the `Authorization` and `api_key` fields.
- Your token is equivalent to control of your robot. Do not share it in public chats or screenshots.
- This is a personal project, **not affiliated with EBO or the XiaoZhi project**.

---

## Known limitations

- EBO must have a map built, otherwise navigation tools such as `robot_navigate` / `robot_go_home` fail.
- The backend runs on an always-on computer by default; turn it off and voice control stops working
  (you can migrate it to a NAS or cloud server).
- RTSP video feed to the XiaoZhi screen is not implemented yet — voice control only.
- Speech recognition uses a cloud API and requires internet access.
- The device UI is in Chinese. English speakers can use the one-click prompt above so the agent
  guides the whole process in English.

---

## Credits

- [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) — ESP32 firmware
- [xinnan-tech/xiaozhi-esp32-server](https://github.com/xinnan-tech/xiaozhi-esp32-server) — voice backend
- MCP (Model Context Protocol) — tool-calling protocol

## License

MIT © 2026
