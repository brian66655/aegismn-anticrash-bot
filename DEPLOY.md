# Discord 防炸機器人 - 部署指南

本文件详细说明如何将 Discord 防炸機器人部署到各种平台。

## 📋 目录

1. [准备工作](#准备工作)
2. [本地部署](#本地部署)
3. [云平台部署](#云平台部署)
   - [Railway](#railway)
   - [Render](#render)
   - [Heroku](#heroku)
4. [VPS 部署](#vps-部署)
5. [Docker 部署](#docker-部署)
6. [维护与更新](#维护与更新)

---

## 🔧 准备工作

### 1. 获取 Discord Bot Token

如果您还没有 Bot Token，请先依照 [README.md](README.md#1-取得-discord-bot-token) 中的说明创建 Bot 并获取 Token。

### 2. 邀请 Bot 到服务器

确保 Bot 已经被邀请到您的 Discord 服务器，并且拥有足够的权限（参考 [README.md](README.md#2-邀請-bot-到您的伺服器)）。

### 3. 修改代码以适应云平台

云平台通常使用环境变量来设置敏感信息（如 Bot Token）。请修改 `bot.py`，使其能够从环境变量读取 Token：

在 `bot.py` 文件末尾的主程序进入点处，修改如下：

```python
# === 主程序进入点 ===
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    # 尝试从 .env 文件加载环境变量（本地开发用）
    load_dotenv()
    
    # 优先从环境变量读取，如果没有则使用 config.py 中的设定
    TOKEN = os.getenv('DISCORD_BOT_TOKEN', config.DISCORD_BOT_TOKEN)
    
    # 检查 token 是否设定
    if TOKEN == "YOUR_BOT_TOKEN_HERE" or not TOKEN:
        logger.error("❌ 请先设定 DISCORD_BOT_TOKEN 环境变量或在 config.py 中设定")
        print("\n" + "="*60)
        print("错误：尚未设定 Discord Bot Token")
        print("请设定环境变量 DISCORD_BOT_TOKEN 或在 config.py 中设定")
        print("="*60 + "\n")
        exit(1)
    
    # 启动 bot
    try:
        logger.info("正在启动防炸机器人...")
        bot.run(TOKEN)
    except discord.LoginFailure:
        logger.error("❌ Token 无效，请检查设定")
    except Exception as e:
        logger.error(f"❌ 启动失败: {e}")
```

### 4. 创建 `.env` 文件（本地开发用）

在项目根目录创建 `.env` 文件（不要提交到 Git）：

```env
DISCORD_BOT_TOKEN=你的_Bot_Token_在这里
```

### 5. 更新 `.gitignore`

确保敏感文件不会被提交到 Git 仓库：

```gitignore
# 环境变量文件
.env

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/

# 日志文件
*.log

# IDE
.vscode/
.idea/
*.swp
*.swo

# 操作系统
.DS_Store
Thumbs.db
```

---

## 💻 本地部署

### 步骤 1：安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 步骤 2：设定配置

编辑 `config.py`，设定您的参数（可以参考 [README.md](README.md#配置说明)）。

### 步骤 3：启动机器人

```bash
python bot.py
```

### 步骤 4：测试

在 Discord 服务器中使用 `/ping` 指令测试机器人是否正常运行。

---

## ☁️ 云平台部署

### Railway

[Railway](https://railway.app/) 是一个简单易用的云平台，适合部署 Discord 机器人。

#### 部署步骤：

1. **注册账号**：使用 GitHub 或 Email 注册 Railway

2. **创建新项目**：
   - 点击「New Project」
   - 选择「Deploy from GitHub repo」
   - 授权 Railway 访问您的 GitHub 仓库

3. **推送代码到 GitHub**：
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/your-username/anticrash-bot.git
   git push -u origin main
   ```

4. **设定环境变量**：
   - 在 Railway 项目页面，点击「Variables」
   - 新增环境变量：
     ```
     DISCORD_BOT_TOKEN=你的_Bot_Token
     ```

5. **部署**：
   - Railway 会自动检测 Python 项目并安装依赖
   - 部署完成后，机器人会自动启动

6. **查看日志**：
   - 在 Railway 项目页面，点击「Deployments」可以查看实时日志

#### 费用：

- Railway 提供免费额度（每月 $5 免费额度）
- 超出后按实际使用量计费

---

### Render

[Render](https://render.com/) 是另一个优秀的云平台，提供免费方案。

#### 部署步骤：

1. **注册账号**：使用 GitHub 或 Email 注册 Render

2. **创建新 Web Service**：
   - 点击「New +」→「Web Service」
   - 连接您的 GitHub 仓库

3. **设定服务**：
   - **Name**: 给您的服务取一个名字（如 `discord-anticrash-bot`）
   - **Environment**: `Python 3`
   - **Build Command**: 
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command**: 
     ```bash
     python bot.py
     ```

4. **设定环境变量**：
   - 在「Environment」页面，点击「Add Environment Variable」
   - 新增：
     ```
     DISCORD_BOT_TOKEN=你的_Bot_Token
     ```

5. **部署**：
   - 点击「Create Web Service」
   - Render 会自动构建和部署您的项目

6. **保持机器人运行**：
   - Render 的免费方案会在 15 分钟无活动后休眠
   - 可以使用 [UptimeRobot](https://uptimerobot.com/) 定期 ping 您的服务以保持清醒

#### 费用：

- 免费方案：适合小型项目，有休眠限制
- 付费方案：从 $7/月开始

---

### Heroku

[Heroku](https://www.heroku.com/) 是一个老牌云平台，但已经开始收费。

#### 部署步骤：

1. **注册账号**：在 Heroku 注册并验证账号

2. **安装 Heroku CLI**：
   ```bash
   # macOS (使用 Homebrew)
   brew tap heroku/brew && brew install heroku
   
   # Windows: 下载安装程序
   # https://devcenter.heroku.com/articles/heroku-cli
   ```

3. **登录 Heroku**：
   ```bash
   heroku login
   ```

4. **创建 Heroku 应用**：
   ```bash
   heroku create your-bot-name
   ```

5. **设定环境变量**：
   ```bash
   heroku config:set DISCORD_BOT_TOKEN=你的_Bot_Token
   ```

6. **创建 `Procfile`**：
   在项目根目录创建 `Procfile`（无副档名），内容如下：
   ```
   worker: python bot.py
   ```

7. **部署**：
   ```bash
   git add .
   git commit -m "Ready for deployment"
   git push heroku main
   ```

8. **启动机器人**：
   ```bash
   heroku ps:scale worker=1
   ```

#### 费用：

- 2022 年 11 月起，Heroku 已取消免费方案
- 付费方案从 $5/月起

---

## 🖥️ VPS 部署

如果您有一台 VPS（虚拟专用服务器），可以手动部署机器人。

### 步骤 1：连接到 VPS

```bash
ssh user@your-server-ip
```

### 步骤 2：安装 Python 和 pip

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv git

# CentOS/RHEL
sudo dnf install python3 python3-pip git
```

### 步骤 3：上传代码

```bash
# 方法 1: 使用 Git
git clone https://github.com/your-username/anticrash-bot.git
cd anticrash-bot

# 方法 2: 使用 SCP 上传
# 在本地电脑执行：
scp -r anticrash-bot user@your-server-ip:~/
```

### 步骤 4：安装依赖

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 步骤 5：设定环境变量

```bash
# 创建 .env 文件
nano .env
# 写入：DISCORD_BOT_TOKEN=你的_Bot_Token
```

### 步骤 6：使用 systemd 保持机器人运行（推荐）

创建 systemd 服务文件：

```bash
sudo nano /etc/systemd/system/discord-bot.service
```

写入以下内容（请替换路径和用户名）：

```ini
[Unit]
Description=Discord AntiCrash Bot
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/home/your-username/anticrash-bot
Environment="PATH=/home/your-username/anticrash-bot/venv/bin"
ExecStart=/home/your-username/anticrash-bot/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启用并启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable discord-bot
sudo systemctl start discord-bot
sudo systemctl status discord-bot  # 检查状态
```

查看日志：

```bash
sudo journalctl -u discord-bot -f
```

### 步骤 7：使用 screen 或 tmux（简易方法）

如果不想配置 systemd，可以使用 `screen`：

```bash
# 安装 screen
sudo apt install screen

# 创建新会话
screen -S discord-bot

# 启动机器人
cd anticrash-bot
source venv/bin/activate
python bot.py

# 按 Ctrl+A 然后按 D 离开会话（机器人会继续在背景执行）
# 重新连接：screen -r discord-bot
```

---

## 🐳 Docker 部署

使用 Docker 可以简化部署流程，确保环境一致性。

### 步骤 1：创建 `Dockerfile`

在项目根目录创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY . .

# 设定环境变量（可以在 docker run 时覆盖）
ENV DISCORD_BOT_TOKEN=""

# 启动机器人
CMD ["python", "bot.py"]
```

### 步骤 2：创建 `.dockerignore`

```dockerignore
.env
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.git/
.gitignore
*.log
```

### 步骤 3：构建 Docker 镜像

```bash
docker build -t discord-anticrash-bot .
```

### 步骤 4：运行容器

```bash
docker run -d \
  --name discord-bot \
  --restart unless-stopped \
  -e DISCORD_BOT_TOKEN=你的_Bot_Token \
  discord-anticrash-bot
```

### 步骤 5：查看日志

```bash
docker logs -f discord-bot
```

### 使用 Docker Compose（可选）

创建 `docker-compose.yml`：

```yaml
version: '3.8'

services:
  discord-bot:
    build: .
    container_name: discord-anticrash-bot
    restart: unless-stopped
    environment:
      - DISCORD_BOT_TOKEN=${DISCORD_BOT_TOKEN}
    volumes:
      - ./logs:/app/logs
```

创建 `.env` 文件并设定 Token，然后运行：

```bash
docker-compose up -d
```

---

## 🔄 维护与更新

### 更新代码

```bash
# 本地开发
git pull origin main
pip install -r requirements.txt  # 如果有新依赖
python bot.py

# VPS (systemd)
cd /path/to/anticrash-bot
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart discord-bot

# Docker
git pull origin main
docker-compose build
docker-compose up -d
```

### 查看日志

```bash
# 本地
# 直接查看控制台输出

# VPS (systemd)
sudo journalctl -u discord-bot -f

# Docker
docker logs -f discord-bot

# Railway/Render
# 在平台的控制面板查看
```

### 备份配置

定期备份 `config.py` 和任何自定义配置：

```bash
# 创建备份
cp config.py config.py.backup

# 或使用 Git 管理配置
git add config.py
git commit -m "Update config"
git push
```

---

## 📚 其他资源

- [Discord.py 官方文档](https://discordpy.readthedocs.io/)
- [Railway 文档](https://docs.railway.app/)
- [Render 文档](https://render.com/docs)
- [Docker 文档](https://docs.docker.com/)

---

**🎉 恭喜！您已经学会了如何部署 Discord 防炸机器人！**

如有任何问题，欢迎参考 [README.md](README.md) 或开 Issue 询问。
