"""
生成含 WiFi 配置 + 自建 OTA 地址的 NVS 分区文件（16KB）。

密码用 getpass 输入，不回显、不写入任何文件之外的位置。
生成的 nvs_full.bin 含你的 WiFi 密码，已被 .gitignore 排除，请勿分享。

用法：
    python 生成NVS配置.py

依赖：ESP-IDF 自带的 nvs_partition_gen.py
    路径通常在 <esp-idf>/components/nvs_flash/nvs_partition_generator/nvs_partition_gen.py
    运行时会提示你输入这个路径（或直接改下面的 NVS_GEN 变量）。
"""
import csv
import getpass
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ===== 按需修改 =====
# 你运行后端那台电脑的局域网 IP（与 .config.yaml 里的 websocket IP 一致）
HOST_IP = "192.168.1.100"
OTA_URL = f"http://{HOST_IP}:8003/xiaozhi/ota/"

# ESP-IDF 的 nvs_partition_gen.py 路径（留空则在运行时询问）
NVS_GEN = ""

CSV_PATH = os.path.join(HERE, "nvs_full.csv")
OUT_BIN = os.path.join(HERE, "nvs_full.bin")

print("=== 小智板 NVS 配置生成 ===")
print(f"OTA 地址: {OTA_URL}")
print("（确认与 .config.yaml 中 server.websocket 的 IP 一致）")
print()

ssid = input("WiFi 名称 (SSID): ").strip()
if not ssid:
    sys.exit("SSID 不能为空")
password = getpass.getpass("WiFi 密码 (输入不显示): ")

if not NVS_GEN:
    NVS_GEN = input(
        "\n请输入 nvs_partition_gen.py 的完整路径\n"
        "（例：C:/esp/esp-idf/components/nvs_flash/nvs_partition_generator/nvs_partition_gen.py）\n> "
    ).strip().strip('"')
if not os.path.isfile(NVS_GEN):
    sys.exit(f"找不到 NVS 生成工具: {NVS_GEN}")

# 写 CSV，不带 BOM（NVS 工具用 utf8 读取，BOM 会导致列名识别失败）
with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["key", "type", "encoding", "value"])
    w.writerow(["wifi", "namespace", "", ""])
    w.writerow(["ssid", "data", "string", ssid])
    w.writerow(["password", "data", "string", password])
    w.writerow(["ota_url", "data", "string", OTA_URL])

print(f"\nCSV 已生成: {CSV_PATH}")
print("正在生成 NVS 分区...")

result = subprocess.run(
    [sys.executable, NVS_GEN, "generate", CSV_PATH, OUT_BIN, "0x4000", "--version", "2"],
    capture_output=True, text=True, encoding="utf-8", errors="replace",
)
print(result.stdout[-800:] if result.stdout else "")
if result.returncode != 0:
    print(result.stderr[-800:], file=sys.stderr)
    sys.exit("NVS 生成失败")

data = open(OUT_BIN, "rb").read()
assert len(data) == 0x4000, f"分区大小异常: {len(data)}"
assert OTA_URL.encode() in data, "OTA 地址未写入"
assert ssid.encode() in data, "SSID 未写入"

print(f"\n完成: {OUT_BIN}")
print(f"大小: {len(data)} 字节")
print("校验通过: OTA 地址 + WiFi 名称已写入")
print("\n下一步: 用 flash_download_tool 把 nvs_full.bin 烧到 0x9000")
print("警告: 该文件含你的 WiFi 密码，请勿分享或提交到仓库！")
