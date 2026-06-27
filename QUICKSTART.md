# Discord 防炸機器人 - 快速入門指南

本指南將幫助您在 10 分鐘內完成 Discord 防炸機器人的設定與啟動。

## 🚀 快速入門流程

### 步驟 1️⃣：取得 Discord Bot Token（3 分鐘）

1. 前往 [Discord Developer Portal](https://discord.com/developers/applications)
2. 點擊「**New Application**」建立新應用程式
3. 輸入名稱（例如：「防炸機器人」），點擊「Create」
4. 在左側選單選擇「**Bot**」，然後點擊「**Add Bot**」
5. 在 Bot 頁面中：
   - 點擊「**Reset Token**」複製您的 Bot Token（⚠️ 妥善保管，不要洩露）
   - 在「**Privileged Gateway Intents**」區域，啟用以下選項：
     ✅ **MESSAGE CONTENT INTENT**
     ✅ **SERVER MEMBERS INTENT**
   - 點擊「**Save Changes**」

### 步驟 2️⃣：邀請 Bot 到您的伺服器（2 分鐘）

1. 在 Developer Portal 左側選擇「**OAuth2**」→「**URL Generator**」
2. 勾選以下選項：
   - **Scopes**: `bot`, `applications.commands`
   - **Bot Permissions**: 
     ✅ Manage Channels (管理頻道)
     ✅ Manage Roles (管理角色)
     ✅ Kick Members (踢出成員)
     ✅ Ban Members (封鎖成員)
     ✅ Moderate Members (管理成員)
     ✅ Send Messages (發送訊息)
     ✅ Manage Messages (管理訊息)
     ✅ Read Messages/View Channels (讀取訊息/查看頻道)
     ✅ Add Reactions (新增反應)
     ✅ Embed Links (嵌入連結)
3. 複製最下方生成的網址
4. 在瀏覽器中開啟該網址
5. 選擇您要邀請 Bot 的伺服器，點擊「繼續」→「授權」
6. 完成驗證（CAPTCHA）

### 步驟 3️⃣：設定 Bot（2 分鐘）

1. 用文字編輯器（如記事本、VS Code）開啟 `config.py`
2. 找到這一行：
   ```python
   DISCORD_BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
   ```
3. 將 `YOUR_BOT_TOKEN_HERE` 替換為您在步驟 1 取得的 Bot Token
   ```python
   DISCORD_BOT_TOKEN = "您的_Bot_Token_在這裡"
   ```
4. （可選）修改其他參數，例如：
   - `RAID_THRESHOLD = 5` → 改成 `3`（更嚴格）
   - `SPAM_MUTE_DURATION = 300` → 改成 `600`（禁言 10 分鐘）
5. 存檔並關閉

### 步驟 4️⃣：安裝依賴套件（2 分鐘）

1. 打開命令提示字元（CMD）或 PowerShell
2. 切換到專案目錄：
   ```bash
   cd C:\Users\brian\.qclaw\workspace\anticrash-bot
   ```
3. 安裝依賴套件：
   ```bash
   pip install -r requirements.txt
   ```
   - 如果沒有 `pip`，請先安裝 Python：https://www.python.org/downloads/
   - 安裝時請勾選「Add Python to PATH」

### 步驟 5️⃣：啟動 Bot（1 分鐘）

1. 在命令提示字元中執行：
   ```bash
   python bot.py
   ```
2. 如果看到類似以下的輸出，表示啟動成功：
   ```
   2026-06-27 21:00:00 [INFO] 正在啟動防炸機器人...
   2026-06-27 21:00:02 [INFO] Slash commands 已同步
   2026-06-27 21:00:03 [INFO] Bot 已上線: AntiCrashBot#1234 (ID: 123456789)
   2026-06-27 21:00:03 [INFO] 正在監聽 1 個伺服器
   ```
3. 回到 Discord 伺服器，輸入 `/ping` 測試 Bot 是否回應

### 步驟 6️⃣：啟用防護功能（2 分鐘）

在 Discord 伺服器中使用以下指令：

1. **檢查狀態**：
   ```
   /status
   ```
   - 查看目前防護功能的開關狀態

2. **啟用 Raid 檢測**：
   ```
   /antiraid on
   ```

3. **啟用 Spam 檢測**：
   ```
   /antispam on
   ```

4. **啟用驗證系統**（可選）：
   ```
   /verify on
   ```
   - 注意：需要先建立一個名為 `welcome` 的頻道

5. **設定參數**（可選）：
   ```
   /setup raid_threshold:3 raid_window:10 spam_limit:5 spam_window:10 spam_mute:300
   ```

---

## 🎯 常用指令速查表

| 指令 | 說明 | 範例 |
|------|------|------|
| `/ping` | 檢查 Bot 延遲 | `/ping` |
| `/status` | 查看防護狀態 | `/status` |
| `/antiraid on/off` | 開關 Raid 檢測 | `/antiraid on` |
| `/antispam on/off` | 開關 Spam 檢測 | `/antispam on` |
| `/verify on/off` | 開關驗證系統 | `/verify on` |
| `/setup` | 設定防護參數 | `/setup raid_threshold:5` |
| `/trust @用戶` | 加入白名單 | `/trust @小明` |
| `/untrust @用戶` | 移除白名單 | `/untrust @小明` |
| `/unlock` | 手動解鎖頻道 | `/unlock` |

---

## ⚠️ 常見問題與解決方法

### Q1: Bot 沒有回應 `/ping` 指令？

**可能原因與解決方法：**

1. **Slash commands 尚未同步**
   - 等待約 1-5 分鐘，Discord 需要時間同步指令
   - 重新邀請 Bot，確保勾選 `applications.commands` 權限

2. **Bot 沒有正確啟動**
   - 檢查命令提示字元是否有錯誤訊息
   - 確認 Token 是否正確設定

3. **在錯誤的頻道中使用指令**
   - 確保您在 Bot 所在的伺服器中使用指令
   - Bot 無法在 DM 中回應 Slash commands

### Q2: 啟動時出現「Token 無效」錯誤？

**解決方法：**
1. 檢查 `config.py` 中的 Token 是否正確（前後不能有空格）
2. 重新在 Developer Portal 點擊「Reset Token」取得新的 Token
3. 確保 Token 沒有被換行或引號錯誤

### Q3: Raid 檢測沒有觸發？

**解決方法：**
1. 確認已執行 `/antiraid on` 啟用功能
2. 檢查 `config.py` 中的 `RAID_THRESHOLD` 和 `RAID_TIME_WINDOW` 設定
3. 測試時可以將閾值調低（例如設定為 2-3 人）

### Q4: Spam 檢測誤判正常使用者？

**解決方法：**
1. 將受信任的使用者加入白名單：`/trust @用戶`
2. 調整 `config.py` 中的 `SPAM_MESSAGE_LIMIT` 和 `SPAM_TIME_WINDOW`
   - 例如：`SPAM_MESSAGE_LIMIT = 8`（允許更多訊息）
   - 例如：`SPAM_TIME_WINDOW = 15`（延長時間窗口）

### Q5: 驗證系統沒有作用？

**解決方法：**
1. 確認已在 `config.py` 中設定正確的歡迎頻道名稱：
   ```python
   WELCOME_CHANNEL_NAME = "welcome"  # 改為您的頻道名稱
   ```
2. 確認 Bot 有「Manage Roles」權限
3. 確認 Bot 的角色位置高於「未驗證」和「已驗證」角色

---

## 🔧 進階設定

### 修改回應訊息

您可以在 `config.py` 中修改 `MESSAGES` 字典來自訂回應訊息：

```python
MESSAGES = {
    "raid_detected": (
        "🚨 **Raid 攻擊偵測！**\n"
        "在過去 {window} 秒內有 {count} 名成員加入伺服器。\n"
        "已自動啟用防護模式，所有頻道已鎖定。"
    ),
    # 可以修改其他訊息...
}
```

### 設定日誌頻道

1. 在 Discord 伺服器中建立一個名為 `bot-logs` 的頻道
2. 在 `config.py` 中確認設定：
   ```python
   LOG_CHANNEL_NAME = "bot-logs"
   ```
3. Bot 會自動將重要事件（Raid 偵測、Spam 偵測等）輸出到該頻道

### 設定管理員名單

在 `config.py` 中設定 `BOT_OWNERS`，這些使用者可以執行所有管理指令（即使沒有管理員權限）：

```python
BOT_OWNERS = [
    123456789012345678,  # 您的 Discord ID
    987654321098765432,  # 其他管理員的 ID
]
```

**如何取得 Discord ID？**
1. 在 Discord 中開啟「開發者模式」（使用者設定 → 進階 → 開發者模式）
2. 右鍵點擊您的使用者名稱，選擇「複製 ID」

---

## 📚 延伸閱讀

- **完整功能說明**：請參閱 [README.md](README.md)
- **部署到雲平台**：請參閱 [DEPLOY.md](DEPLOY.md)
- **discord.py 文件**：https://discordpy.readthedocs.io/

---

## 🆘 需要幫助？

如果遇到問題，可以：
1. 檢查命令提示字元中的錯誤訊息
2. 查看 `bot-logs` 頻道中的日誌
3. 確認 Bot 權限是否設定正確
4. 在 Discord 開發者論壇詢問：https://discord.com/developers/docs/topics/community

---

**🎉 恭喜！您已經成功設定 Discord 防炸機器人！**

現在您的伺服器已經受到保護，可以安心對抗 Raid 攻擊和 Spam 騷擾了！
