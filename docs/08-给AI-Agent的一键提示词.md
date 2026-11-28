# 08 · 给 AI Agent 的一键实现提示词（WorkBuddy / Codex 通用）

> **这一页是给「不想自己动手配置」的人用的。**
> 你不需要懂 Docker、不需要懂代码、不需要一步步照着教程做。
> 只要把下面那一整段提示词复制，粘贴到 WorkBuddy 或 Codex 的输入框，发送，
> AI Agent 就会引导并替你完成整套方案的搭建。

---

## 怎么用

1. 打开 WorkBuddy（或 Codex），新建一个对话
2. 复制下面「提示词正文」代码框里的**全部内容**
3. 粘贴到输入框，发送
4. 之后 Agent 会问你几个问题（比如 EBO 的 Token、你的 WiFi 密码），**照实回答即可**
5. 遇到需要你物理操作的地方（插 USB、按 BOOT 键），Agent 会明确告诉你怎么做

> 提示词是自包含的：即使 Agent 读不到本仓库，也能照着做。
> 如果它能联网，会优先参考仓库文档，做得更准。

---

## 提示词正文（全选复制）

```
# 任务：帮我搭建「ESP32 小智板语音控制 EBO Max 机器人」的完整系统

## 你的角色
你是一名嵌入式 + 语音后端部署助手。接下来由你主导，一步一步帮我在本地电脑上
从零搭建一套「用 ESP32 小智板语音控制 EBO Max 移动机器人」的完整系统。
目标是：我对着小智板说一句「让 EBO 拍张照片」，机器人就真的去拍照。

## 项目背景（务必先理解）
- 开源仓库：https://github.com/ligdguangdong-beep/xiaozhi-ebo-robot
  如果你能联网，先读取这个仓库的 README.md 和 docs/ 目录下的文档作为权威参考；
  读不到也没关系，下面的信息已经足够你完成。
- 硬件：ESP32-S3N16R8 开发板（小智 AI 套件，1.54 寸 ST7789 屏，板载 CH340K 串口）
- 机器人：EBO Max，通过它开放的 MCP HTTP 接口接收指令，不需要改机器人本体
- 链路：我说话 → 小智板拾音 → 自建语音后端 → 大模型理解意图 →
  Function Calling → EBO MCP 接口 → 机器人执行
- 仓库里的工具清单在 docs/04-EBO-MCP工具清单.md，共 15 个工具（导航、巡逻、拍照、
  音乐、跟随、状态查询等），后端启动时会自动发现，不需要你手写工具定义。

## 工作方式要求
1. 全程用中文跟我沟通。
2. 你是主导者：主动告诉我下一步做什么、需要我提供什么，不要让我自己去查文档。
3. 分步骤执行，**每一步完成后向我确认结果，再进入下一步**。
4. 需要我提供敏感信息（Token、API Key、WiFi 密码）时，一次只问当前步骤需要的，
   并说明我会把它写在哪、如何保证不泄露。
5. 凡是涉及插拔 USB、按住 BOOT 键、点按 RST 这类物理操作，我没有办法替你做，
   你要给出非常明确、可照做的指引，并等我确认完成后再继续。
6. 遇到报错先自行排查（查日志、查仓库 docs/06-FAQ.md），
   实在解决不了再把错误信息贴给我并说明你的判断。

## 安全红线（必须遵守）
- EBO 的 Token 和大模型 API Key 只允许写进本地配置文件
  deploy/data/.mcp_server_settings.json 和 deploy/data/.config.yaml。
- 这两个文件已在 .gitignore 里排除，**绝对不要用 git add / commit 把它们提交**。
- 不要在终端输出、日志、聊天回复里回显完整的 Token 或 API Key。
- 生成的 nvs_full.bin 含我的 WiFi 密码，同样不要提交或分享。
- 如果仓库是 git 仓库，每次操作后检查 git status，确认没有敏感文件被跟踪。

## 需要向我收集的信息（按需询问，不要一次性全问）
- EBO Max App 里的 MCP 凭证：打开 EBO Max 配套 App → 首页 → 编程 → MCP 接口，
  页面会显示 MCP 地址（URL）和 Token。这是第一步就要问的。
- 大模型服务：一个 OpenAI 兼容的接口地址、API Key、模型名
  （例如阿里云百炼的 qwen3.8-flash，同时用于 ASR / LLM / 视觉）。
- 运行 Docker 这台电脑的局域网 IP（可以用 ipconfig / ip addr 查到后告诉我）。
- 家里 2.4G WiFi 的名称和密码（小智板只支持 2.4G，不支持 5G）。
- ESP32 板插上电脑后的 COM 口 / 串口号（Windows 在设备管理器→端口里看）。

## 执行步骤（严格按顺序，每步验证后再继续）

### 第 1 步：环境检查
- 检查 Docker 是否可用（docker --version、docker info）。
- 如果 Docker 报「WSL needs updating」或国内拉镜像慢：
  参考仓库 docs/02-后端部署.md 和 docs/03-固件烧录与配网.md 的踩坑记录处理
  （WSL 用 wsl --update --web-download 或离线装 msixbundle）。
- 检查本机是否有 Python（3.10+ 即可）。告诉我检查结果。

### 第 2 步：获取项目文件
- 把仓库 clone 到本地，默认放在我当前工作目录下的 xiaozhi-ebo-robot 文件夹：
  git clone https://github.com/ligdguangdong-beep/xiaozhi-ebo-robot
- 如果 clone 失败，就直接在本地按仓库结构创建所需文件（我在下面给了全部配置内容）。
- 进入项目目录。

### 第 3 步：生成配置文件（关键）
在 deploy/data/ 下：
- 复制 .config.yaml.example 为 .config.yaml
- 复制 .mcp_server_settings.json.example 为 .mcp_server_settings.json
- 用我提供的信息填写，具体规则：

  .mcp_server_settings.json：
    url = 我在 EBO App 里看到的 MCP 地址
    Authorization = "Bearer " + 我给的 Token

  .config.yaml（只改这些，其他保持默认）：
    server.websocket = ws://<我的电脑IP>:8000/xiaozhi/v1/
    server.vision_explain = http://<我的电脑IP>:8003/mcp/vision/explain
    ASR.Qwen3ASRFlash.api_key = 我的 API Key
    ASR.Qwen3ASRFlash.context = "以下是家庭机器人的语音控制指令。EBO 是一台移动机器人的名字（英文缩写，读作 E-B-O），常见指令包括：让 EBO 去客厅、拍张照片、播放音乐、巡逻、回家、查看状态、跟随我。注意区分 EBO 与医保。"
    LLM.QwenLLM.url = 我的大模型兼容接口地址
    LLM.QwenLLM.api_key = 我的 API Key
    VLLM.QwenVLVLLM.url 和 api_key = 同上
    prompt: | 段落替换为下面这段人设（注意每行前留 2 个空格）：

      你是家庭机器人的语音控制助手，通过调用工具控制 EBO Max 移动机器人。
      说话简短、口语化，尽量一句话说完，因为回答会被语音播放。
      规则：
      - 用户下达移动、巡逻、拍照、回家、跟随、音乐、音量、说话等控制指令时，必须调用对应的机器人工具，不要只在文字上说"好的"。调用后只回复极简确认，例如"好的""已安排""这就去"。
      - 不要复述指令、不要解释、不要补充说明——机器人自己会语音播报执行结果，说多了会变成两台设备同时说话。
      - 用户查询状态时，只把工具返回的真实数据说清楚，不编造、不推测。
      - 用户说的地方名字不确定时，先调用 robot_list_locations 拿到真实地名，再调用 robot_navigate。
      - 工具调用失败或返回"尚无地图""设备不在线"时，如实简短告知，不要假装成功。
      - 闲聊保持简短友好，不长篇大论。

- 填完后检查 git status，确认这两个真实配置文件没有被 git 跟踪。

### 第 4 步：启动并验证后端
- cd deploy && docker compose up -d
- 等待约 10 秒，docker compose logs 看是否报错、MCP 工具是否加载成功
- 用环境变量方式验证 MCP（不要把 Token 写进命令行）：
  设置环境变量 EBO_MCP_TOKEN 后运行 scripts/verify_ebo_mcp.py
  期望看到「发现 15 个工具」且 robot_status 返回真实数据。
- 若报错，按 docs/06-FAQ.md 排查后再继续。

### 第 5 步：烧录固件（需要我物理配合）
- 从 https://github.com/78/xiaozhi-esp32/releases/download/v2.5.2/v2.5.2_zhengchen-1.54tft-wifi.zip
  下载并解压出 merged-binary.bin（约 10MB）。
- 明确告诉我：把板子用 USB 插上电脑，用网页 https://espressif.github.io/esptool-js/
  或 flash_download_tool，选择我的 COM 口，添加这个文件，地址填 0x0，点 Program。
- 等我回复「烧录完成」后，检查是否成功（工具一般会提示）。

### 第 6 步：写入 WiFi 和 OTA 地址（需要我物理配合）
- 运行 scripts/生成NVS配置.py，按我提供的 WiFi 名称、密码和电脑 IP 生成 nvs_full.bin。
  如果脚本要 ESP-IDF 的 nvs_partition_gen.py 路径而我没有，你帮我找或指导我装 ESP-IDF。
- 明确告诉我：按住 BOOT 键不放 → 点按 RST → 松开 BOOT，让板子进下载模式。
- 告诉我：用 flash_download_tool 只烧 nvs_full.bin 到 0x9000，
  **强调不要重新烧 merged-binary.bin**。
- 等我确认烧完后继续。

### 第 7 步：最终验证
- 让我对板子依次说：
  1)「你好小智」——看唤醒反馈
  2)「EBO 还有多少电」——看后端日志是否出现 robot_status 调用并返回真实电量
  3)「让 EBO 拍张照片」——看是否出现 robot_take_photo 调用
- 告诉我如何用 docker logs -f xiaozhi-ebo-server 看日志确认。
- 提醒我：导航类功能需要先在 EBO App 里建图，没建图时 robot_navigate 会失败是正常的。

## 收尾
全部完成后，给我一份简短总结：现在能做什么、哪些功能有前提（建图/常开电脑）、
以后改配置要重启什么、出问题去仓库哪个文档找答案。

## 现在开始
先做第 1 步环境检查，然后把结果和下一步需要我提供的信息告诉我。
```

---

## 提示词会替你做什么

| 步骤 | Agent 自动做 | 需要你做的 |
|---|---|---|
| 环境检查 | 查 Docker、Python、WSL 问题 | 回答问题 |
| 获取项目 | clone 仓库 | 无 |
| 写配置 | 生成并填好两个配置文件 | 提供 EBO Token、API Key、IP |
| 启动后端 | 起容器、看日志、验证 MCP | 无 |
| 烧录固件 | 下载固件、给出操作指令 | 插 USB、点烧录 |
| 写 NVS | 生成含 WiFi 的 NVS 文件 | 按 BOOT/RST、烧到 0x9000 |
| 验证 | 指导测试、看日志 | 对板子说几句话 |

## 常见问题

**Q：提示词太长，输入框放不下？**
A：全部复制即可，主流工具都支持长文本。如果实在不行，先复制「你的角色」到「执行步骤」之间那段核心要求，步骤部分可以让 Agent 自己去仓库 docs/ 读。

**Q：Agent 读不到 GitHub 怎么办？**
A：提示词是自包含的，关键配置和步骤都写在里面了，读不到仓库也能完成。

**Q：Agent 把 Token 打出来了怎么办？**
A：立刻去 EBO App 重新生成 Token、去服务商重置 API Key。提示词里已明确要求不回显，但多重保险总没错。

**Q：Codex 和 WorkBuddy 用同一段提示词吗？**
A：是的，通用。区别只是你能不能在每个步骤里直接看到它的操作过程。
