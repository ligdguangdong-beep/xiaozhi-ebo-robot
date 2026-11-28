"""EBO Max MCP 连通性验证（纯标准库，无第三方依赖）

依次执行 MCP Streamable HTTP 的步骤：
1. initialize 握手
2. initialized 通知
3. tools/list 工具发现
4. tools/call 调用只读工具 robot_status / robot_list_locations

只调用只读工具，不会触发机器人移动或播报。

用法：
    python verify_ebo_mcp.py                       # 从环境变量读 EBO_MCP_TOKEN
    python verify_ebo_mcp.py --token <你的token>   # 或用命令行传入

环境变量方式更安全，token 不会留在命令行历史里：
    set EBO_MCP_TOKEN=你的token        (Windows CMD)
    $env:EBO_MCP_TOKEN="你的token"     (PowerShell)
    export EBO_MCP_TOKEN=你的token     (Linux/macOS)
"""

import argparse
import json
import os
import urllib.request
import urllib.error

URL = "https://ebox.enabotserver.com/api/v1/mcp"

parser = argparse.ArgumentParser(description="验证 EBO MCP 连通性")
parser.add_argument("--token", default=None, help="EBO MCP Bearer Token（建议用环境变量 EBO_MCP_TOKEN）")
parser.add_argument("--url", default=URL, help="MCP 服务地址")
args = parser.parse_args()

TOKEN = args.token or os.environ.get("EBO_MCP_TOKEN", "").strip()
if not TOKEN or TOKEN.startswith("<"):
    raise SystemExit(
        "缺少 EBO MCP Token。请设置环境变量 EBO_MCP_TOKEN，或用 --token 传入。\n"
        "Token 请从你的 EBO 设备/服务商处获取，不要写进代码或提交到仓库。"
    )

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}


def rpc(method: str, params: dict | None = None, req_id: int = 1) -> dict:
    """发送一条 JSON-RPC 请求并返回结果对象。"""
    payload = {"jsonrpc": "2.0", "id": req_id, "method": method}
    if params is not None:
        payload["params"] = params

    req = urllib.request.Request(
        args.url,
        data=json.dumps(payload).encode("utf-8"),
        headers=HEADERS,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')}") from e

    # 兼容 SSE 响应：取最后一个 data: 行
    if raw.lstrip().startswith("event:") or "\ndata:" in raw:
        data_lines = [line[5:].strip() for line in raw.splitlines() if line.startswith("data:")]
        raw = data_lines[-1] if data_lines else raw

    # 通知类消息（如 notifications/initialized）服务端返回 202 + 空 body
    if not raw.strip():
        return {}

    msg = json.loads(raw)
    if "error" in msg:
        raise RuntimeError(f"JSON-RPC error: {msg['error']}")
    return msg.get("result", msg)


def main() -> None:
    print("[1/4] initialize 握手")
    init = rpc(
        "initialize",
        {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "ebo-verify", "version": "1.0"},
        },
    )
    print(f"      服务端: {init.get('serverInfo')}")
    print(f"      协议版本: {init.get('protocolVersion')}")

    print("[2/4] initialized 通知")
    rpc("notifications/initialized", {}, req_id=2)

    print("[3/4] tools/list 工具发现")
    tools = rpc("tools/list", {}, req_id=3).get("tools", [])
    print(f"      发现 {len(tools)} 个工具:")
    for t in tools:
        print(f"        - {t['name']}")

    print("[4/4] 调用只读工具")
    for name in ("robot_list_locations", "robot_status"):
        result = rpc("tools/call", {"name": name, "arguments": {}}, req_id=10 + len(name))
        print(f"      {name} 返回:")
        print("        " + json.dumps(result, ensure_ascii=False)[:600])

    print("\n验证通过：EBO MCP 可直连，工具发现与只读调用均正常。")


if __name__ == "__main__":
    main()
