"""
Discord 防炸機器人 (Anti-Crash Bot)
功能：Raid 檢測、Spam 防護、驗證系統
作者：QClaw Assistant
版本：1.0.0
"""

import discord
from discord.ext import commands
from discord import app_commands
from discord import ui
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import json
import os

# 導入配置
import config

# === 日誌設定 ===
if config.ENABLE_CONSOLE_LOG:
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format='%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
logger = logging.getLogger(__name__)

# === 全域變數 ===
class BotState:
    """機器人狀態管理"""
    def __init__(self):
        # 功能開關
        self.antiraid_enabled = config.DEFAULT_ANTIRAID_ENABLED
        self.antispam_enabled = config.DEFAULT_ANTISPAM_ENABLED
        self.verify_enabled = config.DEFAULT_VERIFY_ENABLED
        self.antilink_enabled = config.DEFAULT_ANTILINK_ENABLED

        # Raid 檢測相關
        self.recent_joins: List[datetime] = []  # 最近加入的成員時間戳
        self.raid_active = False  # 是否正在遭受 Raid 攻擊
        self.locked_channels: Set[int] = set()  # 已鎖定的頻道 ID
        
        # Spam 檢測相關
        self.user_messages: Dict[int, List[datetime]] = {}  # 使用者 ID -> 訊息時間戳列表
        
        # 白名單
        self.trusted_users: Set[int] = set()  # 受信任的使用者 ID
        
        # 驗證相關
        self.pending_verification: Set[int] = set()  # 等待驗證的成員 ID
        
        # 冷卻時間追蹤
        self.last_alert_time: Dict[str, datetime] = {}  # 警報類型 -> 最後觸發時間

        # === Raid 日誌 / 復原相關 ===
        self.raid_log: List['RaidEvent'] = []  # Raid 事件記錄
        self.raid_banned_users: List[int] = []  # Raid 期間封禁的用戶
        self.raid_muted_users: List[int] = []   # Raid 期間禁言的用戶
        self.raid_kicked_users: List[int] = []   # Raid 期間踢出的用戶
        self.raid_start_time: Optional[datetime] = None  # Raid 開始時間


@dataclass
class RaidEvent:
    """Raid 事件記錄"""
    timestamp: datetime
    event_type: str          # 'join' | 'lock' | 'ban' | 'mute' | 'kick' | 'unlock'
    target_id: Optional[int] = None
    target_name: str = ""
    details: str = ""


state = BotState()

# === Bot 設定 ===
class AntiCrashBot(commands.Bot):
    """自定義 Bot 類別"""
    
    def __init__(self):
        # 設定 intents (需要監聽成員加入、訊息等事件)
        intents = discord.Intents.default()
        intents.members = True  # 監聽成員相關事件
        intents.message_content = True  # 讲取訊息內容 (Spam 檢測需要)
        intents.guilds = True  # 伺服器相關事件
        
        super().__init__(
            command_prefix="!",  # 前綴 (主要用於舊指令，slash commands 不需要)
            intents=intents,
            help_command=None
        )
    
    async def setup_hook(self):
        """Bot 啟動前的設定"""
        # 不在 setup_hook 同步指令，移到 on_ready（此時 guilds 才會載入）
        logger.info("Bot 啟動中，等待連線...")
    
    async def on_ready(self):
        """Bot 上線事件"""
        logger.info(f"{config.BOT_NAME} 已上線: {self.user} (ID: {self.user.id})")
        logger.info(f"正在監聽 {len(self.guilds)} 個伺服器")
        
        # 同步 slash commands 到所有伺服器（on_ready 時 guilds 才會載入）
        try:
            for guild in self.guilds:
                self.tree.copy_global_to(guild=guild)
                await self.tree.sync(guild=guild)
                logger.info(f"已同步指令到 {guild.name}")
        except Exception as e:
            logger.error(f"同步 commands 失敗: {e}")
        
        # 發送上線通知到日誌頻道
        for guild in self.guilds:
            log_channel = discord.utils.get(guild.text_channels, name=config.LOG_CHANNEL_NAME)
            if log_channel:
                embed = discord.Embed(
                    title=f"🛡️ {config.BOT_NAME} 已上線",
                    description=config.MESSAGES["bot_ready"].format(
                        bot_name=config.BOT_NAME,
                        guild=guild.name,
                        latency=round(self.latency * 1000)
                    ),
                    color=discord.Color.green(),
                    timestamp=datetime.now()
                )
                try:
                    await log_channel.send(embed=embed)
                except:
                    pass

# 建立 Bot 實例
bot = AntiCrashBot()

# === 全域錯誤處理器 ===
@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: discord.app_commands.AppCommandError):
    """處理所有斜線指令錯誤，避免 Discord 3 秒超時"""
    logger.error(f"指令錯誤 [{interaction.command.name if interaction.command else 'unknown'}]: {error}")
    error_msg = f"❌ 指令執行失敗：{str(error)[:200]}"
    try:
        if interaction.response.is_done():
            await interaction.edit_original_response(content=error_msg)
        else:
            await interaction.response.send_message(error_msg, ephemeral=True)
    except Exception as e:
        logger.error(f"錯誤處理也失敗了: {e}")
        try:
            await interaction.followup.send(error_msg, ephemeral=True)
        except:
            pass

# === 輔助函數 ===
def is_admin_or_trusted(user_id: int) -> bool:
    """檢查使用者是否為管理員或受信任使用者"""
    return (user_id in state.trusted_users or 
            user_id in config.BOT_OWNERS or
            user_id == bot.application_id)

async def check_cooldown(alert_type: str) -> bool:
    """檢查是否還在冷卻時間內"""
    now = datetime.now()
    if alert_type in state.last_alert_time:
        elapsed = (now - state.last_alert_time[alert_type]).total_seconds()
        if elapsed < config.COOLDOWN_SECONDS:
            return False
    state.last_alert_time[alert_type] = now
    return True

async def log_to_channel(guild: discord.Guild, message: str, color: discord.Color = discord.Color.orange()):
    """發送日誌到指定頻道"""
    if not config.LOG_CHANNEL_NAME:
        return
    
    log_channel = discord.utils.get(guild.text_channels, name=config.LOG_CHANNEL_NAME)
    if log_channel:
        try:
            embed = discord.Embed(
                description=message,
                color=color,
                timestamp=datetime.now()
            )
            await log_channel.send(embed=embed)
        except Exception as e:
            logger.error(f"發送日誌失敗: {e}")

async def lock_all_channels(guild: discord.Guild, lock: bool = True):
    """鎖定/解鎖所有文字頻道"""
    locked_count = 0
    for channel in guild.text_channels:
        try:
            # 取得 @everyone 角色的權限覆寫
            overwrites = channel.overwrites_for(guild.default_role)
            
            if lock:
                # 鎖定：禁止 @everyone 傳送訊息
                overwrites.send_messages = False
                state.locked_channels.add(channel.id)
                locked_count += 1
            else:
                # 解鎖：恢復 @everyone 的權限
                overwrites.send_messages = None  # 恢復預設
                state.locked_channels.discard(channel.id)
                locked_count += 1
            
            await channel.set_permissions(guild.default_role, overwrite=overwrites)
        except Exception as e:
            logger.error(f"處理頻道 {channel.name} 時發生錯誤: {e}")
    
    return locked_count

# === 事件監聽 ===
@bot.event
async def on_member_join(member: discord.Member):
    """成員加入事件 - Raid 檢測 + 驗證系統"""
    guild = member.guild
    now = datetime.now()
    
    logger.info(f"成員加入: {member} (ID: {member.id})")
    
    # === Raid 檢測 ===
    if state.antiraid_enabled and not state.raid_active:
        # 記錄此次加入
        state.recent_joins.append(now)
        
        # 清理超過時間窗口的記錄
        cutoff = now - timedelta(seconds=config.RAID_TIME_WINDOW)
        state.recent_joins = [t for t in state.recent_joins if t > cutoff]
        
        # 檢查是否超過閾值
        if len(state.recent_joins) >= config.RAID_THRESHOLD:
            if await check_cooldown("raid"):
                state.raid_active = True
                state.raid_start_time = now
                state.raid_log.clear()  # 清空舊記錄
                state.raid_banned_users.clear()
                state.raid_muted_users.clear()
                state.raid_kicked_users.clear()
                logger.warning(f"🚨 Raid 攻擊偵測！在 {config.RAID_TIME_WINDOW} 秒內有 {len(state.recent_joins)} 人加入")

                # 記錄 Raid 事件
                state.raid_log.append(RaidEvent(
                    timestamp=now,
                    event_type="raid_start",
                    details=f"{len(state.recent_joins)} 人在 {config.RAID_TIME_WINDOW} 秒內加入"
                ))

                # 發送警報
                alert_msg = config.MESSAGES["raid_detected"].format(
                    window=config.RAID_TIME_WINDOW,
                    count=len(state.recent_joins)
                )
                await log_to_channel(guild, alert_msg, discord.Color.red())

                # 自動鎖定頻道
                locked = await lock_all_channels(guild, lock=True)
                state.raid_log.append(RaidEvent(
                    timestamp=datetime.now(),
                    event_type="lock",
                    details=f"鎖定 {locked} 個頻道"
                ))
                logger.info(f"已鎖定 {locked} 個頻道")

                # 如果設定了自動解鎖時間，則設定計時器
                if config.RAID_LOCK_DURATION > 0:
                    asyncio.create_task(auto_unlock(guild))
    
    # === 驗證系統 ===
    if state.verify_enabled:
        # 給予未驗證角色
        unverified_role = discord.utils.get(guild.roles, name=config.UNVERIFIED_ROLE_NAME)
        if not unverified_role:
            try:
                unverified_role = await guild.create_role(
                    name=config.UNVERIFIED_ROLE_NAME,
                    reason="建立驗證系統所需的未驗證角色"
                )
                logger.info(f"已建立角色: {config.UNVERIFIED_ROLE_NAME}")
            except Exception as e:
                logger.error(f"建立未驗證角色失敗: {e}")
                return
        
        try:
            await member.add_roles(unverified_role)
            state.pending_verification.add(member.id)
            logger.info(f"已將 {member} 加入驗證等候名單")
        except Exception as e:
            logger.error(f"給予未驗證角色失敗: {e}")
        
        # 發送驗證訊息
        welcome_channel = discord.utils.get(guild.text_channels, name=config.WELCOME_CHANNEL_NAME)
        if welcome_channel:
            try:
                verify_msg = config.MESSAGES["verify_welcome"].format(
                    member=member.mention,
                    emoji=config.VERIFY_EMOJI
                )
                message = await welcome_channel.send(verify_msg)
                await message.add_reaction(config.VERIFY_EMOJI)
                
                # 等待使用者反應
                def check(reaction, user):
                    return (user == member and 
                            str(reaction.emoji) == config.VERIFY_EMOJI and 
                            reaction.message.id == message.id)
                
                try:
                    reaction, user = await bot.wait_for(
                        'reaction_add', 
                        timeout=config.VERIFY_TIMEOUT,
                        check=check
                    )
                    
                    # 驗證成功
                    verified_role = discord.utils.get(guild.roles, name=config.VERIFY_ROLE_NAME)
                    if not verified_role:
                        verified_role = await guild.create_role(
                            name=config.VERIFY_ROLE_NAME,
                            reason="建立驗證系統所需的已驗證角色"
                        )
                    
                    await member.add_roles(verified_role)
                    await member.remove_roles(unverified_role)
                    state.pending_verification.discard(member.id)
                    
                    success_msg = config.MESSAGES["verify_success"].format(member=member.mention)
                    await welcome_channel.send(success_msg)
                    logger.info(f"✅ {member} 驗證成功")
                    
                except asyncio.TimeoutError:
                    # 驗證超時，踢出成員
                    timeout_msg = config.MESSAGES["verify_timeout"].format(member=member.mention)
                    await welcome_channel.send(timeout_msg)
                    await member.kick(reason="驗證超時")
                    logger.warning(f"⏰ {member} 驗證超時，已踢出")
                    
            except Exception as e:
                logger.error(f"發送驗證訊息失敗: {e}")

async def auto_unlock(guild: discord.Guild):
    """自動解鎖計時器"""
    await asyncio.sleep(config.RAID_LOCK_DURATION)
    if state.raid_active:
        state.raid_active = False
        locked = await lock_all_channels(guild, lock=False)
        logger.info(f"自動解鎖完成，已解鎖 {locked} 個頻道")
        
        unlock_msg = config.MESSAGES["raid_ended"]
        await log_to_channel(guild, unlock_msg, discord.Color.green())

@bot.event
async def on_message(message: discord.Message):
    """訊息事件 - Spam 檢測"""
    # 忽略 bot 自己的訊息
    if message.author.bot:
        return
    
    # 忽略 DM
    if not message.guild:
        return
    
    # === Spam 檢測 ===
    if state.antispam_enabled:
        user_id = message.author.id
        
        # 檢查是否為受信任使用者或管理員
        if not await is_admin_or_trusted(user_id):
            now = datetime.now()
            
            # 記錄此條訊息
            if user_id not in state.user_messages:
                state.user_messages[user_id] = []
            state.user_messages[user_id].append(now)
            
            # 清理超過時間窗口的記錄
            cutoff = now - timedelta(seconds=config.SPAM_TIME_WINDOW)
            state.user_messages[user_id] = [t for t in state.user_messages[user_id] if t > cutoff]
            
            # 檢查是否超過限制
            if len(state.user_messages[user_id]) > config.SPAM_MESSAGE_LIMIT:
                if await check_cooldown(f"spam_{user_id}"):
                    logger.warning(f"⚠️ Spam 偵測: {message.author} 在 {config.SPAM_TIME_WINDOW} 秒內發送了 {len(state.user_messages[user_id])} 條訊息")
                    
                    # 發送警報
                    alert_msg = config.MESSAGES["spam_detected"].format(
                        user=message.author.mention,
                        window=config.SPAM_TIME_WINDOW,
                        count=len(state.user_messages[user_id]),
                        duration=config.SPAM_MUTE_DURATION
                    )
                    await log_to_channel(message.guild, alert_msg, discord.Color.orange())
                    
                    # 執行處置
                    try:
                        if config.SPAM_ACTION == "mute":
                            # 禁言
                            duration = timedelta(seconds=config.SPAM_MUTE_DURATION)
                            await message.author.timeout(duration, reason="Spam 檢測觸發")
                            state.raid_muted_users.append(message.author.id)
                            state.raid_log.append(RaidEvent(
                                timestamp=datetime.now(),
                                event_type="mute",
                                target_id=message.author.id,
                                target_name=str(message.author),
                                details=f"Spam 檢測：{len(state.user_messages[user_id])} 條訊息"
                            ))
                            logger.info(f"已禁言 {message.author} {config.SPAM_MUTE_DURATION} 秒")
                        elif config.SPAM_ACTION == "kick":
                            await message.author.kick(reason="Spam 檢測觸發")
                            state.raid_kicked_users.append(message.author.id)
                            state.raid_log.append(RaidEvent(
                                timestamp=datetime.now(),
                                event_type="kick",
                                target_id=message.author.id,
                                target_name=str(message.author),
                                details="Spam 檢測觸發"
                            ))
                        elif config.SPAM_ACTION == "ban":
                            await message.author.ban(reason="Spam 檢測觸發", delete_message_days=1)
                            state.raid_banned_users.append(message.author.id)
                            state.raid_log.append(RaidEvent(
                                timestamp=datetime.now(),
                                event_type="ban",
                                target_id=message.author.id,
                                target_name=str(message.author),
                                details="Spam 檢測觸發"
                            ))
                    except Exception as e:
                        logger.error(f"執行 Spam 處置失敗: {e}")
                    
                    # 清理該使用者的記錄
                    state.user_messages[user_id] = []

    # === Anti-link 防廣告/邀請 ===
    if state.antilink_enabled and not message.author.bot:
        # 跳過管理員和信任用戶
        if not await is_admin_or_trusted(message.author.id):
            content = message.content.lower()
            # 偵測邀請連結、廣告連結
            invite_patterns = ['discord.gg/', 'discord.com/invite/', 'discordapp.com/invite/']
            url_patterns = ['http://', 'https://', 'www.']
            
            has_invite = any(p in content for p in invite_patterns)
            has_url = any(p in content for p in url_patterns)
            
            if has_invite or (has_url and config.ANTILINK_BLOCK_ALL_URLS):
                try:
                    await message.delete()
                    # 私訊提醒
                    try:
                        await message.author.send(
                            f"⚠️ 你的訊息在 **{message.guild.name}** 被刪除，原因：\n"
                            f"{'包含 Discord 邀請連結' if has_invite else '包含外部連結'}\n"
                            f"管理員可使用 `/antilink` 關閉此功能。"
                        )
                    except:
                        pass
                    logger.info(f"Anti-link 刪除訊息: {message.author} - {message.content[:50]}")
                    return
                except discord.Forbidden:
                    logger.warning("Anti-link 無法刪除訊息，缺少權限")
                except Exception as e:
                    logger.error(f"Anti-link 錯誤: {e}")
    
    # 處理 commands
    await bot.process_commands(message)

# === Slash Commands ===
@bot.tree.command(name="ping", description="檢查機器人延遲")
async def ping(interaction: discord.Interaction):
    """檢查機器人延遲"""
    latency = round(bot.latency * 1000)
    embed = discord.Embed(
        title="🏓 Pong!",
        description=f"延遲: {latency}ms",
        color=discord.Color.green() if latency < 100 else discord.Color.orange()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="help", description="顯示所有指令說明")
async def help_cmd(interaction: discord.Interaction):
    """顯示完整的指令列表（GuardX 風格）"""
    embed = discord.Embed(
        title=f"🛡️ {config.BOT_NAME} 防炸群系統",
        description=(
            f"> ✨ **歡迎使用 {config.BOT_NAME}！**\n"
            f"> 🛡️ 你的 Discord 伺服器防護助手\n"
            f"╰──────────────────────────────────╯"
        ),
        color=discord.Color.from_str("#5865F2")
    )

    # 基礎指令
    embed.add_field(
        name="╭─ 📋 基礎指令 ─╮",
        value=(
            "```ml\n"
            " /panel            » 互動式控制面板\n"
            " /status           » 查看防護狀態\n"
            " /ping             » 查看延遲\n"
            " /help             » 本說明訊息\n"
            "```"
        ),
        inline=False
    )

    # 防護指令
    embed.add_field(
        name="╭─ 🛡️ 防護控制 ─╮",
        value=(
            "```ml\n"
            " /antiraid on/off  » Raid 攻擊檢測\n"
            " /antispam on/off  » Spam 訊息檢測\n"
            " /verify on/off    » 新成員驗證系統\n"
            " /antilink on/off  » 防廣告/邀請連結\n"
            " /unlock           » 手動解鎖頻道\n"
            " /setup            » 互動式設定\n"
            "```"
        ),
        inline=False
    )

    # 復原指令
    embed.add_field(
        name="╭─ 🚑 Raid 復原 ─╮",
        value=(
            "```ml\n"
            " /recover          » 一鍵復原所有影響\n"
            " /raidreport       » 最近一次 Raid 報告\n"
            "```"
        ),
        inline=False
    )

    # 趣味指令
    embed.add_field(
        name="╭─ 🎭 趣味指令 ─╮",
        value=(
            "```ml\n"
            " /say @用戶 訊息    » 讓 Bot 模仿用戶說話\n"
            "```"
        ),
        inline=False
    )

    # 管理指令
    embed.add_field(
        name="╭─ 📋 管理指令 (開發者) ─╮",
        value=(
            "```ml\n"
            " /trust @用戶       » 加入白名單\n"
            " /untrust @用戶     » 移除白名單\n"
            "```"
        ),
        inline=False
    )

    # 自動功能
    embed.add_field(
        name="╭─ ⚡ 自動觸發功能 ─╮",
        value=(
            "```diff\n"
            "+ Raid 檢測   - 短時間大量加入自動鎖頻道\n"
            "+ Spam 檢測   - 短時間大量訊息自動禁言\n"
            "+ 驗證系統   - 新成員需驗證才能發言\n"
            "```"
        ),
        inline=False
    )

    embed.add_field(
        name="━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        value=(
            f"🏷️ **{config.BOT_NAME}** • v1.0.0\n"
            f"💎 盾牌守衛 • 隨時保護你的 Discord 伺服器"
        ),
        inline=False
    )

    embed.set_footer(text=f"{config.BOT_NAME} 防炸系統 • 隨時保護你的伺服器")
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="sync", description="同步所有斜線指令")
async def sync_commands(interaction: discord.Interaction):
    """手動同步 Slash Commands（管理員專用）"""
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ 需要管理員權限", ephemeral=True)
        return
    await interaction.response.send_message("🔄 正在同步指令...", ephemeral=True)
    try:
        # 先清空全局與伺服器指令，避免重複
        bot.tree.clear_commands(guild=None)
        for guild in bot.guilds:
            bot.tree.clear_commands(guild=guild)
        # 只同步到當前伺服器（快速生效，不重複）
        guild = interaction.guild
        bot.tree.copy_global_to(guild=guild)
        await bot.tree.sync(guild=guild)
        await interaction.edit_original_response(content=f"✅ 指令同步完成！伺服器：**{guild.name}**\n請稍等幾秒後重新整理指令列表。")
        logger.info(f"Slash commands 已同步到 {guild.name}")
    except Exception as e:
        await interaction.edit_original_response(content=f"❌ 同步失敗：{e}")
        logger.error(f"指令同步失敗: {e}")


@bot.tree.command(name="setup", description="互動式設定防炸參數")
@app_commands.describe(
    raid_threshold="Raid 觸發閾值（人数）",
    raid_window="Raid 時間窗口（秒）",
    spam_limit="Spam 訊息限制（条）",
    spam_window="Spam 時間窗口（秒）",
    spam_mute="Spam 禁言時間（秒）"
)
async def setup(
    interaction: discord.Interaction,
    raid_threshold: Optional[int] = None,
    raid_window: Optional[int] = None,
    spam_limit: Optional[int] = None,
    spam_window: Optional[int] = None,
    spam_mute: Optional[int] = None
):
    """互動式設定防炸參數"""
    # 檢查權限
    if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
        await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
        return
    
    # 更新設定
    if raid_threshold is not None:
        config.RAID_THRESHOLD = raid_threshold
    if raid_window is not None:
        config.RAID_TIME_WINDOW = raid_window
    if spam_limit is not None:
        config.SPAM_MESSAGE_LIMIT = spam_limit
    if spam_window is not None:
        config.SPAM_TIME_WINDOW = spam_window
    if spam_mute is not None:
        config.SPAM_MUTE_DURATION = spam_mute
    
    # 顯示目前設定
    embed = discord.Embed(
        title="⚙️ 防炸參數設定",
        color=discord.Color.blue(),
        timestamp=datetime.now()
    )
    embed.add_field(name="Raid 檢測", value=f"閾值: {config.RAID_THRESHOLD} 人/{config.RAID_TIME_WINDOW}秒", inline=False)
    embed.add_field(name="Spam 檢測", value=f"限制: {config.SPAM_MESSAGE_LIMIT} 條/{config.SPAM_TIME_WINDOW}秒\n禁言時間: {config.SPAM_MUTE_DURATION}秒", inline=False)
    embed.set_footer(text="使用 /antiraid、/antispam、/verify 來開關功能")
    
    await interaction.response.send_message(embed=embed, ephemeral=True)
    logger.info(f"{interaction.user} 更新了防炸參數")

@bot.tree.command(name="antiraid", description="開關 Raid 檢測")
@app_commands.describe(action="on 或 off")
@app_commands.choices(action=[
    app_commands.Choice(name="on", value="on"),
    app_commands.Choice(name="off", value="off")
])
async def antiraid(interaction: discord.Interaction, action: app_commands.Choice[str]):
    """開關 Raid 檢測"""
    # 檢查權限
    if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
        await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
        return
    
    state.antiraid_enabled = (action.value == "on")
    status = "✅ 已啟用" if state.antiraid_enabled else "❌ 已停用"
    
    embed = discord.Embed(
        title="🛡️ Raid 檢測",
        description=f"Raid 檢測功能: {status}",
        color=discord.Color.green() if state.antiraid_enabled else discord.Color.red()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)
    logger.info(f"{interaction.user} {action.value} Raid 檢測")

@bot.tree.command(name="antispam", description="開關 Spam 檢測")
@app_commands.describe(action="on 或 off")
@app_commands.choices(action=[
    app_commands.Choice(name="on", value="on"),
    app_commands.Choice(name="off", value="off")
])
async def antispam(interaction: discord.Interaction, action: app_commands.Choice[str]):
    """開關 Spam 檢測"""
    # 檢查權限
    if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
        await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
        return
    
    state.antispam_enabled = (action.value == "on")
    status = "✅ 已啟用" if state.antispam_enabled else "❌ 已停用"
    
    embed = discord.Embed(
        title="💬 Spam 檢測",
        description=f"Spam 檢測功能: {status}",
        color=discord.Color.green() if state.antispam_enabled else discord.Color.red()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)
    logger.info(f"{interaction.user} {action.value} Spam 檢測")

@bot.tree.command(name="verify", description="開關驗證系統")
@app_commands.describe(action="on 或 off")
@app_commands.choices(action=[
    app_commands.Choice(name="on", value="on"),
    app_commands.Choice(name="off", value="off")
])
async def verify(interaction: discord.Interaction, action: app_commands.Choice[str]):
    """開關驗證系統"""
    # 檢查權限
    if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
        await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
        return
    
    state.verify_enabled = (action.value == "on")
    status = "✅ 已啟用" if state.verify_enabled else "❌ 已停用"
    
    embed = discord.Embed(
        title="✅ 驗證系統",
        description=f"驗證系統: {status}",
        color=discord.Color.green() if state.verify_enabled else discord.Color.red()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)
    logger.info(f"{interaction.user} {action.value} 驗證系統")

@bot.tree.command(name="antilink", description="開關 Anti-link 防廣告/邀請連結")
@app_commands.describe(action="on 或 off")
@app_commands.choices(action=[
    app_commands.Choice(name="on", value="on"),
    app_commands.Choice(name="off", value="off")
])
async def antilink(interaction: discord.Interaction, action: app_commands.Choice[str]):
    """開關 Anti-link"""
    if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
        await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
        return
    
    state.antilink_enabled = (action.value == "on")
    status = "✅ 已啟用" if state.antilink_enabled else "❌ 已停用"
    mode = "封鎖所有連結" if config.ANTILINK_BLOCK_ALL_URLS else "只封鎖 Discord 邀請"
    
    embed = discord.Embed(
        title="🔗 Anti-link 防廣告",
        description=f"Anti-link: {status}\n模式: {mode}",
        color=discord.Color.green() if state.antilink_enabled else discord.Color.red()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)
    logger.info(f"{interaction.user} {action.value} Anti-link")

@bot.tree.command(name="trust", description="將使用者加入白名單")
@app_commands.describe(user="要加入白名單的使用者")
async def trust(interaction: discord.Interaction, user: discord.Member):
    """將使用者加入白名單"""
    # 檢查權限
    if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
        await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
        return
    
    state.trusted_users.add(user.id)
    embed = discord.Embed(
        title="✅ 加入白名單",
        description=f"{user.mention} 已被加入白名單，不受防炸規則限制",
        color=discord.Color.green()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)
    logger.info(f"{interaction.user} 將 {user} 加入白名單")

@bot.tree.command(name="untrust", description="將使用者從白名單移除")
@app_commands.describe(user="要從白名單移除的使用者")
async def untrust(interaction: discord.Interaction, user: discord.Member):
    """將使用者從白名單移除"""
    # 檢查權限
    if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
        await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
        return
    
    state.trusted_users.discard(user.id)
    embed = discord.Embed(
        title="❌ 移除白名單",
        description=f"{user.mention} 已被從白名單移除",
        color=discord.Color.orange()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)
    logger.info(f"{interaction.user} 將 {user} 從白名單移除")

@bot.tree.command(name="status", description="查看目前防炸狀態")
async def status(interaction: discord.Interaction):
    """查看目前防炸狀態"""
    embed = discord.Embed(
        title=f"📊 {config.BOT_NAME} 系統狀態",
        color=discord.Color.blue(),
        timestamp=datetime.now()
    )
    
    # 功能狀態
    raid_status = "✅ 啟用" if state.antiraid_enabled else "❌ 停用"
    spam_status = "✅ 啟用" if state.antispam_enabled else "❌ 停用"
    verify_status = "✅ 啟用" if state.verify_enabled else "❌ 停用"
    antilink_status = "✅ 啟用" if state.antilink_enabled else "❌ 停用"
    
    embed.add_field(
        name="🛡️ 功能狀態",
        value=(
            f"Raid 檢測: {raid_status}\n"
            f"Spam 檢測: {spam_status}\n"
            f"驗證系統: {verify_status}\n"
            f"Anti-link: {antilink_status}"
        ),
        inline=False
    )
    
    # Raid 統計
    embed.add_field(
        name="📈 Raid 檢測",
        value=f"閾值: {config.RAID_THRESHOLD} 人/{config.RAID_TIME_WINDOW}秒\n目前狀態: {'🚨 攻擊中' if state.raid_active else '✅ 正常'}",
        inline=True
    )
    
    # Spam 統計
    tracked_users = len([uid for uid, msgs in state.user_messages.items() if len(msgs) > 0])
    embed.add_field(
        name="💬 Spam 檢測",
        value=f"限制: {config.SPAM_MESSAGE_LIMIT} 條/{config.SPAM_TIME_WINDOW}秒\n追蹤使用者: {tracked_users}",
        inline=True
    )
    
    # 白名單
    embed.add_field(
        name="⚪ 白名單",
        value=f"受信任使用者: {len(state.trusted_users)} 人",
        inline=False
    )
    
    # 驗證統計
    if state.verify_enabled:
        embed.add_field(
            name="✅ 驗證系統",
            value=f"等待驗證: {len(state.pending_verification)} 人",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


# === 控制面板 (Button Panel) ===
class ControlPanel(ui.View):
    """防護控制面板 - 按鈕視圖"""

    def __init__(self, author_id: int):
        super().__init__(timeout=300)
        self.author_id = author_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """只有指令發起者能操作按鈕"""
        if interaction.user.id != self.author_id:
            await interaction.response.send_message("❌ 只有指令發起者才能操作", ephemeral=True)
            return False
        return True

    @ui.button(label="🛡️ Raid", style=discord.ButtonStyle.primary)
    async def toggle_antiraid(self, interaction: discord.Interaction, button: ui.Button):
        state.antiraid_enabled = not state.antiraid_enabled
        status = "✅ 啟用" if state.antiraid_enabled else "❌ 停用"
        button.label = f"🛡️ Raid ({'ON' if state.antiraid_enabled else 'OFF'})"
        button.style = discord.ButtonStyle.success if state.antiraid_enabled else discord.ButtonStyle.secondary
        await interaction.response.edit_message(view=self)
        await interaction.followup.send(f"Raid 檢測：{status}", ephemeral=True)

    @ui.button(label="⚠️ Spam", style=discord.ButtonStyle.primary)
    async def toggle_antispam(self, interaction: discord.Interaction, button: ui.Button):
        state.antispam_enabled = not state.antispam_enabled
        status = "✅ 啟用" if state.antispam_enabled else "❌ 停用"
        button.label = f"⚠️ Spam ({'ON' if state.antispam_enabled else 'OFF'})"
        button.style = discord.ButtonStyle.success if state.antispam_enabled else discord.ButtonStyle.secondary
        await interaction.response.edit_message(view=self)
        await interaction.followup.send(f"Spam 檢測：{status}", ephemeral=True)

    @ui.button(label="✅ 驗證", style=discord.ButtonStyle.primary)
    async def toggle_verify(self, interaction: discord.Interaction, button: ui.Button):
        state.verify_enabled = not state.verify_enabled
        status = "✅ 啟用" if state.verify_enabled else "❌ 停用"
        button.label = f"✅ 驗證 ({'ON' if state.verify_enabled else 'OFF'})"
        button.style = discord.ButtonStyle.success if state.verify_enabled else discord.ButtonStyle.secondary
        await interaction.response.edit_message(view=self)
        await interaction.followup.send(f"驗證系統：{status}", ephemeral=True)

    @ui.button(label="🔗 Anti-link", style=discord.ButtonStyle.primary)
    async def toggle_antilink(self, interaction: discord.Interaction, button: ui.Button):
        state.antilink_enabled = not state.antilink_enabled
        status = "✅ 啟用" if state.antilink_enabled else "❌ 停用"
        button.label = f"🔗 Anti-link ({'ON' if state.antilink_enabled else 'OFF'})"
        button.style = discord.ButtonStyle.success if state.antilink_enabled else discord.ButtonStyle.secondary
        await interaction.response.edit_message(view=self)
        await interaction.followup.send(f"Anti-link：{status}", ephemeral=True)

    @ui.button(label="🔓 解鎖頻道", style=discord.ButtonStyle.danger)
    async def unlock_channels(self, interaction: discord.Interaction, button: ui.Button):
        state.raid_active = False
        count = len(state.locked_channels)
        if count > 0:
            for channel_id in list(state.locked_channels):
                channel = interaction.guild.get_channel(channel_id)
                if channel:
                    await channel.set_permissions(interaction.guild.default_role, send_messages=None)
            state.locked_channels.clear()
            await interaction.response.edit_message(view=self)
            await interaction.followup.send(f"已解鎖 {count} 個頻道", ephemeral=True)
        else:
            await interaction.followup.send("目前沒有鎖定的頻道", ephemeral=True)

    @ui.button(label="🔄 刷新狀態", style=discord.ButtonStyle.secondary)
    async def refresh_status(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.edit_message(embed=build_status_embed())
        await interaction.followup.send("✅ 狀態已刷新", ephemeral=True)

    @ui.button(label="🚀 一鍵復原", style=discord.ButtonStyle.danger, row=1)
    async def recover_raid(self, interaction: discord.Interaction, button: ui.Button):
        guild = interaction.guild
        recovered = {"unlocked": 0, "unmuted": 0, "unbanned": 0}

        # 解鎖頻道
        for channel_id in list(state.locked_channels):
            channel = guild.get_channel(channel_id)
            if channel:
                try:
                    await channel.set_permissions(guild.default_role, send_messages=None)
                    recovered["unlocked"] += 1
                except:
                    pass
        state.locked_channels.clear()
        state.raid_active = False

        # 解除禁言
        for user_id in state.raid_muted_users:
            member = guild.get_member(user_id)
            if member:
                try:
                    await member.timeout(None, reason="Raid 復原")
                    recovered["unmuted"] += 1
                except:
                    pass

        # 解除封禁
        for user_id in state.raid_banned_users:
            try:
                user = await bot.fetch_user(user_id)
                await guild.unban(user, reason="Raid 復原")
                recovered["unbanned"] += 1
            except:
                pass

        total = sum(recovered.values())
        await interaction.response.edit_message(embed=build_status_embed())
        await interaction.followup.send(
            f"🚀 已復原 {total} 項（解鎖 {recovered['unlocked']} 頻道、解除 {recovered['unmuted']} 禁言、解除 {recovered['unbanned']} 封禁）",
            ephemeral=True
        )


def build_status_embed() -> discord.Embed:
    """建構狀態 Embed"""
    embed = discord.Embed(
        title=f"📌 {config.BOT_NAME} 控制面板",
        color=discord.Color.blue()
    )
    embed.add_field(
        name="🛡️ Raid 檢測",
        value="啟用" if state.antiraid_enabled else "停用",
        inline=True
    )
    embed.add_field(
        name="⚠️ Spam 檢測",
        value="啟用" if state.antispam_enabled else "停用",
        inline=True
    )
    embed.add_field(
        name="✅ 驗證系統",
        value="啟用" if state.verify_enabled else "停用",
        inline=True
    )
    embed.add_field(
        name="🚨 Raid 狀態",
        value="🚨 攻擊中" if state.raid_active else "✅ 正常",
        inline=True
    )
    embed.add_field(
        name="🔒 鎖定頻道",
        value=f"{len(state.locked_channels)} 個",
        inline=True
    )
    embed.add_field(
        name="⚪ 白名單",
        value=f"{len(state.trusted_users)} 人",
        inline=True
    )
    embed.set_footer(text="點擊按鈕切換功能，只有指令發起者可操作")
    return embed


@bot.tree.command(name="panel", description="顯示防護控制面板")
async def panel(interaction: discord.Interaction):
    """顯示互動式控制面板"""
    embed = build_status_embed()
    view = ControlPanel(author_id=interaction.user.id)
    await interaction.response.send_message(embed=embed, view=view)
    logger.info(f"{interaction.user} 開啟了控制面板")


# === 復原相關指令 ===
@bot.tree.command(name="recover", description="執行 Raid 後一鍵復原")
@app_commands.describe(
    user="要解除封禁的用戶（可選）",
    unban_all="是否解除伺服器所有封禁（慎用）",
    unlock_all="是否解鎖所有頻道（重設 send_messages 權限）",
    delete_recent_channels="刪除 Raid 期間新增的頻道",
    hours="刪除多少小時內新增的頻道（預設 24 小時）"
)
async def recover(interaction: discord.Interaction, user: Optional[discord.User] = None, unban_all: Optional[bool] = False, unlock_all: Optional[bool] = False, delete_recent_channels: Optional[bool] = False, hours: Optional[int] = 24):
    """一鍵復原所有 Raid 期間的影響，可指定用戶或解除所有封禁"""
    # 先立即回應，避免 Discord 3 秒超時
    try:
        # 檢查權限
        if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
            await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
            return
        await interaction.response.send_message("⏳ 正在執行復原...")
    except Exception as e:
        logger.error(f"recover 初始回應失敗: {e}")
        try:
            await interaction.followup.send(f"❌ 處理失敗：{e}", ephemeral=True)
        except:
            pass
        return

    recovered = {"unlocked": 0, "unmuted": 0, "unbanned": 0, "kicked_unbanned": 0, "deleted_channels": 0}
    guild = interaction.guild

    # 1. 解鎖所有頻道
    if unlock_all:
        # 強制重設所有頻道的 send_messages 權限
        for channel in guild.text_channels:
            try:
                await channel.set_permissions(guild.default_role, send_messages=None, overwrite_reason=f"Raid 復原：重設權限 by {interaction.user}")
                recovered["unlocked"] += 1
            except:
                pass
        state.locked_channels.clear()
    else:
        for channel_id in list(state.locked_channels):
            channel = guild.get_channel(channel_id)
            if channel:
                try:
                    await channel.set_permissions(guild.default_role, send_messages=None)
                    recovered["unlocked"] += 1
                except:
                    pass
        state.locked_channels.clear()

    # 1.5 刪除 Raid 期間新增的頻道
    if delete_recent_channels:
        threshold = datetime.now(timezone.utc) - timedelta(hours=hours)
        for channel in list(guild.text_channels) + list(guild.voice_channels):
            try:
                if channel.created_at > threshold:
                    await channel.delete(reason=f"Raid 復原：刪除 {hours} 小時內新增的頻道")
                    recovered["deleted_channels"] += 1
            except:
                pass

    # 2. 解除 Raid 狀態
    state.raid_active = False

    # 3. 解除禁言（如果是 Bot 造成的）
    for user_id in state.raid_muted_users:
        member = guild.get_member(user_id)
        if member:
            try:
                await member.timeout(None, reason="Raid 復原：解除禁言")
                recovered["unmuted"] += 1
            except:
                pass

    # 4. 解除封禁 — 選擇性邏輯
    if user:
        # 指定單個用戶
        try:
            await guild.unban(user, reason=f"Raid 復原：{interaction.user} 手動解除")
            recovered["unbanned"] = 1
        except Exception as e:
            await interaction.edit_original_response(content=f"❌ 解除封禁失敗：{e}")
            return
    elif unban_all:
        # 解除伺服器所有封禁
        try:
            banned_users = [entry async for entry in guild.bans()]
            for ban_entry in banned_users:
                try:
                    await guild.unban(ban_entry.user, reason="Raid 復原：解除所有封禁")
                    recovered["unbanned"] += 1
                except:
                    pass
        except Exception as e:
            logger.error(f"獲取封禁列表失敗: {e}")
    else:
        # 只解除 Bot 自己封禁的
        for user_id in state.raid_banned_users:
            try:
                user_obj = await bot.fetch_user(user_id)
                await guild.unban(user_obj, reason="Raid 復原：解除封禁")
                recovered["unbanned"] += 1
            except:
                pass

    # 5. 踢出的用戶解除封禁（如果是 Raid 期間踢出的）
    for user_id in state.raid_kicked_users:
        try:
            user_obj = await bot.fetch_user(user_id)
            await guild.unban(user_obj, reason="Raid 復原：解除踢出記錄")
            recovered["kicked_unbanned"] += 1
        except:
            pass

    # 產出報告
    embed = discord.Embed(
        title="✅ Raid 復原完成",
        color=discord.Color.green(),
        timestamp=datetime.now()
    )
    embed.add_field(name="🔓 已解鎖頻道", value=recovered["unlocked"], inline=True)
    embed.add_field(name="🔊 已解除禁言", value=recovered["unmuted"], inline=True)
    embed.add_field(name="⛔ 已解除封禁", value=recovered["unbanned"], inline=True)
    embed.add_field(name="🚪 已恢復踢出用戶", value=recovered["kicked_unbanned"], inline=True)
    if recovered["deleted_channels"] > 0:
        embed.add_field(name="🗑️ 已刪除頻道", value=recovered["deleted_channels"], inline=True)
    total = sum(recovered.values())
    embed.description = f"共執行 {total} 項復原操作"
    mode_info = []
    if unlock_all:
        mode_info.append("🔓 解鎖所有頻道")
    if unban_all:
        mode_info.append("⛔ 解除所有封禁")
    if delete_recent_channels:
        mode_info.append(f"🗑️ 刪除 {hours} 小時內頻道")
    if user:
        mode_info.append(f"👤 對象: {user.mention}")
    if mode_info:
        embed.add_field(name="⚙️ 模式", value="\n".join(mode_info), inline=False)
    embed.set_footer(text=f"復原時間：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    await interaction.edit_original_response(embed=embed, content="")
    logger.info(f"{interaction.user} 執行了 Raid 復原，共 {total} 項操作")


@bot.tree.command(name="raidreport", description="查看最近一次 Raid 的詳細報告")
async def raidreport(interaction: discord.Interaction):
    """查看 Raid 事件的詳細記錄"""
    if not state.raid_log:
        embed = discord.Embed(
            title="📋 Raid 報告",
            description="目前沒有任何 Raid 記錄",
            color=discord.Color.grey()
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    embed = discord.Embed(
        title="📋 最近一次 Raid 報告",
        color=discord.Color.red(),
        timestamp=state.raid_start_time or datetime.now()
    )

    # 統計
    event_counts = {}
    for event in state.raid_log:
        event_counts[event.event_type] = event_counts.get(event.event_type, 0) + 1

    stats_text = ""
    for etype, count in event_counts.items():
        emoji_map = {"raid_start": "🚨", "lock": "🔒", "ban": "⛔", "mute": "🔇", "kick": "🚪", "unlock": "🔓"}
        stats_text += f"{emoji_map.get(etype, '•')} {etype}: {count}次\n"

    embed.add_field(name="📊 事件統計", value=stats_text or "無", inline=False)

    # 列出被處置的用戶
    if state.raid_banned_users:
        embed.add_field(name="⛔ 封禁用戶", value=f"{len(state.raid_banned_users)} 人", inline=True)
    if state.raid_muted_users:
        embed.add_field(name="🔇 禁言用戶", value=f"{len(state.raid_muted_users)} 人", inline=True)
    if state.raid_kicked_users:
        embed.add_field(name="🚪 踢出用戶", value=f"{len(state.raid_kicked_users)} 人", inline=True)

    embed.add_field(name="🔒 鎖定頻道", value=f"{len(state.locked_channels)} 個", inline=True)
    embed.add_field(name="🚨 Raid 狀態", value="仍在攻擊中" if state.raid_active else "已解除", inline=True)

    # 詳細時間線
    timeline = ""
    for event in sorted(state.raid_log, key=lambda x: x.timestamp):
        time_str = event.timestamp.strftime("%H:%M:%S")
        emoji_map = {"raid_start": "🚨", "lock": "🔒", "ban": "⛔", "mute": "🔇", "kick": "🚪", "unlock": "🔓"}
        emoji = emoji_map.get(event.event_type, "•")
        timeline += f"`{time_str}` {emoji} {event.details}\n"

    embed.add_field(name="⏱️ 事件時間線", value=timeline or "無", inline=False)
    embed.set_footer(text=f"共 {len(state.raid_log)} 條記錄")

    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="say", description="讓 Bot 模仿某個用戶說話（僅限伺服器內、好玩用）")
@app_commands.describe(
    user="要模仿的用戶",
    message="要說的話"
)
async def say(interaction: discord.Interaction, user: discord.Member, message: str):
    """使用 Webhook 讓 Bot 模仿指定用戶發言（看不出來是 Bot）"""
    # 權限檢查：管理員、白名單、信任用戶
    if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
        await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
        return

    # 限制訊息長度
    if len(message) > 2000:
        await interaction.response.send_message("❌ 訊息太長，請限制在 2000 字以內", ephemeral=True)
        return

    try:
        # 創建 Webhook 模仿該用戶
        webhook = await interaction.channel.create_webhook(name=user.display_name)
        # 用 webhook 發送訊息（頭像、名字都會是該用戶）
        await webhook.send(
            content=message,
            username=user.display_name,
            avatar_url=user.display_avatar.url,
            wait=True
        )
        # 刪除 webhook 避免濫用
        await webhook.delete()
        # 偷偷刪除原指令訊息
        try:
            await interaction.delete_original_response()
        except:
            pass
        logger.info(f"{interaction.user} 讓 Bot 模仿 {user} 說話: {message[:50]}...")
    except discord.Forbidden:
        await interaction.response.send_message("❌ Bot 缺少「管理 Webhook」權限，請到伺服器設定幫 Bot 開啟", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ 執行失敗：{e}", ephemeral=True)
        logger.error(f"/say 執行失敗: {e}")



@bot.tree.command(name="unlock", description="手動解鎖所有頻道")
async def unlock(interaction: discord.Interaction):
    """手動解鎖所有頻道"""
    # 檢查權限
    if not interaction.user.guild_permissions.administrator and not await is_admin_or_trusted(interaction.user.id):
        await interaction.response.send_message("❌ 需要管理員權限才能使用此指令", ephemeral=True)
        return
    
    if not state.raid_active and len(state.locked_channels) == 0:
        await interaction.response.send_message("❌ 目前沒有鎖定的頻道", ephemeral=True)
        return
    
    state.raid_active = False
    locked = await lock_all_channels(interaction.guild, lock=False)
    
    embed = discord.Embed(
        title="🔓 頻道已解鎖",
        description=f"已解鎖 {locked} 個頻道",
        color=discord.Color.green()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)
    logger.info(f"{interaction.user} 手動解鎖了所有頻道")

# === 錯誤處理 ===
@bot.event
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    """處理 slash command 錯誤"""
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("❌ 權限不足", ephemeral=True)
    elif isinstance(error, app_commands.CommandOnCooldown):
        await interaction.response.send_message(
            f"⏰ 指令冷卻中，請等待 {error.retry_after:.1f} 秒",
            ephemeral=True
        )
    else:
        logger.error(f"Command 錯誤: {error}")
        await interaction.response.send_message("❌ 發生錯誤，請聯絡管理員", ephemeral=True)

# === 主程式進入點 ===
if __name__ == "__main__":
    import os
    
    # 優先從環境變數讀取 token（雲端部署用）
    # 如果沒有則用 config.py 的設定（本地開發用）
    TOKEN = os.getenv('DISCORD_BOT_TOKEN', config.DISCORD_BOT_TOKEN)
    
    # 檢查 token 是否設定
    if TOKEN == "YOUR_BOT_TOKEN_HERE" or not TOKEN:
        logger.error("❌ 請先設定 DISCORD_BOT_TOKEN")
        print("\n" + "="*60)
        print("錯誤：尚未設定 Discord Bot Token")
        print("請選擇以下方式之一設定：")
        print("1. 建立 .env 檔案，寫入：DISCORD_BOT_TOKEN=你的token")
        print("2. 在 Railway/Render 設定環境變數")
        print("3. 將 token 填入 config.py 的 DISCORD_BOT_TOKEN")
        print("="*60 + "\n")
        exit(1)
    
    # 啟動 bot
    try:
        logger.info("正在啟動防炸機器人...")
        bot.run(TOKEN)
    except discord.LoginFailure:
        logger.error("❌ Token 無效，請檢查設定")
    except Exception as e:
        logger.error(f"❌ 啟動失敗: {e}")
