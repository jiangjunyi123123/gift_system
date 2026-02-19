/**
 * 响应式测试脚本
 * 专门测试不同视口大小下的页面显示
 * 
 * 运行方式: node e2e/responsive-test.js
 */

import puppeteer from 'puppeteer-core';
import fs from 'fs';
import path from 'path';

// 常见的Chrome安装路径
const CHROME_PATHS = [
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  process.env.LOCALAPPDATA + '\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
];

function findChrome() {
  for (const chromePath of CHROME_PATHS) {
    if (fs.existsSync(chromePath)) {
      console.log(`✓ 找到浏览器: ${chromePath}`);
      return chromePath;
    }
  }
  throw new Error('未找到Chrome或Edge浏览器');
}

const delay = (ms) => new Promise(resolve => setTimeout(resolve, ms));

async function takeScreenshot(page, name, description) {
  try {
    const screenshotPath = path.join('e2e', 'screenshots', `${name}.png`);
    await page.screenshot({ 
      path: screenshotPath,
      fullPage: false
    });
    console.log(`  📸 ${description} - ${screenshotPath}`);
    return true;
  } catch (error) {
    console.log(`  ⚠ 截图失败: ${error.message}`);
    return false;
  }
}

async function testViewport(browser, viewport) {
  console.log(`\n${'='.repeat(60)}`);
  console.log(`测试视口: ${viewport.desc} (${viewport.width}x${viewport.height})`);
  console.log('='.repeat(60));
  
  let page;
  try {
    // 为每个视口创建新页面
    page = await browser.newPage();
    await page.setViewport({ 
      width: viewport.width, 
      height: viewport.height 
    });
    
    // 访问登录页面
    await page.goto('http://localhost:5173/#/login', { 
      waitUntil: 'networkidle2',
      timeout: 30000 
    });
    
    await delay(1500);
    
    // 截图初始状态
    await takeScreenshot(
      page, 
      `responsive-${viewport.name}-01-initial`, 
      `${viewport.desc} 初始状态`
    );
    
    // 查找Logo
    const logo = await page.$('.login-logo');
    if (!logo) {
      console.log('  ⚠ 未找到Logo元素');
      return { viewport: viewport.desc, success: false, reason: '未找到Logo' };
    }
    
    // 点击Logo显示表单
    await logo.click();
    await delay(1000);
    
    // 截图表单显示状态
    await takeScreenshot(
      page, 
      `responsive-${viewport.name}-02-form`, 
      `${viewport.desc} 表单显示`
    );
    
    // 验证表单元素
    const formCard = await page.$('.login-card');
    const usernameInput = await page.$('input[placeholder="请输入账号"]');
    const passwordInput = await page.$('input[placeholder="请输入密码"]');
    const loginButton = await page.$('.login-submit');
    
    const allVisible = formCard && usernameInput && passwordInput && loginButton;
    
    if (allVisible) {
      console.log(`  ✅ ${viewport.desc} - 所有元素正常显示`);
      
      // 测试输入
      await usernameInput.type('test');
      await passwordInput.type('test123');
      await delay(500);
      
      // 截图输入状态
      await takeScreenshot(
        page, 
        `responsive-${viewport.name}-03-filled`, 
        `${viewport.desc} 输入状态`
      );
      
      return { viewport: viewport.desc, success: true };
    } else {
      console.log(`  ❌ ${viewport.desc} - 部分元素未显示`);
      return { viewport: viewport.desc, success: false, reason: '部分元素未显示' };
    }
    
  } catch (error) {
    console.log(`  ❌ ${viewport.desc} - 测试失败: ${error.message}`);
    return { viewport: viewport.desc, success: false, reason: error.message };
  } finally {
    if (page) {
      await page.close();
    }
  }
}

async function runResponsiveTests() {
  console.log('\n🚀 开始响应式测试\n');
  console.log('='.repeat(60));
  
  const chromePath = findChrome();
  
  const viewports = [
    { name: 'mobile-small', width: 320, height: 568, desc: 'iPhone 5/SE (小屏手机)' },
    { name: 'mobile-medium', width: 375, height: 667, desc: 'iPhone 6/7/8 (中屏手机)' },
    { name: 'mobile-large', width: 414, height: 896, desc: 'iPhone 11 Pro Max (大屏手机)' },
    { name: 'mobile-landscape', width: 667, height: 375, desc: '手机横屏' },
    { name: 'tablet-portrait', width: 768, height: 1024, desc: 'iPad 竖屏' },
    { name: 'tablet-landscape', width: 1024, height: 768, desc: 'iPad 横屏' },
    { name: 'desktop-small', width: 1280, height: 720, desc: '小屏桌面' },
    { name: 'desktop-medium', width: 1440, height: 900, desc: '中屏桌面' },
    { name: 'desktop-large', width: 1920, height: 1080, desc: '大屏桌面' },
    { name: 'desktop-ultra', width: 2560, height: 1440, desc: '超大屏桌面' },
  ];
  
  let browser;
  const results = [];
  
  try {
    console.log('\n📦 启动浏览器...');
    browser = await puppeteer.launch({
      executablePath: chromePath,
      headless: false,
      args: [
        '--no-sandbox',
        '--disable-setuid-sandbox',
        '--disable-dev-shm-usage',
      ],
    });
    console.log('✓ 浏览器启动成功\n');
    
    // 测试每个视口
    for (const viewport of viewports) {
      const result = await testViewport(browser, viewport);
      results.push(result);
      await delay(500);
    }
    
    // 生成报告
    console.log('\n' + '='.repeat(60));
    console.log('📊 响应式测试总结');
    console.log('='.repeat(60));
    
    const passCount = results.filter(r => r.success).length;
    const failCount = results.filter(r => !r.success).length;
    
    console.log(`\n总计测试: ${results.length} 个视口`);
    console.log(`✅ 通过: ${passCount}`);
    console.log(`❌ 失败: ${failCount}`);
    console.log(`成功率: ${((passCount / results.length) * 100).toFixed(1)}%\n`);
    
    // 显示失败的视口
    const failures = results.filter(r => !r.success);
    if (failures.length > 0) {
      console.log('失败的视口:');
      failures.forEach(f => {
        console.log(`  - ${f.viewport}: ${f.reason}`);
      });
      console.log();
    }
    
    // 保存报告
    const reportPath = 'e2e/responsive-test-report.json';
    fs.writeFileSync(reportPath, JSON.stringify({
      summary: { 
        total: results.length, 
        pass: passCount, 
        fail: failCount,
        successRate: `${((passCount / results.length) * 100).toFixed(1)}%`
      },
      results: results,
      timestamp: new Date().toISOString(),
    }, null, 2));
    
    console.log(`📄 测试报告已保存: ${reportPath}`);
    console.log(`📸 所有截图保存在: e2e/screenshots/\n`);
    
  } catch (error) {
    console.error('\n❌ 测试执行出错:', error.message);
  } finally {
    if (browser) {
      await browser.close();
      console.log('✓ 浏览器已关闭\n');
    }
  }
}

runResponsiveTests().catch(console.error);
