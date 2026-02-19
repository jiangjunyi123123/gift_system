# E2E测试文档

本目录包含前端应用的端到端(E2E)测试套件。

## 📋 目录结构

```
e2e/
├── README.md                      # 本文件
├── FINAL_TEST_REPORT.md           # 完整测试报告
├── TEST_REPORT.md                 # 简要测试报告
├── login.spec.js                  # Playwright登录测试
├── responsive.spec.js             # Playwright响应式测试
├── manual-test.js                 # Puppeteer完整测试脚本
├── responsive-test.js             # Puppeteer响应式测试脚本
├── test-report.json               # JSON测试报告
├── responsive-test-report.json    # 响应式测试JSON报告
└── screenshots/                   # 测试截图目录
```

## 🚀 快速开始

### 1. 启动开发服务器

```bash
npm run dev
```

确保应用运行在 `http://localhost:5173`

### 2. 运行测试

**推荐: 使用Puppeteer测试（无需额外安装）**

```bash
# 运行完整登录测试
npm run test:manual

# 运行响应式测试
npm run test:responsive
```

**可选: 使用Playwright测试（需要先安装浏览器）**

```bash
# 安装Playwright浏览器
npx playwright install chromium

# 运行所有Playwright测试
npm run test:e2e

# 运行特定测试
npm run test:e2e:login      # 只运行登录测试
npm run test:e2e:responsive # 只运行响应式测试

# 以UI模式运行
npm run test:e2e:ui

# 以调试模式运行
npm run test:e2e:debug
```

## 📝 测试套件说明

### Puppeteer测试（推荐用于快速测试）

#### manual-test.js
- **用途**: 完整的登录流程测试
- **特点**: 
  - 自动查找系统Chrome浏览器
  - 显示浏览器窗口（headless: false）
  - 生成详细截图
  - 生成JSON测试报告
- **测试内容**:
  1. 访问登录页面
  2. 点击Logo显示表单
  3. 输入账号密码
  4. 点击登录按钮
  5. 验证跳转结果

#### responsive-test.js
- **用途**: 响应式设计测试
- **特点**:
  - 测试多个视口尺寸
  - 为每个视口生成截图
  - 验证表单元素可见性
- **测试的视口**:
  - 小屏手机: 320x568 (iPhone 5/SE)
  - 中屏手机: 375x667 (iPhone 6/7/8)
  - 大屏手机: 414x896 (iPhone 11 Pro Max)
  - 手机横屏: 667x375
  - iPad竖屏: 768x1024
  - iPad横屏: 1024x768
  - 小屏桌面: 1280x720
  - 中屏桌面: 1440x900
  - 大屏桌面: 1920x1080
  - 超大屏: 2560x1440

### Playwright测试（推荐用于CI/CD）

#### login.spec.js
- **用途**: 完整的登录功能测试
- **测试用例**:
  1. 访问登录页面并截图
  2. 点击Logo显示表单
  3. 完整登录流程
  4. 空账号验证
  5. 空密码验证
  6. Logo切换测试

#### responsive.spec.js
- **用途**: 响应式设计测试
- **测试用例**:
  1. 多视口尺寸测试
  2. 桌面/移动端切换
  3. 表单可用性测试
  4. 横竖屏切换
  5. 触摸目标大小测试

## 📊 查看测试结果

### 测试报告

测试完成后，查看以下文件：

1. **FINAL_TEST_REPORT.md** - 完整的测试报告（推荐）
2. **test-report.json** - JSON格式的测试结果
3. **screenshots/** - 所有测试截图

### Playwright报告

```bash
npm run test:e2e:report
```

## 🔧 配置

### Playwright配置

配置文件: `playwright.config.js`

```javascript
{
  baseURL: 'http://localhost:5173',
  testDir: './e2e',
  workers: 1,
  projects: [
    { name: 'chromium' },
    { name: 'mobile-chrome' },
    { name: 'tablet' }
  ]
}
```

### Puppeteer配置

在测试脚本中修改：

```javascript
// manual-test.js 或 responsive-test.js
browser = await puppeteer.launch({
  headless: false,  // 改为true可以无头模式运行
  defaultViewport: { width: 1280, height: 800 },
  // ... 其他配置
});
```

## 🐛 故障排除

### 问题: 找不到Chrome浏览器

**解决方案**: 
1. 确保已安装Chrome或Edge浏览器
2. 或修改测试脚本中的 `CHROME_PATHS` 数组，添加你的浏览器路径

### 问题: 端口5173未响应

**解决方案**: 
1. 确保开发服务器正在运行: `npm run dev`
2. 检查端口是否被占用
3. 修改测试脚本中的URL

### 问题: Playwright浏览器下载失败

**解决方案**: 
1. 使用Puppeteer测试（推荐）
2. 或配置代理后重试安装
3. 或手动下载浏览器

### 问题: 测试超时

**解决方案**: 
1. 增加超时时间
2. 检查网络连接
3. 确保开发服务器响应正常

## 📈 测试最佳实践

### 运行测试前

1. ✅ 确保代码已提交（避免丢失更改）
2. ✅ 确保开发服务器正在运行
3. ✅ 关闭其他可能干扰的Chrome实例

### 测试失败时

1. 🔍 查看截图了解失败原因
2. 🔍 查看控制台输出
3. 🔍 使用调试模式重新运行
4. 🔍 检查是否是环境问题

### 添加新测试

1. 📝 在对应的spec文件中添加测试用例
2. 📝 遵循现有的测试结构
3. 📝 添加清晰的测试描述
4. 📝 确保测试可重复运行

## 🎯 测试覆盖目标

当前覆盖:
- ✅ 登录页面加载
- ✅ Logo交互
- ✅ 表单输入
- ✅ 登录提交
- ✅ 响应式设计（移动端）

待添加:
- ⏳ 表单验证错误
- ⏳ 网络错误处理
- ⏳ 响应式设计（平板、桌面）
- ⏳ 性能测试
- ⏳ 可访问性测试

## 🔗 相关资源

- [Playwright文档](https://playwright.dev/)
- [Puppeteer文档](https://pptr.dev/)
- [Ant Design Mobile](https://mobile.ant.design/)
- [React Testing最佳实践](https://kentcdodds.com/blog/common-mistakes-with-react-testing-library)

## 📞 支持

如有问题，请：
1. 查看测试报告中的故障排除部分
2. 检查测试脚本中的注释
3. 查看项目文档

---

**最后更新**: 2026-02-17  
**维护者**: 开发团队
