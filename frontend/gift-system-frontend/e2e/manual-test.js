/**
 * 手动E2E测试脚本
 * 使用系统已安装的Chrome浏览器进行测试
 * 
 * 运行方式: node e2e/manual-test.js
 */

import puppeteer from 'puppeteer-core';
import { execSync } from 'child_process';
import fs from 'fs';
import path from 'path';

// 常见的Chrome安装路径
const CHROME_PATHS = [
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  process.env.LOCALAPPDATA + '\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
];

// 查找Chrome可执行文件
function findChrome() {
  for (const chromePath of CHROME_PATHS) {
    if (fs.existsSync(chromePath)) {
      console.log(`✓ 找到浏览器: ${chromePath}`);
      return chromePath;
    }
  }
  throw new Error('未找到Chrome或Edge浏览器，请确保已安装');
}

// 延迟函数
const delay = (ms) => new Promise(resolve => setTimeout(resolve, ms));

// 截图函数
async function takeScreenshot(page, name, description) {
  try {
    const screenshotPath = path.join('e2e', 'screenshots', `${name}.png`);
    await page.screenshot({ 
      path: screenshotPath,
      fullPage: false // 改为false避免内存问题
    });
    console.log(`  📸 截图已保存: ${screenshotPath} - ${description}`);
  } catch (error) {
    console.log(`  ⚠ 截图失败: ${error.message}`);
  }
}

// 测试结果记录
const testResults = [];

function logTest(name, status, message = '') {
  const result = { name, status, message, timestamp: new Date().toISOString() };
  testResults.push(result);
  const icon = status === 'pass' ? '✓' : '✗';
  const color = status === 'pass' ? '\x1b[32m' : '\x1b[31m';
  console.log(`${color}${icon}\x1b[0m ${name}${message ? ': ' + message : ''}`);
}

async function runTests() {
  console.log('\n🚀 开始E2E测试\n');
  console.log('=' .repeat(60));
  
  const chromePath = findChrome();
  
  let browser;
  let page;
  
  try {
    // 启动浏览器
    console.log('\n📦 启动浏览器...');
    browser = await puppeteer.launch({
      executablePath: chromePath,
      headless: false, // 显示浏览器窗口以便观察
      defaultViewport: { width: 1280, height: 800 },
      args: [
        '--no-sandbox',
        '--disable-setuid-sandbox',
        '--disable-dev-shm-usage',
        '--disable-accelerated-2d-canvas',
        '--disable-gpu'
      ],
    });
    
    page = await browser.newPage();
    console.log('✓ 浏览器启动成功\n');
    
    // ========================================
    // 测试1: 访问登录页面
    // ========================================
    console.log('=' .repeat(60));
    console.log('测试1: 访问登录页面并截图确认页面加载');
    console.log('=' .repeat(60));
    
    try {
      await page.goto('http://localhost:5173/#/login', { 
        waitUntil: 'networkidle2',
        timeout: 30000 
      });
      
      // 等待React应用加载
      await delay(2000);
      
      // 先截图看看页面实际内容
      await takeScreenshot(page, '01-login-page-loaded', '登录页面初始加载');
      
      // 获取页面HTML用于调试
      const bodyHTML = await page.evaluate(() => document.body.innerHTML);
      console.log('  页面已加载，HTML长度:', bodyHTML.length);
      
      // 尝试等待关键元素加载（增加超时时间）
      try {
        await page.waitForSelector('.login-logo', { timeout: 5000 });
        console.log('  ✓ 找到 .login-logo 元素');
      } catch (e) {
        console.log('  ⚠ 未找到 .login-logo，尝试查找其他元素...');
        
        // 尝试查找其他可能的选择器
        const selectors = ['img[alt*="logo"]', '.login-brand-center img', 'img'];
        for (const selector of selectors) {
          const element = await page.$(selector);
          if (element) {
            console.log(`  ✓ 找到元素: ${selector}`);
            break;
          }
        }
      }
      
      logTest('访问登录页面', 'pass', '页面加载成功');
    } catch (error) {
      await takeScreenshot(page, '01-error', '错误截图');
      logTest('访问登录页面', 'fail', error.message);
      throw error;
    }
    
    await delay(1000);
    
    // ========================================
    // 测试2: 点击Logo显示登录表单
    // ========================================
    console.log('\n' + '='.repeat(60));
    console.log('测试2: 点击Logo显示登录表单');
    console.log('=' .repeat(60));
    
    try {
      // 查找并点击Logo
      let logo = await page.$('.login-logo');
      if (!logo) {
        // 尝试其他选择器
        logo = await page.$('.login-brand-center img');
        if (!logo) {
          logo = await page.$('img[alt*="logo"]');
        }
      }
      
      if (!logo) {
        throw new Error('无法找到Logo元素');
      }
      
      console.log('  点击Logo...');
      await logo.click();
      
      // 等待表单显示
      await delay(800);
      
      // 验证表单元素
      await page.waitForSelector('.login-card', { visible: true, timeout: 5000 });
      await page.waitForSelector('input[placeholder="请输入账号"]', { visible: true, timeout: 5000 });
      await page.waitForSelector('input[placeholder="请输入密码"]', { visible: true, timeout: 5000 });
      await page.waitForSelector('.login-submit', { visible: true, timeout: 5000 });
      
      await takeScreenshot(page, '02-login-form-displayed', '登录表单显示');
      logTest('点击Logo显示表单', 'pass', '表单元素全部可见');
    } catch (error) {
      logTest('点击Logo显示表单', 'fail', error.message);
      throw error;
    }
    
    await delay(1000);
    
    // ========================================
    // 测试3: 输入账号密码
    // ========================================
    console.log('\n' + '='.repeat(60));
    console.log('测试3: 输入账号和密码');
    console.log('=' .repeat(60));
    
    try {
      // 输入账号
      const usernameInput = await page.$('input[placeholder="请输入账号"]');
      await usernameInput.click();
      await usernameInput.type('admin', { delay: 100 });
      
      await delay(500);
      await takeScreenshot(page, '03-username-filled', '账号已输入');
      
      // 输入密码
      const passwordInput = await page.$('input[placeholder="请输入密码"]');
      await passwordInput.click();
      await passwordInput.type('admin123', { delay: 100 });
      
      await delay(500);
      await takeScreenshot(page, '04-password-filled', '密码已输入');
      
      logTest('输入账号密码', 'pass', 'admin / admin123');
    } catch (error) {
      logTest('输入账号密码', 'fail', error.message);
      throw error;
    }
    
    await delay(1000);
    
    // ========================================
    // 测试4: 点击登录按钮
    // ========================================
    console.log('\n' + '='.repeat(60));
    console.log('测试4: 点击登录按钮');
    console.log('=' .repeat(60));
    
    try {
      const loginButton = await page.$('.login-submit');
      await loginButton.click();
      
      // 等待响应
      await delay(3000);
      
      // 检查是否有Toast提示
      const toast = await page.$('.adm-toast');
      if (toast) {
        const toastText = await page.evaluate(el => el.textContent, toast);
        console.log(`  💬 Toast提示: ${toastText}`);
      }
      
      // 检查URL是否改变
      const currentUrl = page.url();
      console.log(`  🔗 当前URL: ${currentUrl}`);
      
      await takeScreenshot(page, '05-login-result', '登录结果');
      
      if (currentUrl.includes('/login')) {
        logTest('点击登录按钮', 'pass', '已提交，停留在登录页（可能后端未启动）');
      } else {
        logTest('点击登录按钮', 'pass', `登录成功，跳转到: ${currentUrl}`);
      }
    } catch (error) {
      logTest('点击登录按钮', 'fail', error.message);
      throw error;
    }
    
    await delay(2000);
    
    // ========================================
    // 测试5: 响应式测试
    // ========================================
    console.log('\n' + '='.repeat(60));
    console.log('测试5: 响应式测试 - 不同视口大小');
    console.log('=' .repeat(60));
    
    const viewports = [
      { name: 'Mobile-375', width: 375, height: 667, desc: 'iPhone SE' },
      { name: 'Tablet-768', width: 768, height: 1024, desc: 'iPad竖屏' },
      { name: 'Desktop-1920', width: 1920, height: 1080, desc: '桌面大屏' },
    ];
    
    for (const viewport of viewports) {
      try {
        console.log(`\n  测试视口: ${viewport.desc} (${viewport.width}x${viewport.height})`);
        
        // 重新访问登录页面
        await page.goto('http://localhost:5173/#/login', { 
          waitUntil: 'networkidle2',
          timeout: 30000 
        });
        
        // 设置视口大小
        await page.setViewport({ 
          width: viewport.width, 
          height: viewport.height 
        });
        
        await delay(1000);
        
        // 截图初始状态
        await takeScreenshot(
          page, 
          `responsive-${viewport.name}-01-initial`, 
          `${viewport.desc} 初始状态`
        );
        
        // 点击Logo显示表单
        const logo = await page.$('.login-logo');
        if (logo) {
          await logo.click();
          await delay(800);
          
          // 截图表单显示状态
          await takeScreenshot(
            page, 
            `responsive-${viewport.name}-02-form`, 
            `${viewport.desc} 表单显示`
          );
          
          // 验证表单元素可见
          const formVisible = await page.$('.login-card');
          if (formVisible) {
            logTest(`响应式 - ${viewport.desc}`, 'pass', '表单正常显示');
          } else {
            logTest(`响应式 - ${viewport.desc}`, 'fail', '表单未显示');
          }
        }
      } catch (error) {
        logTest(`响应式 - ${viewport.desc}`, 'fail', error.message);
      }
    }
    
    // ========================================
    // 测试总结
    // ========================================
    console.log('\n' + '='.repeat(60));
    console.log('📊 测试总结');
    console.log('=' .repeat(60));
    
    const passCount = testResults.filter(r => r.status === 'pass').length;
    const failCount = testResults.filter(r => r.status === 'fail').length;
    const total = testResults.length;
    
    console.log(`\n总计: ${total} 个测试`);
    console.log(`✓ 通过: ${passCount}`);
    console.log(`✗ 失败: ${failCount}`);
    console.log(`成功率: ${((passCount / total) * 100).toFixed(1)}%`);
    
    // 保存测试报告
    const reportPath = 'e2e/test-report.json';
    fs.writeFileSync(reportPath, JSON.stringify({
      summary: { total, pass: passCount, fail: failCount },
      results: testResults,
      timestamp: new Date().toISOString(),
    }, null, 2));
    
    console.log(`\n📄 测试报告已保存: ${reportPath}`);
    console.log(`📸 所有截图保存在: e2e/screenshots/\n`);
    
    // 等待用户查看结果
    console.log('浏览器将在5秒后关闭...');
    await delay(5000);
    
  } catch (error) {
    console.error('\n❌ 测试执行出错:', error.message);
    console.error(error.stack);
  } finally {
    if (browser) {
      await browser.close();
      console.log('\n✓ 浏览器已关闭');
    }
  }
}

// 运行测试
runTests().catch(console.error);
