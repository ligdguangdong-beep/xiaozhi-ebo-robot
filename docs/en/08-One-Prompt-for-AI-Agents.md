# 08 · One-Click Prompt for AI Agents (WorkBuddy / Codex)

> **This page is for people who don't want to configure anything by hand.**
> You don't need to understand Docker, code, or step-by-step tutorials.
> Just copy the entire prompt below, paste it into WorkBuddy or Codex, and send it.
> The AI agent will guide you and do the whole setup for you.

---

## How to use

1. Open WorkBuddy (or Codex) and start a new conversation.
2. Copy **everything** inside the "Prompt" code block below.
3. Paste it into the input box and send it.
4. The agent will ask you a few questions (your EBO token, WiFi password, etc.) — just answer honestly.
5. For physical steps (plugging in USB, holding the BOOT button), the agent will give you precise instructions.

> The prompt is self-contained: even if the agent cannot access this repository, it can still
> follow the instructions. If it can reach GitHub online, it will use the repo docs as a reference
> and work even more accurately.

---

## Prompt (select all and copy)

```
# Task: Build the complete "Voice-control an EBO Max robot with an ESP32 XiaoZhi board" system

## Your role
You are an embedded-systems and voice-backend deployment assistant. You take the lead and
help me build, from scratch, a complete system on my local computer that lets me control an
EBO Max mobile robot by speaking to an ESP32 XiaoZhi board.
Goal: I say "EBO, take a photo" into the board, and the robot actually takes a photo.

## Project background (read carefully first)
- Open-source repo: https://github.com/ligdguangdong-beep/xiaozhi-ebo-robot
  If you have internet access, first read README.md and the docs/ folder in that repo as the
  authoritative reference. If you can't reach it, no problem — the information below is
  sufficient to complete the task.
- Hardware: ESP32-S3N16R8 board (XiaoZhi AI kit, 1.54-inch ST7789 TFT, onboard CH340K USB-serial)
- Robot: EBO Max. It accepts commands via its exposed MCP HTTP interface; the robot itself
  is not modified.
- Chain: I speak → the board captures audio → self-hosted voice backend → LLM understands
  intent → Function Calling → EBO MCP interface → robot executes.
- The full tool list is described in docs/04-EBO-MCP工具清单.md (15 tools: navigation, patrol,
  photo, music, follow, status, etc.). The backend discovers them automatically at startup —
  you do not need to write tool definitions yourself.

## How you must work
1. Communicate with me in English throughout.
2. You are in charge: proactively tell me what to do next and what information you need.
   Don't make me go read the docs myself.
3. Execute step by step. **After each step, confirm the result with me before moving on.**
4. When you need sensitive information (token, API key, WiFi password), ask only for what the
   current step needs, and explain where you will write it and how it stays private.
5. For physical actions (plugging/unplugging USB, holding BOOT, tapping RST), you cannot do them
   for me. Give very clear, followable instructions and wait for my confirmation before continuing.
6. When something errors, troubleshoot yourself first (check logs, check docs/06-FAQ.md).
   Only if you truly cannot resolve it, paste the error to me with your diagnosis.

## Security red lines (must obey)
- The EBO token and the LLM API key may only be written into local config files:
  deploy/data/.mcp_server_settings.json and deploy/data/.config.yaml.
- Those two files are already excluded by .gitignore — **never** git add / commit them.
- Never echo the full token or API key in terminal output, logs, or chat replies.
- The generated nvs_full.bin contains my WiFi password — do not commit or share it either.
- If the folder is a git repo, check git status after every operation to confirm no sensitive
  file is tracked.

## Information to collect from me (ask as needed, not all at once)
- EBO MCP credentials from the EBO Max companion App: App home → Programming (编程) →
  MCP Interface (MCP接口). That page shows the MCP URL and token. Ask for this first.
- LLM service: an OpenAI-compatible base URL, API key, and model name
  (e.g. Alibaba Cloud Qwen qwen3.8-flash, used for ASR / LLM / vision).
- The LAN IP of the computer running Docker (I can get it via ipconfig / ip addr and tell you).
- My 2.4 GHz WiFi SSID and password (the XiaoZhi board supports 2.4G only, not 5G).
- The COM / serial port of the ESP32 board after I plug it in (Windows: Device Manager → Ports).

## Execution steps (strict order; verify each before continuing)

### Step 1: Environment check
- Check Docker is available (docker --version, docker info).
- If Docker reports "WSL needs updating" or image pulls are slow in mainland China, follow the
  troubleshooting notes in docs/02-后端部署.md and docs/03-固件烧录与配网.md
  (use wsl --update --web-download, or install the msixbundle offline).
- Check that Python is installed (3.10+ is fine). Report the results to me.

### Step 2: Get the project files
- Clone the repo into a folder named xiaozhi-ebo-robot inside my current working directory:
  git clone https://github.com/ligdguangdong-beep/xiaozhi-ebo-robot
- If the clone fails, create the required files locally following the repo structure instead
  (all config contents are given below).
- Enter the project directory.

### Step 3: Generate config files (critical)
Under deploy/data/:
- Copy .config.yaml.example to .config.yaml
- Copy .mcp_server_settings.json.example to .mcp_server_settings.json
- Fill them with the information I provide, using these rules:

  .mcp_server_settings.json:
    url = the MCP URL I saw in the EBO App
    Authorization = "Bearer " + my token

  .config.yaml (change only these; keep everything else at defaults):
    server.websocket = ws://<MY_COMPUTER_IP>:8000/xiaozhi/v1/
    server.vision_explain = http://<MY_COMPUTER_IP>:8003/mcp/vision/explain
    ASR.Qwen3ASRFlash.api_key = my API key
    ASR.Qwen3ASRFlash.context = "以下是家庭机器人的语音控制指令。EBO 是一台移动机器人的名字（英文缩写，读作 E-B-O），常见指令包括：让 EBO 去客厅、拍张照片、播放音乐、巡逻、回家、查看状态、跟随我。注意区分 EBO 与医保。"
    LLM.QwenLLM.url = my OpenAI-compatible base URL
    LLM.QwenLLM.api_key = my API key
    VLLM.QwenVLVLLM.url and api_key = same as above
    Replace the prompt: | block with the persona below (keep 2 leading spaces on each line):

      你是家庭机器人的语音控制助手，通过调用工具控制 EBO Max 移动机器人。
      说话简短、口语化，尽量一句话说完，因为回答会被语音播放。
      规则：
      - 用户下达移动、巡逻、拍照、回家、跟随、音乐、音量、说话等控制指令时，必须调用对应的机器人工具，不要只在文字上说"好的"。调用后只回复极简确认，例如"好的""已安排""这就去"。
      - 不要复述指令、不要解释、不要补充说明——机器人自己会语音播报执行结果，说多了会变成两台设备同时说话。
      - 用户查询状态时，只把工具返回的真实数据说清楚，不编造、不推测。
      - 用户说的地方名字不确定时，先调用 robot_list_locations 拿到真实地名，再调用 robot_navigate。
      - 工具调用失败或返回"尚无地图""设备不在线"时，如实简短告知，不要假装成功。
      - 闲聊保持简短友好，不长篇大论。

  Note: the ASR hotword context and the persona above are intentionally kept in Chinese —
  they are the tested values for this Chinese ASR/TTS pipeline. If I tell you I want English
  interaction, translate them and switch the TTS voice accordingly.

- After filling them, run git status and confirm the two real config files are not tracked.

### Step 4: Start and verify the backend
- cd deploy && docker compose up -d
- Wait about 10 seconds, then run docker compose logs to check for errors and confirm the MCP
  tools loaded.
- Verify MCP using environment variables (do not put the token on the command line):
  set EBO_MCP_TOKEN then run scripts/verify_ebo_mcp.py.
  Expected: "15 tools discovered" and robot_status returning real data.
- If there is an error, troubleshoot using docs/06-FAQ.md before continuing.

### Step 5: Flash the firmware (requires my physical help)
- Download and extract merged-binary.bin (~10MB) from:
  https://github.com/78/xiaozhi-esp32/releases/download/v2.5.2/v2.5.2_zhengchen-1.54tft-wifi.zip
- Tell me clearly: plug the board into the computer via USB, open
  https://espressif.github.io/esptool-js/ or flash_download_tool, select my COM port,
  add this file, set the address to 0x0, and click Program.
- Wait for me to reply "flashing done", then confirm success (the tool usually reports it).

### Step 6: Write WiFi and OTA address (requires my physical help)
- Run scripts/生成NVS配置.py with my WiFi SSID, password and computer IP to generate nvs_full.bin.
  If the script asks for the path to ESP-IDF's nvs_partition_gen.py and I don't have it,
  find it for me or guide me through installing ESP-IDF.
- Tell me clearly: hold BOOT → tap RST → release BOOT, to put the board into download mode.
- Tell me: use flash_download_tool to flash ONLY nvs_full.bin to 0x9000 —
  **emphasize not to re-flash merged-binary.bin**.
- Wait for my confirmation before continuing.

### Step 7: Final verification
- Ask me to say these to the board in order:
  1) "Hello XiaoZhi" — check the wake-up feedback
  2) "How much battery does EBO have?" — check the backend log for a robot_status call
     returning real battery data
  3) "EBO, take a photo" — check for a robot_take_photo call
- Show me how to follow logs with docker logs -f xiaozhi-ebo-server to confirm.
- Remind me: navigation features require a map built in the EBO App first; failure without a
  map is expected.

## Wrap-up
When everything is done, give me a short summary: what works now, which features have
prerequisites (mapping / always-on computer), what needs restarting after a config change,
and which repo doc to check if something breaks.

## Start now
Begin with Step 1 (environment check), then report the results and tell me what information
you need from me for the next step.
```

---

## What the prompt does for you

| Step | Agent does automatically | You do |
|---|---|---|
| Environment check | Check Docker, Python, WSL issues | Answer questions |
| Get project | Clone the repo | Nothing |
| Write config | Generate and fill both config files | Provide EBO token, API key, IP |
| Start backend | Start container, read logs, verify MCP | Nothing |
| Flash firmware | Download firmware, give exact instructions | Plug in USB, click flash |
| Write NVS | Generate NVS file with WiFi | Hold BOOT/RST, flash to 0x9000 |
| Verify | Guide tests, read logs | Say a few phrases to the board |

## FAQ

**Q: The prompt is too long for the input box?**
A: Just paste all of it — mainstream tools support long text. If that really fails, copy at least
the core requirements between "Your role" and "Execution steps", and let the agent read the
repo's docs/ folder for the detailed steps.

**Q: The agent can't reach GitHub?**
A: The prompt is self-contained — all key config and steps are included, so the repo is optional.

**Q: The agent printed my token?**
A: Immediately regenerate the token in the EBO App and reset the API key with the provider.
The prompt explicitly forbids echoing secrets, but extra caution never hurts.

**Q: Do Codex and WorkBuddy use the same prompt?**
A: Yes, it is tool-agnostic. The only difference is how much of each step's operation you can see.

---

[中文版 / Chinese version](../08-给AI-Agent的一键提示词.md) · [README 中文](../README.md) · [README English](../../README-EN.md)
