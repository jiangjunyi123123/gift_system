# 吾悦有礼 · 部署指南

适用于：线下喜糖/伴手礼门店，后端 Django + MySQL，前端 React（浏览器 + Android App）。

---

## 云服务器 + 域名 部署流程（推荐按此顺序做）

假设你的域名是 **`gift.yourdomain.com`**（也可以是主域名 `yourdomain.com`），云服务器系统为 **Ubuntu 22.04**。

### 第 1 步：域名解析

在域名服务商（阿里云、腾讯云、万网等）控制台：

- 添加 **A 记录**：主机记录填 `gift`（子域名）或 `@`（主域名），记录值填**云服务器的公网 IP**，保存。
- 等待几分钟生效，本地测试：`ping gift.yourdomain.com` 能通即可。

### 第 2 步：云服务器安装环境

SSH 登录服务器后执行：

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv nginx mysql-server

# Python 3.10+ 一般已带；若需 3.10：
# sudo apt install -y software-properties-common && sudo add-apt-repository ppa:deadsnakes/ppa && sudo apt install -y python3.10 python3.10-venv
```

安装 MySQL 时若提示设置 root 密码，请设一个并记住。

### 第 3 步：MySQL 建库

```bash
sudo mysql -u root -p
```

在 MySQL 里执行：

```sql
CREATE DATABASE gift_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'gift_user'@'localhost' IDENTIFIED BY '这里填强密码';
GRANT ALL PRIVILEGES ON gift_system.* TO 'gift_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 第 4 步：上传代码并配置环境变量

- 用 Git、FTP 或 SCP 把项目上传到服务器，例如放到 `/opt/gift_system`。
- 在 `/opt/gift_system` 下创建 `.env`：

```bash
cd /opt/gift_system
nano .env
```

内容（**把域名和密码改成你的**）：

```bash
DEBUG=False
SECRET_KEY=用下面命令生成一个
ALLOWED_HOSTS=gift.yourdomain.com

DB_NAME=gift_system
DB_USER=gift_user
DB_PASSWORD=上面你设的MySQL密码
DB_HOST=localhost
DB_PORT=3306
```

生成 SECRET_KEY：

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

把输出粘贴到 `.env` 的 `SECRET_KEY=` 后面，保存退出。

### 第 5 步：后端虚拟环境与依赖

项目已支持从 `.env` 自动读配置（python-dotenv），无需手动 export。

```bash
cd /opt/gift_system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn

python manage.py migrate
python manage.py createsuperuser
```

### 第 6 步：Nginx 配置（用你的域名）

```bash
sudo nano /etc/nginx/sites-available/gift_system
```

写入（**把 `gift.yourdomain.com` 换成你的域名**，`/opt/gift_system` 若路径不同请改）：

```nginx
server {
    listen 80;
    server_name gift.yourdomain.com;

    location / {
        root /opt/gift_system/frontend_dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /admin/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /media/ {
        alias /opt/gift_system/media/;
    }

    location /static/ {
        alias /opt/gift_system/static/;
    }
}
```

启用并测试：

```bash
sudo ln -sf /etc/nginx/sites-available/gift_system /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 第 7 步：申请 HTTPS 证书（Let's Encrypt）

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d gift.yourdomain.com
```

按提示选邮箱、同意条款，选「重定向 HTTP 到 HTTPS」。证书会自动续期。

### 第 8 步：前端构建（API 地址用你的域名）

在**你本地电脑**（或服务器上装了 Node 的话也可在服务器）执行：

```bash
cd frontend/gift-system-frontend
# 必须用 https 和你实际域名
export VITE_API_BASE_URL=https://gift.yourdomain.com
npm run build
```

把生成的 `dist` 目录里所有文件上传到服务器的 `/opt/gift_system/frontend_dist`（没有就建目录）。

### 第 9 步：用 systemd 常驻运行后端

```bash
sudo nano /etc/systemd/system/gift_system.service
```

写入（注意路径和用户名按你实际改）：

```ini
[Unit]
Description=吾悦有礼 Django
After=network.target mysql.service

[Service]
User=root
Group=root
WorkingDirectory=/opt/gift_system
Environment="PATH=/opt/gift_system/venv/bin"
EnvironmentFile=/opt/gift_system/.env
ExecStart=/opt/gift_system/venv/bin/gunicorn gift_system.wsgi:application --bind 127.0.0.1:8000 --workers 2
Restart=always

[Install]
WantedBy=multi-user.target
```

注意：systemd 的 `EnvironmentFile` 只支持 `KEY=VALUE` 每行一个。若你的 `.env` 里有以 `#` 开头的注释行，建议单独生成一份给 systemd 用：

```bash
grep -v '^#' /opt/gift_system/.env | grep -v '^$' > /opt/gift_system/.env.systemd
```

然后把 service 里的 `EnvironmentFile=/opt/gift_system/.env` 改成 `EnvironmentFile=/opt/gift_system/.env.systemd`。若 `.env` 本身没有注释，可直接用 `.env`。

然后执行：

```bash
sudo systemctl daemon-reload
sudo systemctl enable gift_system
sudo systemctl start gift_system
sudo systemctl status gift_system
```

### 第 10 步：验证与 Android

- 浏览器访问：**https://gift.yourdomain.com**，应打开前端登录页。
- 登录后能正常开单、看库存即表示部署成功。
- Android App：在本地用 `VITE_API_BASE_URL=https://gift.yourdomain.com` 重新执行 `npm run build` 和 `cap sync`，再打 APK 安装，App 会连到你的云服务器。

---

## 一、部署架构示意

```
[ 手机/电脑浏览器 或 Android App ]
            ↓ HTTPS
[ Nginx ]  ← 反向代理 + 静态文件
            ↓
[ Gunicorn ]  ← Django 应用
            ↓
[ MySQL ]     ← 数据库
```

- **后端**：放在一台有公网 IP 或域名的服务器上（云服务器或店里固定网络）。
- **前端**：  
  - **浏览器访问**：同一台服务器用 Nginx 提供前端静态文件。  
  - **Android App**：打包时把 API 地址写成该服务器地址，App 只连后端。

---

## 二、服务器准备（以 Linux 为例）

### 1. 系统与软件

- 系统：Ubuntu 22.04 或 CentOS 7+（云服务器或本机 Linux 均可）。
- 需安装：
  - Python 3.10+
  - MySQL 8.0（或 5.7）
  - Nginx
  - Node.js 18+（仅用于在服务器或本机执行一次 `npm run build`，也可在本地构建后上传 `dist`）

### 2. 创建 MySQL 数据库

```bash
# 登录 MySQL
mysql -u root -p

# 建库、用户（密码请改成强密码）
CREATE DATABASE gift_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'gift_user'@'localhost' IDENTIFIED BY '你的数据库密码';
GRANT ALL PRIVILEGES ON gift_system.* TO 'gift_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

---

## 三、后端部署（Django）

### 1. 上传代码与虚拟环境

在服务器上（例如目录 `/opt/gift_system`）：

```bash
# 上传项目后
cd /opt/gift_system
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install gunicorn       # 生产用 WSGI 服务
```

### 2. 生产环境配置

用**环境变量**区分开发/生产，避免把密码写进代码。

在项目根目录创建 `.env`（不要提交到 Git），例如：

```bash
# .env 示例（生产服务器上使用）
DEBUG=False
SECRET_KEY=请换成随机长字符串
ALLOWED_HOSTS=你的域名或IP,例如:api.xxx.com,192.168.1.100

DB_NAME=gift_system
DB_USER=gift_user
DB_PASSWORD=你的数据库密码
DB_HOST=localhost
DB_PORT=3306
```

修改 `gift_system/settings.py`，在文件开头读取环境变量：

```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# 从环境变量读取，便于部署
SECRET_KEY = os.environ.get('SECRET_KEY', '开发用默认key-请生产环境务必设置')
DEBUG = os.environ.get('DEBUG', 'True').lower() in ('true', '1', 'yes')
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# 数据库
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME', 'gift_system'),
        'USER': os.environ.get('DB_USER', 'root'),
        'PASSWORD': os.environ.get('DB_PASSWORD', '123456'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '3306'),
        'OPTIONS': {'charset': 'utf8mb4'},
    }
}
```

（若你暂时不想用 `.env`，可先直接在 `settings.py` 里写死生产用的 `DEBUG=False`、`ALLOWED_HOSTS`、数据库密码，再逐步改为环境变量。）

### 3. 静态与媒体文件

```bash
source venv/bin/activate
cd /opt/gift_system
python manage.py collectstatic --noinput   # 若未配置 STATIC_ROOT，可先跳过
python manage.py migrate
python manage.py createsuperuser           # 创建管理员
```

### 4. 用 Gunicorn 跑 Django

```bash
cd /opt/gift_system
source venv/bin/activate
gunicorn gift_system.wsgi:application --bind 127.0.0.1:8000 --workers 2
```

确认本机 `curl http://127.0.0.1:8000/api/...` 能访问后，再用 Nginx 反代（见下）。

---

## 四、Nginx 配置（反向代理 + 前端静态）

假设：
- 域名或 IP：`your-domain.com` 或 `192.168.1.100`
- 前端构建产物放在：`/opt/gift_system/frontend_dist`
- 后端由 Gunicorn 监听 `127.0.0.1:8000`

在 Nginx 里新增一个 server（例如 `/etc/nginx/conf.d/gift_system.conf`）：

```nginx
server {
    listen 80;
    server_name your-domain.com;   # 或 192.168.1.100，无域名可写 _ 或 IP

    # 前端静态（浏览器访问）
    location / {
        root /opt/gift_system/frontend_dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    # 后端 API
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 登录、刷新 token 等
    location /admin/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 上传的图片等媒体文件
    location /media/ {
        alias /opt/gift_system/media/;
    }

    # 静态文件（若 collectstatic）
    location /static/ {
        alias /opt/gift_system/static/;
    }
}
```

然后：

```bash
sudo nginx -t
sudo systemctl reload nginx
```

---

## 五、前端构建与 API 地址

### 1. 构建时指定后端地址

部署到 **your-domain.com** 或 **192.168.1.100** 时，构建前端要带上该地址，这样浏览器和 App 都请求同一后端：

```bash
cd frontend/gift-system-frontend

# 方式一：环境变量（推荐）
export VITE_API_BASE_URL=https://your-domain.com
npm run build

# 方式二：或写进 .env.production 再构建
# 内容：VITE_API_BASE_URL=https://your-domain.com
npm run build
```

把生成的 `dist` 目录里的所有文件上传到服务器 `/opt/gift_system/frontend_dist`（或你 Nginx 里写的 `root` 路径）。

### 2. Android App 打包

App 里请求的 API 就是上面用的 `VITE_API_BASE_URL`。因此：

- 构建前端时已设为 `https://your-domain.com`（或你的服务器 IP），再执行 `npm run build` 和 `cap sync`，打出来的 APK 就会连这台服务器。
- 若暂时没有 HTTPS，可先用 `http://192.168.1.100`（注意：Android 9+ 默认不允许明文 HTTP，需在应用里或服务器侧配合处理，建议尽快上 HTTPS）。

---

## 六、HTTPS（推荐）

用 Let’s Encrypt 免费证书（需域名）：

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

证书生效后，把前端的 `VITE_API_BASE_URL` 改为 `https://your-domain.com`，重新构建前端并部署。

---

## 七、后台常驻运行（Gunicorn）

用 systemd 让 Gunicorn 开机自启、崩溃重启。新建 `/etc/systemd/system/gift_system.service`：

```ini
[Unit]
Description=Gift System Django
After=network.target mysql.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/gift_system
Environment="PATH=/opt/gift_system/venv/bin"
EnvironmentFile=/opt/gift_system/.env
ExecStart=/opt/gift_system/venv/bin/gunicorn gift_system.wsgi:application --bind 127.0.0.1:8000 --workers 2
Restart=always

[Install]
WantedBy=multi-user.target
```

然后：

```bash
sudo systemctl daemon-reload
sudo systemctl enable gift_system
sudo systemctl start gift_system
sudo systemctl status gift_system
```

---

## 八、部署检查清单

| 步骤 | 说明 |
|------|------|
| 1. MySQL | 建库、建用户、执行 migrate |
| 2. 环境变量 | .env 中 DEBUG=False、SECRET_KEY、ALLOWED_HOSTS、数据库密码 |
| 3. Gunicorn | 能本机访问 127.0.0.1:8000 |
| 4. Nginx | 配置反向代理、静态、/media/、/static/，reload 生效 |
| 5. 前端构建 | VITE_API_BASE_URL=你的域名或IP，npm run build，上传到 frontend_dist |
| 6. HTTPS | 有域名则用 certbot 配置 |
| 7. systemd | gift_system.service 启用并运行 |
| 8. App | 用同一 API 地址重新打包 APK |

---

## 九、无域名、仅内网（如店里一台电脑）

- 把「your-domain.com」全部换成**这台电脑的局域网 IP**（如 192.168.1.100）。
- 前端构建：`VITE_API_BASE_URL=http://192.168.1.100`，然后 `npm run build`，上传到该机的 Nginx 目录。
- 手机和电脑都连同一 WiFi，浏览器访问 `http://192.168.1.100`，App 打包时也用该地址即可。
- 若没有 Nginx，可暂时用 Gunicorn 只跑后端，前端在本地用 `npm run build` 后把 `dist` 用简单 HTTP 服务器（如 `python -m http.server 8080`）在 192.168.1.100 上提供，或交给 Nginx 统一提供。

按上述步骤做完即可完成部署；遇到具体报错可把 Nginx/ Gunicorn/ 浏览器控制台错误贴出来继续排查。
