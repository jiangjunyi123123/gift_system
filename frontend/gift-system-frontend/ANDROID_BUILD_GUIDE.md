# 📱 Android APK 打包指南

## 一、环境准备

### 1. 安装 Android Studio
- 下载地址：https://developer.android.com/studio
- 安装时需要勾选 Android SDK

### 2. 配置环境变量
添加以下环境变量（Windows）：
```
ANDROID_HOME = C:\Users\你的用户名\AppData\Local\Android\Sdk
Path 中添加：%ANDROID_HOME%\platform-tools
```

### 3. 安装 JDK 17+
- 下载地址：https://adoptium.net/

---

## 二、配置服务器地址（重要！）

### 方法1：创建 `.env.production` 文件
在 `frontend/gift-system-frontend/` 目录下创建 `.env.production` 文件：

```env
# 将 YOUR_SERVER_IP 改为您的服务器实际IP或域名
VITE_API_BASE_URL=http://YOUR_SERVER_IP:8000
VITE_APP_TITLE=礼品销售系统
```

### 方法2：直接修改 request.js
修改 `src/api/request.js` 第 7 行：
```javascript
const API_BASE_URL = 'http://YOUR_SERVER_IP:8000'
```

⚠️ **重要**: 
- 如果手机和服务器在同一局域网，使用服务器的局域网IP（如 `192.168.1.100`）
- 如果要外网访问，需要有公网IP或域名
- Django 的 `settings.py` 中 `ALLOWED_HOSTS` 需要添加服务器IP

---

## 三、打包步骤

### 步骤 1：构建前端项目
```bash
cd frontend/gift-system-frontend
npm run build
```

### 步骤 2：添加 Android 平台（首次需要）
```bash
npx cap add android
```

### 步骤 3：同步代码到 Android 项目
```bash
npx cap sync android
```

### 步骤 4：打开 Android Studio
```bash
npx cap open android
```

### 步骤 5：在 Android Studio 中打包
1. 等待 Gradle 同步完成（首次可能需要较长时间）
2. 菜单栏：`Build` → `Build Bundle(s) / APK(s)` → `Build APK(s)`
3. 等待打包完成
4. 点击右下角 `locate` 找到生成的 APK 文件

---

## 四、快捷命令

```bash
# 一键构建并同步
npm run android:build

# 打开 Android Studio
npm run android:open

# 在连接的手机/模拟器上运行（需要开启开发者模式）
npm run android:run
```

---

## 五、常见问题

### Q1: 网络请求失败？
- 检查手机和服务器网络是否互通
- 确认 Django 服务已启动
- 确认 `ALLOWED_HOSTS` 包含服务器IP
- Android 9+ 默认禁止 HTTP，配置已在 capacitor.config.ts 中处理

### Q2: Gradle 同步失败？
- 检查网络连接（可能需要配置代理）
- 尝试 `File` → `Sync Project with Gradle Files`
- 清理缓存：`File` → `Invalidate Caches / Restart`

### Q3: 如何配置应用图标？
将图标文件放入：
- `android/app/src/main/res/mipmap-mdpi/` (48x48)
- `android/app/src/main/res/mipmap-hdpi/` (72x72)
- `android/app/src/main/res/mipmap-xhdpi/` (96x96)
- `android/app/src/main/res/mipmap-xxhdpi/` (144x144)
- `android/app/src/main/res/mipmap-xxxhdpi/` (192x192)

### Q4: 如何签名发布？
1. 在 Android Studio 中：`Build` → `Generate Signed Bundle / APK`
2. 创建新的 keystore 或使用已有的
3. 选择 release 构建类型
4. 完成签名打包

---

## 六、Django 后端配置提醒

确保 `gift_system/settings.py` 中：

```python
# 允许的主机（添加您的服务器IP）
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'YOUR_SERVER_IP']

# CORS 配置（添加手机访问源）
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://YOUR_SERVER_IP:3000",
    "capacitor://localhost",  # Capacitor APP
    "http://localhost",       # Capacitor APP
]
```

启动 Django 时绑定所有网卡：
```bash
python manage.py runserver 0.0.0.0:8000
```

---

## 📋 打包检查清单

- [ ] 已修改 API 地址为服务器实际地址
- [ ] Django ALLOWED_HOSTS 已添加服务器IP
- [ ] Django CORS 已配置
- [ ] Django 已使用 `0.0.0.0:8000` 启动
- [ ] 手机和服务器在同一网络（或有公网访问）
- [ ] Android Studio 已安装
- [ ] 已运行 `npm run build`
- [ ] 已运行 `npx cap sync android`

