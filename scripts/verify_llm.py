"""验证大模型连通性与 Function Calling（不回显密钥）

用法：
    python verify_llm.py --url <OpenAI兼容地址> --model <模型名> --key <API Key>

或用环境变量：
    set LLM_BASE_URL=https://xxx/compatible-mode/v1
    set LLM_MODEL=qwen3.8-flash
    set LLM_API_KEY=你的key
    python verify_llm.py

Function Calling 是 MCP 工具调用的关键：如果模型不能正确返回 tool_calls，
后端就无法把用户指令转成机器人动作。
"""
import argparse
import json
import os
import ssl
import urllib.request

parser = argparse.ArgumentParser(description="验证大模型与 Function Calling")
parser.add_argument("--url", default=os.environ.get("LLM_BASE_URL", ""))
parser.add_argument("--model", default=os.environ.get("LLM_MODEL", "qwen3.8-flash"))
parser.add_argument("--key", default=os.environ.get("LLM_API_KEY", ""))
args = parser.parse_args()

if not args.url or not args.key:
    raise SystemExit(
        "缺少参数。请用 --url / --key 传入，或设置环境变量 LLM_BASE_URL / LLM_API_KEY。"
    )

url = args.url.rstrip("/") + "/chat/completions"
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer " + args.key,
}
# 仅本地验证用：绕过 Windows CRL 吊销检查
ctx = ssl._create_unverified_context()


def call(body):
    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST"
    )
    with urllib.request.urlopen(req, context=ctx, timeout=40) as resp:
        return json.load(resp)


model = args.model
# 阿里云百炼域名自动关闭思考模式，降低语音延迟
extra = {"enable_thinking": False} if "aliyuncs.com" in args.url else {}

print("=== 1. 普通对话 ===")
r = call({
    "model": model,
    "messages": [{"role": "user", "content": "只回复两个字：收到"}],
    "max_tokens": 20,
    "extra_body": extra,
})
print("回复:", r["choices"][0]["message"]["content"])
print("用量:", json.dumps(r.get("usage", {}), ensure_ascii=False))

print("\n=== 2. Function Calling（MCP 工具调用的关键）===")
tools = [{
    "type": "function",
    "function": {
        "name": "robot_status",
        "description": "查询 EBO 机器人的电量、充电状态与当前任务",
        "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
    },
}]
r = call({
    "model": model,
    "messages": [{"role": "user", "content": "我的机器人现在还有多少电？"}],
    "tools": tools,
    "tool_choice": "auto",
    "extra_body": extra,
})
msg = r["choices"][0]["message"]
print("finish_reason:", r["choices"][0]["finish_reason"])
print("tool_calls:", json.dumps(msg.get("tool_calls"), ensure_ascii=False))
print("content:", msg.get("content"))
print("\n验证完成：若 tool_calls 非空且 name 为 robot_status，则 Function Calling 正常。")
