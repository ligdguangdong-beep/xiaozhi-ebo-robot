# 06 · 常见问题 FAQ

## 硬件与兼容

**Q：硬件在哪里买？**
A：实测使用的 ESP32-S3N16R8 / 1.54 寸屏小智 AI 套件（约 ¥71.9）：
[淘宝购买链接](https://item.taobao.com/item.htm?id=920737683178)。
选型要点：芯片 ESP32-S3N16R8（16MB Flash + 8MB PSRAM），板型对应固件 `zhengchen-1.54tft-wifi`。

**Q：EBO 的 MCP 凭证从哪里拿？**
A：在 **EBO Max 配套 App** 里：**首页 → 编程 → MCP 接口**，页面会显示 MCP URL 和 Token，
填入 `deploy/data/.mcp_server_settings.json`。Token 是私人凭证，不要公开。

**Q：什么板子能用？**
A：实测 ESP32-S3N16R8 + 1.54 寸 ST7789 屏（板型 `zhengchen-1.54tft-wifi`）。
其他板型的官方 v2.5.2 固件理论上也可，但要选对板型；无屏幕板型也能跑，只是没有表情显示。

**Q：必须用这个屏幕套件吗？**
A：不必。语音控制不依赖屏幕，任何能跑小智固件的 ESP32 开发板都可以。

**Q：需要摄像头吗？**
A：不需要。本仓库只做语音控制。`robot_take_photo` 是让 EBO 自己的摄像头拍照。

## 部署与网络

**Q：电脑关机后还能用吗？**
A：不能。后端跑在这台电脑上。要长期可用，把 Docker 迁到常开设备：
- NAS / 迷你主机（N100 等）
- 树莓派
- 云服务器（需公网可达，注意安全）

**Q：ESP32 和 EBO 要在同一网段吗？**
A：ESP32 连你自建后端（同局域网即可）；后端通过公网访问 EBO MCP 服务。
实测 EBO 与电脑在同一网段（例如 EBO 在 `192.168.x.102`、电脑在 `192.168.x.5`）。

**Q：端口 8000 / 8003 被占用怎么办？**
A：改 `docker-compose.yml` 的端口映射，并同步改 `.config.yaml` 的 `server.port` / `http_port` 和 IP 相关 URL。

**Q：WebSocket 地址填哪里？**
A：不用手填。板子只需 OTA 地址，WebSocket 由后端自动下发。详见 `01-架构与原理.md`。

## 功能

**Q：为什么导航到客厅没反应？**
A：EBO 需要先在官方 App 里建图。未建图时 `robot_navigate` 会返回「尚无地图」。

**Q：为什么机器人不动？**
A：检查：① EBO 电量是否过低；② 是否在线；③ 后端日志里是否有 tool_call；④ MCP Token 是否有效。

**Q：能看到 EBO 摄像头画面吗？**
A：当前版本不能。RTSP 视觉回传尚未实现。
如需视觉，建议后端用 ffmpeg 截帧 → VLLM 分析 → TTS 播报，不要在 ESP32 上解码视频。

**Q：支持哪些语言？**
A：界面与提示词为中文，TTS 用 `zh-CN-XiaoxiaoNeural`。理论上换 TTS voice 和多语言 prompt 可扩展。

## 密钥与安全

**Q：Token / API Key 放哪里？**
A：只放在本机 `deploy/data/` 下两个真实配置文件里，已被 `.gitignore` 排除。
验证脚本用环境变量 `EBO_MCP_TOKEN` 读取，不要写死在代码里。

**Q：我不小心提交了密钥怎么办？**
A：立即去服务商处吊销并重新生成 Key，然后 `git filter-repo` 清理历史（或删仓库重建）。

**Q：这个仓库会上传我的 WiFi 密码吗？**
A：不会。`nvs_full.bin` / `nvs_full.csv` 已被 `.gitignore` 排除，且从未加入版本控制。

## 开发

**Q：想加自己的工具怎么做？**
A：两种方式：
1. 后端 MCP 配置里加第三个 `mcpServers` 条目（指向你自己的 MCP 服务）
2. 在 EBO MCP 服务端扩展工具，后端会自动发现

**Q：如何调试工具调用？**
A：`docker logs -f xiaozhi-ebo-server`，关注 `tool_call` 和 MCP 相关日志。

**Q：报错去哪找 help？**
A：先看 `docs/` 对应章节；仍不行可在 GitHub Issues 描述现象 + 后端日志片段（记得脱敏）。
