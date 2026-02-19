import { test, expect } from '@playwright/test';

test.describe('响应式测试', () => {
  const viewports = [
    { name: 'Mobile-Portrait', width: 375, height: 667, description: 'iPhone SE' },
    { name: 'Mobile-Landscape', width: 667, height: 375, description: 'iPhone SE横屏' },
    { name: 'Tablet-Portrait', width: 768, height: 1024, description: 'iPad竖屏' },
    { name: 'Tablet-Landscape', width: 1024, height: 768, description: 'iPad横屏' },
    { name: 'Desktop-Small', width: 1280, height: 720, description: '小屏桌面' },
    { name: 'Desktop-Medium', width: 1440, height: 900, description: '中屏桌面' },
    { name: 'Desktop-Large', width: 1920, height: 1080, description: '大屏桌面' },
  ];

  for (const viewport of viewports) {
    test(`${viewport.name} (${viewport.width}x${viewport.height}) - 登录页面显示测试`, async ({ page }) => {
      // 设置视口大小
      await page.setViewportSize({ 
        width: viewport.width, 
        height: viewport.height 
      });
      
      // 访问登录页面
      await page.goto('/#/login');
      await page.waitForLoadState('networkidle');
      
      // 验证页面基本元素可见
      await expect(page.locator('.login-logo')).toBeVisible();
      
      // 截图
      await page.screenshot({ 
        path: `e2e/screenshots/responsive-${viewport.name}-01-initial.png`,
        fullPage: false 
      });
      
      // 点击Logo显示表单
      await page.locator('.login-logo').click();
      await page.waitForTimeout(500);
      
      // 验证表单显示
      await expect(page.locator('.login-card')).toBeVisible();
      
      // 截图表单显示状态
      await page.screenshot({ 
        path: `e2e/screenshots/responsive-${viewport.name}-02-form-shown.png`,
        fullPage: false 
      });
      
      // 验证表单元素可交互
      const usernameInput = page.getByPlaceholder('请输入账号');
      const passwordInput = page.getByPlaceholder('请输入密码');
      const loginButton = page.locator('.login-submit');
      
      await expect(usernameInput).toBeVisible();
      await expect(passwordInput).toBeVisible();
      await expect(loginButton).toBeVisible();
      
      // 测试输入
      await usernameInput.fill('test');
      await passwordInput.fill('test123');
      
      // 截图输入状态
      await page.screenshot({ 
        path: `e2e/screenshots/responsive-${viewport.name}-03-filled.png`,
        fullPage: false 
      });
      
      console.log(`✓ ${viewport.description} (${viewport.width}x${viewport.height}) 测试通过`);
    });
  }

  test('响应式断点测试 - 桌面/移动端切换', async ({ page }) => {
    // 测试移动端视图
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto('/#/login');
    await page.waitForLoadState('networkidle');
    
    // 移动端应该显示视频
    const mobileVideo = page.locator('.login-video-container video');
    await expect(mobileVideo).toBeVisible();
    
    await page.screenshot({ 
      path: 'e2e/screenshots/responsive-breakpoint-mobile.png',
      fullPage: false 
    });
    
    // 切换到桌面视图
    await page.setViewportSize({ width: 1920, height: 1080 });
    await page.waitForTimeout(500);
    
    // 桌面端应该显示图片轮播
    const desktopImages = page.locator('.login-image-container');
    await expect(desktopImages).toBeVisible();
    
    await page.screenshot({ 
      path: 'e2e/screenshots/responsive-breakpoint-desktop.png',
      fullPage: false 
    });
    
    console.log('✓ 响应式断点切换测试通过');
  });

  test('响应式 - 表单在不同屏幕尺寸下的可用性', async ({ page }) => {
    const testSizes = [
      { width: 320, height: 568, name: 'iPhone 5' },
      { width: 375, height: 812, name: 'iPhone X' },
      { width: 414, height: 896, name: 'iPhone 11 Pro Max' },
    ];

    for (const size of testSizes) {
      await page.setViewportSize(size);
      await page.goto('/#/login');
      await page.waitForLoadState('networkidle');
      
      // 显示表单
      await page.locator('.login-logo').click();
      await page.waitForTimeout(500);
      
      // 验证表单元素不会溢出
      const loginCard = page.locator('.login-card');
      const cardBox = await loginCard.boundingBox();
      
      if (cardBox) {
        expect(cardBox.width).toBeLessThanOrEqual(size.width);
        console.log(`✓ ${size.name}: 表单宽度 ${cardBox.width}px <= 视口宽度 ${size.width}px`);
      }
      
      // 验证所有表单元素可见且可交互
      await expect(page.getByPlaceholder('请输入账号')).toBeVisible();
      await expect(page.getByPlaceholder('请输入密码')).toBeVisible();
      await expect(page.locator('.login-submit')).toBeVisible();
      
      // 截图
      await page.screenshot({ 
        path: `e2e/screenshots/responsive-form-${size.name.replace(/\s+/g, '-')}.png`,
        fullPage: true 
      });
    }
    
    console.log('✓ 小屏幕表单可用性测试通过');
  });

  test('响应式 - 横竖屏切换测试', async ({ page }) => {
    // 竖屏
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto('/#/login');
    await page.waitForLoadState('networkidle');
    
    await page.locator('.login-logo').click();
    await page.waitForTimeout(500);
    
    await page.screenshot({ 
      path: 'e2e/screenshots/responsive-portrait.png',
      fullPage: true 
    });
    
    // 横屏
    await page.setViewportSize({ width: 812, height: 375 });
    await page.waitForTimeout(500);
    
    // 验证表单仍然可见和可用
    await expect(page.locator('.login-card')).toBeVisible();
    await expect(page.getByPlaceholder('请输入账号')).toBeVisible();
    
    await page.screenshot({ 
      path: 'e2e/screenshots/responsive-landscape.png',
      fullPage: true 
    });
    
    console.log('✓ 横竖屏切换测试通过');
  });

  test('响应式 - 触摸目标大小测试（移动端）', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto('/#/login');
    await page.waitForLoadState('networkidle');
    
    // 点击Logo显示表单
    await page.locator('.login-logo').click();
    await page.waitForTimeout(500);
    
    // 检查按钮大小（移动端触摸目标应至少44x44px）
    const loginButton = page.locator('.login-submit');
    const buttonBox = await loginButton.boundingBox();
    
    if (buttonBox) {
      console.log(`登录按钮尺寸: ${buttonBox.width}px x ${buttonBox.height}px`);
      expect(buttonBox.height).toBeGreaterThanOrEqual(40); // 允许一些容差
    }
    
    // 检查Logo大小
    const logo = page.locator('.login-logo');
    const logoBox = await logo.boundingBox();
    
    if (logoBox) {
      console.log(`Logo尺寸: ${logoBox.width}px x ${logoBox.height}px`);
      expect(logoBox.height).toBeGreaterThanOrEqual(40);
    }
    
    console.log('✓ 触摸目标大小测试通过');
  });
});
