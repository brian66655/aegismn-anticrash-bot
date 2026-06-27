"""
配置文件 - AegisMn (Discord 防炸機器人)
集中管理所有可調整的參數
"""

# === 機器人基本設定 ===
BOT_NAME = "AegisMn"           # 機器人名稱
BOT_DESCRIPTION = "盾牌守衛 - Discord 防炸防 Raid 機器人"  # 機器人描述

# Discord Bot Token (從 Discord Developer Portal 取得)
DISCORD_BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"

# === Raid 檢測設定 ===
RAID_THRESHOLD = 5           # 10秒內加入多少人就觸發 Raid 警報
RAID_TIME_WINDOW = 10        # 計算時間窗口（秒）
RAID_LOCK_DURATION = 300     # 自動鎖定持續時間（秒），0 表示手動解鎖

# === Spam 檢測設定 ===
SPAM_MESSAGE_LIMIT = 5       # 在時間窗口內最多允許的訊息數
SPAM_TIME_WINDOW = 10        # 計算時間窗口（秒）
SPAM_MUTE_DURATION = 300     # 違規後禁言時間（秒），預設 5 分鐘
SPAM_ACTION = "mute"         # 處置動作: "mute", "kick", "ban"

# === 驗證系統設定 ===
VERIFY_ROLE_NAME = "已驗證"           # 驗證成功後給予的角色名稱
UNVERIFIED_ROLE_NAME = "未驗證"      # 新成員預設角色
WELCOME_CHANNEL_NAME = "welcome"     # 歡迎頻道名稱
VERIFY_EMOJI = "✅"                  # 驗證用 emoji
VERIFY_TIMEOUT = 300                  # 驗證超時時間（秒），5分鐘

# === 日誌設定 ===
LOG_CHANNEL_NAME = "bot-logs"        # 日誌頻道名稱（留空表示不輸出到頻道）
ENABLE_CONSOLE_LOG = True            # 是否輸出日誌到控制台
LOG_LEVEL = "INFO"                   # 日誌等級: DEBUG, INFO, WARNING, ERROR

# === 管理員設定 ===
# 擁有完整權限的使用者 ID 列表（可執行所有管理指令）
BOT_OWNERS = [
    # 123456789012345678,  # 範例: 您的 Discord ID
]

# === 預設開關 ===
DEFAULT_ANTIRAID_ENABLED = False    # 預設是否啟用 Raid 檢測
DEFAULT_ANTISPAM_ENABLED = False    # 預設是否啟用 Spam 檢測
DEFAULT_VERIFY_ENABLED = False      # 預設是否啟用驗證系統
DEFAULT_ANTILINK_ENABLED = False    # 預設是否啟用 Anti-link

# === Anti-link 設定 ===
ANTILINK_BLOCK_ALL_URLS = False     # 是否封鎖所有連結（False = 只封鎖 Discord 邀請）

# === 冷卻時間設定（避免頻繁觸發）===
COOLDOWN_SECONDS = 60              # 同一類型警報的最小間隔（秒）

# === 訊息模板 ===
MESSAGES = {
    "raid_detected": (
        "🚨 **Raid 攻擊偵測！**\n"
        "在過去 {window} 秒內有 {count} 名成員加入伺服器。\n"
        "已自動啟用防護模式，所有頻道已鎖定。"
    ),
    "raid_ended": (
        "✅ **Raid 威脅已解除**\n"
        "防護模式已關閉，頻道已解鎖。"
    ),
    "spam_detected": (
        "⚠️ **Spam 偵測：{user}**\n"
        "在 {window} 秒內發送了 {count} 條訊息。\n"
        "處置：禁言 {duration} 秒"
    ),
    "verify_welcome": (
        "歡迎來到伺服器！{member}\n"
        "請點擊下方訊息的 {emoji} 反應以完成驗證。"
    ),
    "verify_success": (
        "✅ {member} 驗證成功！歡迎加入！"
    ),
    "verify_timeout": (
        "⏰ {member} 驗證超時，已被踢出伺服器。"
    ),
    "bot_ready": (
        "🛡️ **{bot_name} 已上線！**\n"
        "伺服器: {guild}\n"
        "延遲: {latency}ms"
    ),
}
