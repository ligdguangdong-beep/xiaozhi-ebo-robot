# 04 · EBO MCP 工具清单

实测 EBO MCP 共发现 **15 个工具**。工具的具体参数以 `tools/list` 返回为准，
下表是实测整理的功能说明。

| # | 工具名 | 功能 | 典型语音指令 |
|---|---|---|---|
| 1 | `robot_move` | 控制机器人移动（方向/距离） | 「EBO 往前走一点」 |
| 2 | `robot_navigate` | 导航到指定位置（需先建图） | 「让 EBO 去客厅」 |
| 3 | `robot_patrol` | 开始巡逻 | 「EBO 巡逻」 |
| 4 | `robot_stop_patrol` | 停止巡逻 | 「别巡逻了」 |
| 5 | `robot_go_home` | 返回充电座 | 「EBO 回家」 |
| 6 | `robot_follow` | 跟随主人 | 「跟着我」 |
| 7 | `robot_search_360` | 原地 360 度搜索 | 「EBO 转一圈看看」 |
| 8 | `robot_take_photo` | 拍照 | 「给 EBO 拍张照」 |
| 9 | `robot_record_video` | 录像 | 「EBO 录段视频」 |
| 10 | `robot_play_music` | 播放音乐 | 「放首音乐」 |
| 11 | `robot_music_control` | 音乐播放控制（暂停/切歌） | 「下一首」 |
| 12 | `robot_set_volume` | 设置音量 | 「声音大点」 |
| 13 | `robot_speak` | 让机器人开口说话 | 「让 EBO 说你好」 |
| 14 | `robot_list_locations` | 列出已建图的位置（只读） | 「EBO 都能去哪」 |
| 15 | `robot_status` | 查询电量/充电/任务/网络（只读） | 「EBO 还有多少电」 |

## 只读工具 vs 控制工具

- **只读**：`robot_status`、`robot_list_locations` —— 验证脚本只调这两个，安全
- **控制**：其余 13 个 —— 会让机器人真的动起来，测试时请注意周围环境

## 实测返回值示例

`robot_status` 实测返回：

```
电量 20%，WiFi 信号 -45dBm，IP 192.168.x.x
```

## 前提条件

- **建图**：`robot_navigate`、`robot_go_home`、`robot_list_locations` 依赖地图，
  需要先在 EBO 官方 App 里完成建图，否则会返回「尚无地图」
- **电量**：电量过低（如 20%）时部分动作会被机器人拒绝，先让它回充
- **在线**：EBO 必须在线且与控制端在同一网络可达

## 如何确认工具已注入后端

看后端启动日志，或用容器内模拟设备连接后问「当前支持的函数列表」，
应包含上面全部 15 个工具名。

## 如何新增工具

如果 EBO MCP 服务端后续新增工具：

1. 后端会自动 `tools/list` 发现，无需改代码
2. 重启容器：`docker compose restart`
3. 提示词里已用「控制指令必须调工具」的通用规则，通常不用逐条加描述
