# AegisMn - Discord 防炸機器人

一個功能完整的 Discord 防護機器人，用於保護您的伺服器免受 Raid 攻擊、Spam 騷擾，並提供新成員驗證系統。

## 📋 目錄

- [功能特點](#功能特點)
- [安裝步驟](#安裝步驟)
- [使用方法](#使用方法)
- [指令說明](#指令說明)
- [配置說明](#配置說明)
- [部署指南](#部署指南)
- [常見問題](#常見問題)
- [貢獻與授權](#貢獻與授權)

## ✨ 功能特點

### 🛡️ Raid 檢測與防護
- **自動偵測**：監控成員加入速率，當短時間內有大量成員加入時自動觸發防護
- **頻道鎖定**：偵測到 Raid 時自動鎖定所有文字頻道，防止攻擊者發送垃圾訊息
- **手動解鎖**：提供手動解鎖指令，管理員可隨時解除鎖定狀態
- **可調整參數**：可自訂觸發閾值、時間窗口和鎖定持續時間

### 💬 Spam 檢測與處置
- **智慧識別**：追蹤使用者的訊息頻率，偵測異常的 Spam 行為
- **多種處置**：支援禁言、踢出、封鎖等多種處置方式
- **白名單機制**：受信任的使用者和管理員不受 Spam 規則限制
- **冷卻機制**：避免短時間內重複觸發警報

### ✅ 驗證系統
- **自動驗證**：新成員加入時自動發送驗證訊息
- **Emoji 確認**：成員只需點擊 emoji 反應即可完成驗證
- **角色管理**：驗證成功後自動給予「已驗證」角色，移除「未驗證」角色
- **超時處理**：未在時限內完成驗證的成員會被自動踢出

### 🔗 Anti-link 防廣告
- **邀請封鎖**：自動刪除 Discord 邀請連結
- **全連結模式**：可選擇封鎖所有外部連結
- **私訊提醒**：被刪除訊息的使用者會收到私訊提醒
- **白名單**：管理員和信任用戶不受限制

### 🎭 趣味功能
- **/say 模仿說話**：讓 Bot 模仿任一用戶發言（使用 Webhook 技術，頭像名字都一模一樣）

### 📊 管理功能
- **狀態監控**：即時查看防炸系統的運作狀態
- **詳細日誌**：所有重要事件都會記錄到控制台和指定的日誌頻道
- **彈性配置**：所有重要參數都可在 `config.py` 中調整
- **互動面板**：`/panel` 開啟控制面板，點按鈕就能切換所有功能

## 🔧 安裝步驟

### 1. 取得 Discord Bot Token

1. 前往 [Discord Developer Portal](https://discord.com/developers/applications)
2. 點擊「New Application」建立新的應用程式
3. 在左側選單選擇「Bot」，然後點擊「Add Bot」
4. 在 Bot 頁面中，點擊「Reset Token」複製您的 Bot Token
5. 在「Privileged Gateway Intents」區域，啟用以下選項：
   - ✅ MESSAGE CONTENT INTENT
   - ✅ SERVER MEMBERS INTENT
6. 儲存變更

### 2. 邀請 Bot 到您的伺服器

1. 在 Developer Portal 左側選擇「OAuth2」→「URL Generator」
2. 勾選以下選項：
   - Scopes: `bot`, `applications.commands`
   - Bot Permissions: 
     - Manage Channels (管理頻道，用於鎖定/解鎖)
     - Manage Roles (管理角色，用於驗證系統)
     - Kick Members (踢出成員)
     - Ban Members (封鎖成員)
     - Moderate Members (管理成員，用於禁言)
     - Send Messages (發送訊息)
     - Manage Messages (管理訊息)
     - Read Messages/View Channels (讀取訊息/查看頻道)
     - Add Reactions (新增反應)
     - Embed Links (嵌入連結)
3. 複製生成的網址，在瀏覽器中開啟並邀請 Bot 到您的伺服器

### 3. 安裝 Python 環境

確保您的系統已安裝 Python 3.8 或更高版本：

```bash
# 檢查 Python 版本
python --version

# 如果沒有安裝，請從 https://www.python.org/downloads/ 下載
```

### 4. 下載並安裝機器人

```bash
# 克隆專案（或直接下載 ZIP）
git clone https://github.com/your-repo/anticrash-bot.git
cd anticrash-bot

# 安裝依賴套件
pip install -r requirements.txt

# 設定配置檔
# 用文字編輯器開啟 config.py，將 YOUR_BOT_TOKEN_HERE 替換為您的 Bot Token
```

### 5. 設定配置檔

用文字編輯器開啟 `config.py`，修改以下設定：

```python
# 將 YOUR_BOT_TOKEN_HERE 替換為您的 Bot Token
DISCORD_BOT_TOKEN = "您的_Bot_Token_在這裡"

# 可選：修改其他參數（參考「配置說明」章節）
```

### 6. 啟動機器人

```bash
python bot.py
```

如果看到類似以下的輸出，表示啟動成功：

```
2026-06-27 21:00:00 [INFO] 正在啟動防炸機器人...
2026-06-27 21:00:02 [INFO] Slash commands 已同步
2026-06-27 21:00:03 [INFO] Bot 已上線: AntiCrashBot#1234 (ID: 123456789)
2026-06-27 21:00:03 [INFO] 正在監聽 1 個伺服器
```

## 📝 使用方法

### 初次設定

1. 啟動機器人後，在 Discord 伺服器中使用 `/status` 指令檢查狀態
2. 使用 `/setup` 指令設定防炸參數（需要管理員權限）
3. 使用 `/antiraid on`、`/antispam on`、`/verify on` 分別啟用各項功能

### 日常操作

- **監控狀態**：定期使用 `/status` 查看系統運作狀態
- **管理白名單**：使用 `/trust @用戶` 將可信使用者加入白名單
- **處理 Raid**：當發生 Raid 時，機器人會自動鎖定頻道；使用 `/unlock` 手動解除
- **查看日誌**：機器人會將重要事件輸出到設定的日誌頻道

## 🎮 指令說明

### 一般指令

| 指令 | 說明 | 權限需求 |
|------|------|----------|
| `/ping` | 檢查機器人延遲 | 無 |
| `/status` | 查看目前防炸狀態 | 無 |

### 管理指令

| 指令 | 說明 | 權限需求 |
|------|------|----------|
| `/setup` | 互動式設定防炸參數 | 管理員 |
| `/antiraid on/off` | 開關 Raid 檢測 | 管理員 |
| `/antispam on/off` | 開關 Spam 檢測 | 管理員 |
| `/verify on/off` | 開關驗證系統 | 管理員 |
| `/antilink on/off` | 開關 Anti-link 防廣告/邀請 | 管理員 |
| `/trust @用戶` | 將使用者加入白名單 | 管理員 |
| `/untrust @用戶` | 將使用者從白名單移除 | 管理員 |
| `/unlock` | 手動解鎖所有頻道 | 管理員 |
| `/panel` | 開啟互動式控制面板 | 管理員 |
| `/recover` | Raid 後一鍵復原（支援 unban_all、unlock_all、delete_recent_channels） | 管理員 |
| `/raidreport` | 查看最近一次 Raid 詳細報告 | 管理員 |

### 趣味指令

| 指令 | 說明 | 權限需求 |
|------|------|----------|
| `/say @用戶 訊息` | 讓 Bot 模仿某用戶說話（Webhook 技術，完全看不出來） | 管理員 |

### 指令參數說明

#### `/setup`
- `raid_threshold`：Raid 觸發閾值（人数），預設 5
- `raid_window`：Raid 時間窗口（秒），預設 10
- `spam_limit`：Spam 訊息限制（条），預設 5
- `spam_window`：Spam 時間窗口（秒），預設 10
- `spam_mute`：Spam 禁言時間（秒），預設 300

#### 範例
```
/setup raid_threshold:10 raid_window:15 spam_limit:8 spam_window:12 spam_mute:600
```

## ⚙️ 配置說明

所有配置都在 `config.py` 檔案中設定。以下是主要配置項目的說明：

### 基本設定

```python
DISCORD_BOT_TOKEN = "您的_Bot_Token"  # Bot Token（必填）
LOG_CHANNEL_NAME = "bot-logs"         # 日誌頻道名稱（留空表示不輸出到頻道）
ENABLE_CONSOLE_LOG = True             # 是否輸出日誌到控制台
LOG_LEVEL = "INFO"                    # 日誌等級: DEBUG, INFO, WARNING, ERROR
```

### Raid 檢測設定

```python
RAID_THRESHOLD = 5           # 10秒內加入多少人就觸發 Raid 警報
RAID_TIME_WINDOW = 10        # 計算時間窗口（秒）
RAID_LOCK_DURATION = 300     # 自動鎖定持續時間（秒），0 表示手動解鎖
```

### Spam 檢測設定

```python
SPAM_MESSAGE_LIMIT = 5       # 在時間窗口內最多允許的訊息數
SPAM_TIME_WINDOW = 10        # 計算時間窗口（秒）
SPAM_MUTE_DURATION = 300     # 違規後禁言時間（秒），預設 5 分鐘
SPAM_ACTION = "mute"         # 處置動作: "mute", "kick", "ban"
```

### 驗證系統設定

```python
VERIFY_ROLE_NAME = "已驗證"           # 驗證成功後給予的角色名稱
UNVERIFIED_ROLE_NAME = "未驗證"      # 新成員預設角色
WELCOME_CHANNEL_NAME = "welcome"     # 歡迎頻道名稱
VERIFY_EMOJI = "✅"                  # 驗證用 emoji
VERIFY_TIMEOUT = 300                  # 驗證超時時間（秒），5分鐘
```

### 管理員設定

```python
# 擁有完整權限的使用者 ID 列表
BOT_OWNERS = [
    123456789012345678,  # 範例: 您的 Discord ID
]
```

### 預設開關

```python
DEFAULT_ANTIRAID_ENABLED = False    # 預設是否啟用 Raid 檢測
DEFAULT_ANTISPAM_ENABLED = False    # 預設是否啟用 Spam 檢測
DEFAULT_VERIFY_ENABLED = False      # 預設是否啟用驗證系統
DEFAULT_ANTILINK_ENABLED = False    # 預設是否啟用 Anti-link
```

### Anti-link 設定

```python
ANTILINK_BLOCK_ALL_URLS = False     # 是否封鎖所有連結（False = 只封鎖 Discord 邀請）
```

## 🚀 部署指南

### 部署到 Railway

1. 在 [Railway](https://railway.app/) 註冊帳號
2. 建立新專案，選擇「Deploy from GitHub repo」
3. 將您的程式碼推送到 GitHub（記得將 `config.py` 中的 Token 改為環境變數）
4. 在 Railway 專案設定中新增環境變數：
   ```
   DISCORD_BOT_TOKEN=您的_Bot_Token
   ```
5. 修改 `bot.py`，從環境變數讀取 Token：
   ```python
   import os
   DISCORD_BOT_TOKEN = os.getenv('DISCORD_BOT_TOKEN', config.DISCORD_BOT_TOKEN)
   ```
6. 部署完成！Railway 會自動啟動您的機器人

### 部署到 Render

1. 在 [Render](https://render.com/) 註冊帳號
2. 建立新 Web Service，連接您的 GitHub 儲存庫
3. 設定以下選項：
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python bot.py`
4. 在「Environment」頁面新增環境變數：
   ```
   DISCORD_BOT_TOKEN=您的_Bot_Token
   ```
5. 修改 `bot.py` 從環境變數讀取 Token（同上）
6. 部署完成！

### 部署到 VPS（Linux 伺服器）

1. 連線到您的 VPS
2. 安裝 Python 3.8+ 和 pip
3. 上傳程式碼到伺服器
4. 安裝依賴：
   ```bash
   pip install -r requirements.txt
   ```
5. 使用 `screen` 或 `tmux` 讓機器人在背景執行：
   ```bash
   screen -S discord-bot
   python bot.py
   # 按 Ctrl+A 然後按 D 離開 screen（機器人會繼續在背景執行）
   ```
6. 或使用 `systemd` 建立服務（推薦）：
   ```bash
   # 建立服務檔案
   sudo nano /etc/systemd/system/discord-bot.service
   ```
   
   寫入以下內容：
   ```ini
   [Unit]
   Description=Discord AntiCrash Bot
   After=network.target
   
   [Service]
   Type=simple
   User=your-username
   WorkingDirectory=/path/to/anticrash-bot
   ExecStart=/usr/bin/python3 /path/to/anticrash-bot/bot.py
   Restart=always
   
   [Install]
   WantedBy=multi-user.target
   ```
   
   啟用並啟動服務：
   ```bash
   sudo systemctl enable discord-bot
   sudo systemctl start discord-bot
   sudo systemctl status discord-bot  # 檢查狀態
   ```

## ❓ 常見問題

### Q1: 機器人沒有回應指令？
**A:** 請檢查以下事項：
1. Bot Token 是否正確設定
2. Bot 是否有「applications.commands」權限
3. Slash commands 是否已同步（啟動時會顯示「Slash commands 已同步」）
4. 是否在正確的伺服器中使用指令

### Q2: 機器人無法鎖定頻道？
**A:** 請確認：
1. Bot 角色位置是否高於要鎖定的頻道
2. Bot 是否有「Manage Channels」權限
3. Bot 的角色權限是否正確設定

### Q3: 驗證系統沒有作用？
**A:** 請檢查：
1. 是否已啟用驗證系統（`/verify on`）
2. 是否存在名為「welcome」的頻道（或修改 `WELCOME_CHANNEL_NAME`）
3. Bot 是否有「Manage Roles」權限
4. Bot 角色位置是否高於「未驗證」和「已驗證」角色

### Q4: 如何取得使用者的 Discord ID？
**A:** 
1. 在 Discord 中開啟「開發者模式」（使用者設定 → 進階 → 開發者模式）
2. 右鍵點擊使用者，選擇「複製 ID」

### Q5: 可以同時執行多個防炸功能嗎？
**A:** 可以！Raid 檢測、Spam 檢測和驗證系統可以同時啟用，互不影響。

## 🤝 貢獻與授權

### 貢獻

歡迎提交 Issue 和 Pull Request！在提交之前，請先：
1. Fork 這個專案
2. 建立您的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交您的更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

### 授權

本專案採用 MIT 授權條款 - 詳情請參閱 `LICENSE` 檔案。

## 📧 聯絡方式

如有任何問題或建議，歡迎透過以下方式聯絡：
- 開立 GitHub Issue
- 發送 Email 到：your-email@example.com

---

**⚠️ 免責聲明**：本機器人僅供學習和交流使用，使用者需自行承擔使用風險。請遵守 Discord 服務條款和相關法規。

**🎉 感謝使用 AegisMn！祝您伺服器安全無虞！**
