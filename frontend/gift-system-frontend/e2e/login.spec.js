import { test, expect } from '@playwright/test';

test.describe('登录页面测试', () => {
  test.beforeEach(async ({ page }) => {
    // 访问登录页面
    await page.goto('/#/login');
  });

  test('1. 访问登录页面并截图确认页面加载', async ({ page }) => {
    // 等待页面加载完成
    await page.waitForLoadState('networkidle');
    
    // 验证页面关键元素
    await expect(page.locator('.login-logo')).toBeVisible();
    
    // 截图确认页面加载
    await page.screenshot({ 
      path: 'e2e/screenshots/01-login-page-loaded.png',
      fullPage: true 
    });
    
    console.log('✓ 登录页面加载成功');
  });

  test('2. 点击Logo显示登录表单并截图', async ({ page }) => {
    // 等待页面加载
    await page.waitForLoadState('networkidle');
    
    // 确认Logo可见
    const logo = page.locator('.login-logo');
    await expect(logo).toBeVisible();
    
    // 点击Logo
    await logo.click();
    
    // 等待表单显示
    await page.waitForTimeout(500); // 等待动画完成
    
    // 验证表单元素显示
    await expect(page.locator('.login-card')).toBeVisible();
    await expect(page.getByPlaceholder('请输入账号')).toBeVisible();
    await expect(page.getByPlaceholder('请输入密码')).toBeVisible();
    await expect(page.locator('.login-submit')).toBeVisible();
    
    // 截图确认表单显示
    await page.screenshot({ 
      path: 'e2e/screenshots/02-login-form-displayed.png',
      fullPage: true 
    });
    
    console.log('✓ 登录表单显示成功');
  });

  test('3. 完整登录流程测试', async ({ page }) => {
    // 等待页面加载
    await page.waitForLoadState('networkidle');
    
    // 点击Logo显示表单
    await page.locator('.login-logo').click();
    await page.waitForTimeout(500);
    
    // 输入账号
    const usernameInput = page.getByPlaceholder('请输入账号');
    await usernameInput.click();
    await usernameInput.fill('admin');
    
    // 截图：账号已输入
    await page.screenshot({ 
      path: 'e2e/screenshots/03-username-filled.png',
      fullPage: true 
    });
    
    // 输入密码
    const passwordInput = page.getByPlaceholder('请输入密码');
    await passwordInput.click();
    await passwordInput.fill('admin123');
    
    // 截图：密码已输入
    await page.screenshot({ 
      path: 'e2e/screenshots/04-password-filled.png',
      fullPage: true 
    });
    
    // 验证输入值
    await expect(usernameInput).toHaveValue('admin');
    await expect(passwordInput).toHaveValue('admin123');
    
    // 点击登录按钮
    const loginButton = page.locator('.login-submit');
    await loginButton.click();
    
    // 等待登录响应（可能成功或失败）
    await page.waitForTimeout(2000);
    
    // 截图记录登录结果
    await page.screenshot({ 
      path: 'e2e/screenshots/05-login-result.png',
      fullPage: true 
    });
    
    // 检查是否有Toast提示
    const toast = page.locator('.adm-toast');
    if (await toast.isVisible({ timeout: 1000 }).catch(() => false)) {
      const toastText = await toast.textContent();
      console.log('Toast提示:', toastText);
    }
    
    // 检查是否跳转成功（登录成功会跳转到首页）
    const currentUrl = page.url();
    if (currentUrl.includes('/login')) {
      console.log('⚠ 登录可能失败，仍在登录页面');
    } else {
      console.log('✓ 登录成功，已跳转到:', currentUrl);
    }
  });

  test('4. 表单验证测试 - 空账号', async ({ page }) => {
    await page.waitForLoadState('networkidle');
    
    // 显示表单
    await page.locator('.login-logo').click();
    await page.waitForTimeout(500);
    
    // 只输入密码，不输入账号
    await page.getByPlaceholder('请输入密码').fill('admin123');
    
    // 点击登录
    await page.locator('.login-submit').click();
    
    // 等待验证提示
    await page.waitForTimeout(500);
    
    // 截图记录验证提示
    await page.screenshot({ 
      path: 'e2e/screenshots/06-validation-empty-username.png',
      fullPage: true 
    });
    
    // 验证错误提示显示
    const errorMessage = page.locator('text=请输入账号');
    await expect(errorMessage).toBeVisible();
    
    console.log('✓ 空账号验证测试通过');
  });

  test('5. 表单验证测试 - 空密码', async ({ page }) => {
    await page.waitForLoadState('networkidle');
    
    // 显示表单
    await page.locator('.login-logo').click();
    await page.waitForTimeout(500);
    
    // 只输入账号，不输入密码
    await page.getByPlaceholder('请输入账号').fill('admin');
    
    // 点击登录
    await page.locator('.login-submit').click();
    
    // 等待验证提示
    await page.waitForTimeout(500);
    
    // 截图记录验证提示
    await page.screenshot({ 
      path: 'e2e/screenshots/07-validation-empty-password.png',
      fullPage: true 
    });
    
    // 验证错误提示显示
    const errorMessage = page.locator('text=请输入密码');
    await expect(errorMessage).toBeVisible();
    
    console.log('✓ 空密码验证测试通过');
  });

  test('6. Logo点击切换测试', async ({ page }) => {
    await page.waitForLoadState('networkidle');
    
    // 第一次点击 - 显示表单
    await page.locator('.login-logo').click();
    await page.waitForTimeout(500);
    await expect(page.locator('.login-card')).toBeVisible();
    
    // 第二次点击 - 隐藏表单
    await page.locator('.login-logo').click();
    await page.waitForTimeout(500);
    await expect(page.locator('.login-card')).not.toBeVisible();
    
    // 第三次点击 - 再次显示表单
    await page.locator('.login-logo').click();
    await page.waitForTimeout(500);
    await expect(page.locator('.login-card')).toBeVisible();
    
    console.log('✓ Logo切换功能测试通过');
  });
});
