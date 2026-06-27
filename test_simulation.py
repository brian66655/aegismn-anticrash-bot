"""
AegisMn 測試腳本
模擬各種攻擊場景，驗證防護機制是否正常運作
"""
import asyncio
import discord
from datetime import datetime

# ===== 測試情境 1: 模擬 Spam 攻擊 =====
async def test_spam_simulation(message_count: int = 20, interval: float = 0.3):
    """模擬短時間內發送大量訊息"""
    print(f"\n{'='*60}")
    print(f"🧪 測試 1: Spam 攻擊模擬")
    print(f"{'='*60}")
    print(f"📨 訊息數量: {message_count}")
    print(f"⏱️ 間隔: {interval} 秒")
    print(f"⏱️ 預計總時間: {message_count * interval} 秒")
    print(f"{'='*60}\n")

    # 這裡只是說明如何使用，實際測試需要登入測試帳號
    example_code = """
# 測試帳號發送範例
async def spam_test():
    channel = client.get_channel(CHANNEL_ID)
    for i in range(20):
        await channel.send(f"垃圾訊息 {i+1}")
        await asyncio.sleep(0.3)
"""
    print("📝 範例代碼：")
    print(example_code)
    print("\n✅ 預期結果：")
    print("  - 短時間內觸發 Spam 檢測")
    print("  - 用戶被自動禁言或踢出")
    print("  - 控制台顯示警告日誌")


# ===== 測試情境 2: 模擬 Raid 攻擊 =====
async def test_raid_simulation():
    """模擬短時間內大量成員加入"""
    print(f"\n{'='*60}")
    print(f"🧪 測試 2: Raid 攻擊模擬")
    print(f"{'='*60}\n")
    print("📝 測試步驟：")
    print("  1. 準備 5-10 個測試帳號")
    print("  2. 在 30 秒內全部加入測試伺服器")
    print("  3. 觀察 Bot 是否自動鎖頻道")
    print()
    print("✅ 預期結果：")
    print("  - 觸發 Raid 檢測（預設 5 人/10 秒）")
    print("  - 自動鎖定所有頻道")
    print("  - 發送日誌通知到設定頻道")
    print("  - /panel 顯示 Raid 狀態為啟動")


# ===== 測試情境 3: 模擬一鍵復原 =====
async def test_recover_simulation():
    """模擬 Raid 後的復原流程"""
    print(f"\n{'='*60}")
    print(f"🧪 測試 3: 一鍵復原測試")
    print(f"{'='*60}\n")
    print("📝 測試步驟：")
    print("  1. 觸發 Raid 攻擊（測試 2）")
    print("  2. 等待頻道被鎖定")
    print("  3. 輸入 /recover 指令")
    print("  4. 選擇不同選項測試")
    print()
    print("🧪 測試項目：")
    print("  □ /recover                          - 只復原 Bot 記錄的")
    print("  □ /recover unlock_all:True          - 強制解鎖所有頻道")
    print("  □ /recover user:@用戶               - 解除指定用戶封禁")
    print("  □ /recover unban_all:True           - 解除所有封禁")
    print("  □ /recover delete_recent_channels:True hours:1  - 刪除新增頻道")
    print()
    print("✅ 預期結果：")
    print("  - 頻道全部解鎖")
    print("  - 封禁用戶被解除")
    print("  - 新增頻道被刪除")
    print("  - 回傳詳細的復原報告")


# ===== 測試情境 4: 模擬模仿說話 =====
async def test_say_simulation():
    """測試 /say 模仿指令"""
    print(f"\n{'='*60}")
    print(f"🧪 測試 4: /say 模仿說話測試")
    print(f"{'='*60}\n")
    print("📝 測試步驟：")
    print("  1. 確認 Bot 有「管理 Webhook」權限")
    print("  2. 輸入 /say @朋友 你好呀")
    print()
    print("✅ 預期結果：")
    print("  - 訊息以朋友的頭像+名字顯示")
    print("  - 原本的 /say 指令訊息被刪除")
    print("  - 看不出來是 Bot 發的")
    print()
    print("⚠️ 注意：")
    print("  - 需要管理員權限")
    print("  - 機器人需要「管理 Webhook」權限")


# ===== 互動式選單 =====
def show_menu():
    print(f"\n{'='*60}")
    print(f"🛡️  AegisMn 測試選單")
    print(f"{'='*60}")
    print("1️⃣  Spam 攻擊模擬")
    print("2️⃣  Raid 攻擊模擬")
    print("3️⃣  一鍵復原測試")
    print("4️⃣  /say 模仿說話測試")
    print("0️⃣  離開")
    print(f"{'='*60}")


async def main():
    while True:
        show_menu()
        choice = input("\n請選擇 (0-4): ").strip()

        if choice == "0":
            print("👋 測試結束")
            break
        elif choice == "1":
            await test_spam_simulation()
        elif choice == "2":
            await test_raid_simulation()
        elif choice == "3":
            await test_recover_simulation()
        elif choice == "4":
            await test_say_simulation()
        else:
            print("❌ 無效選項，請重新輸入")

        input("\n按 Enter 繼續...")


if __name__ == "__main__":
    asyncio.run(main())
