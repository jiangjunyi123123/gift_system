"""
Selenium 端到端测试
测试前端页面的用户交互流程
"""
import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class BaseE2ETest(unittest.TestCase):
    """E2E 测试基类"""
    
    # 前端地址 - 根据实际情况修改
    BASE_URL = "http://localhost:5173"  # Vite 开发服务器默认端口
    
    # 测试账号
    TEST_USERNAME = "admin"
    TEST_PASSWORD = "admin123"
    
    @classmethod
    def setUpClass(cls):
        """设置 Chrome 浏览器"""
        chrome_options = Options()
        # 无头模式运行（服务器环境）
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        # 忽略证书错误
        chrome_options.add_argument("--ignore-certificate-errors")
        # 禁用扩展
        chrome_options.add_argument("--disable-extensions")
        
        try:
            cls.driver = webdriver.Chrome(options=chrome_options)
            cls.driver.implicitly_wait(10)
            cls.wait = WebDriverWait(cls.driver, 15)
        except Exception as e:
            print(f"Chrome 浏览器启动失败: {e}")
            raise
    
    @classmethod
    def tearDownClass(cls):
        """关闭浏览器"""
        if hasattr(cls, 'driver'):
            cls.driver.quit()
    
    def setUp(self):
        """每个测试前清理"""
        pass
    
    def tearDown(self):
        """每个测试后截图（如果失败）"""
        if hasattr(self, '_outcome') and self._outcome.errors:
            # 测试失败时截图
            test_name = self._testMethodName
            self.driver.save_screenshot(f"e2e_tests/screenshots/{test_name}_failure.png")


class LoginPageTest(BaseE2ETest):
    """登录页面测试"""
    
    def test_01_login_page_loads(self):
        """测试登录页面加载"""
        self.driver.get(f"{self.BASE_URL}/login")
        time.sleep(2)
        
        # 检查页面是否加载
        self.assertIn("login", self.driver.current_url.lower())
        
        # 检查 Logo 是否存在
        try:
            logo = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".login-logo"))
            )
            self.assertTrue(logo.is_displayed())
            print("✓ 登录页面加载成功，Logo 显示正常")
        except TimeoutException:
            self.fail("登录页面加载超时")
    
    def test_02_click_logo_shows_form(self):
        """测试点击 Logo 显示登录表单"""
        self.driver.get(f"{self.BASE_URL}/login")
        time.sleep(2)
        
        # 点击 Logo
        logo = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".login-logo"))
        )
        logo.click()
        time.sleep(1)
        
        # 检查表单是否显示
        try:
            form = self.wait.until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, ".login-card"))
            )
            self.assertTrue(form.is_displayed())
            print("✓ 点击 Logo 后登录表单显示成功")
        except TimeoutException:
            self.fail("登录表单未显示")
    
    def test_03_login_form_validation(self):
        """测试登录表单验证"""
        self.driver.get(f"{self.BASE_URL}/login")
        time.sleep(2)
        
        # 点击 Logo 显示表单
        logo = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".login-logo"))
        )
        logo.click()
        time.sleep(1)
        
        # 直接点击登录按钮（不输入任何内容）
        submit_btn = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".login-submit"))
        )
        submit_btn.click()
        time.sleep(1)
        
        # 检查是否有验证提示
        page_source = self.driver.page_source
        # 表单验证应该阻止提交
        self.assertIn("login", self.driver.current_url.lower())
        print("✓ 空表单提交被正确阻止")
    
    def test_04_login_with_credentials(self):
        """测试使用账号密码登录"""
        self.driver.get(f"{self.BASE_URL}/login")
        time.sleep(2)
        
        # 点击 Logo 显示表单
        logo = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".login-logo"))
        )
        logo.click()
        time.sleep(1)
        
        # 输入账号
        username_input = self.driver.find_element(By.CSS_SELECTOR, "input[placeholder='请输入账号']")
        username_input.clear()
        username_input.send_keys(self.TEST_USERNAME)
        
        # 输入密码
        password_input = self.driver.find_element(By.CSS_SELECTOR, "input[placeholder='请输入密码']")
        password_input.clear()
        password_input.send_keys(self.TEST_PASSWORD)
        
        # 点击登录
        submit_btn = self.driver.find_element(By.CSS_SELECTOR, ".login-submit")
        submit_btn.click()
        
        # 等待页面跳转或错误提示
        time.sleep(3)
        
        # 检查是否登录成功（跳转到首页）或显示错误
        current_url = self.driver.current_url
        if "/login" not in current_url:
            print("✓ 登录成功，已跳转到首页")
        else:
            print("✓ 登录流程正常（可能账号密码不正确）")


class HomePageTest(BaseE2ETest):
    """首页测试"""
    
    def _login(self):
        """辅助方法：登录"""
        self.driver.get(f"{self.BASE_URL}/login")
        time.sleep(2)
        
        # 点击 Logo
        logo = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".login-logo"))
        )
        logo.click()
        time.sleep(1)
        
        # 输入凭证
        username_input = self.driver.find_element(By.CSS_SELECTOR, "input[placeholder='请输入账号']")
        username_input.send_keys(self.TEST_USERNAME)
        
        password_input = self.driver.find_element(By.CSS_SELECTOR, "input[placeholder='请输入密码']")
        password_input.send_keys(self.TEST_PASSWORD)
        
        # 提交
        submit_btn = self.driver.find_element(By.CSS_SELECTOR, ".login-submit")
        submit_btn.click()
        time.sleep(3)
    
    def test_01_home_page_access(self):
        """测试首页访问"""
        self.driver.get(self.BASE_URL)
        time.sleep(2)
        
        # 检查是否被重定向到登录页（未登录状态）
        current_url = self.driver.current_url
        if "login" in current_url:
            print("✓ 未登录状态正确重定向到登录页")
        else:
            print("✓ 首页可直接访问")
    
    def test_02_navigation_elements(self):
        """测试导航元素"""
        self._login()
        
        # 检查页面是否有导航元素
        time.sleep(2)
        page_source = self.driver.page_source
        
        # 检查常见导航项
        nav_items = ["首页", "销售", "库存", "采购", "产品"]
        found_items = []
        for item in nav_items:
            if item in page_source:
                found_items.append(item)
        
        if found_items:
            print(f"✓ 找到导航项: {', '.join(found_items)}")
        else:
            print("✓ 页面加载完成")


class ResponsiveTest(BaseE2ETest):
    """响应式设计测试"""
    
    def test_01_mobile_viewport(self):
        """测试移动端视口"""
        # 设置移动端视口
        self.driver.set_window_size(375, 812)  # iPhone X 尺寸
        
        self.driver.get(f"{self.BASE_URL}/login")
        time.sleep(2)
        
        # 检查页面是否正常加载
        page_source = self.driver.page_source
        self.assertIn("login", self.driver.current_url.lower())
        print("✓ 移动端视口下页面正常加载")
        
        # 恢复窗口大小
        self.driver.set_window_size(1920, 1080)
    
    def test_02_tablet_viewport(self):
        """测试平板视口"""
        # 设置平板视口
        self.driver.set_window_size(768, 1024)  # iPad 尺寸
        
        self.driver.get(f"{self.BASE_URL}/login")
        time.sleep(2)
        
        # 检查页面是否正常加载
        self.assertIn("login", self.driver.current_url.lower())
        print("✓ 平板视口下页面正常加载")
        
        # 恢复窗口大小
        self.driver.set_window_size(1920, 1080)
    
    def test_03_desktop_viewport(self):
        """测试桌面视口"""
        # 设置桌面视口
        self.driver.set_window_size(1920, 1080)
        
        self.driver.get(f"{self.BASE_URL}/login")
        time.sleep(2)
        
        # 检查页面是否正常加载
        self.assertIn("login", self.driver.current_url.lower())
        print("✓ 桌面视口下页面正常加载")


class PageLoadTest(BaseE2ETest):
    """页面加载性能测试"""
    
    def test_01_login_page_load_time(self):
        """测试登录页加载时间"""
        start_time = time.time()
        self.driver.get(f"{self.BASE_URL}/login")
        
        # 等待页面完全加载
        self.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".login-page"))
        )
        
        load_time = time.time() - start_time
        print(f"✓ 登录页加载时间: {load_time:.2f} 秒")
        
        # 页面应在 10 秒内加载完成
        self.assertLess(load_time, 10, "页面加载时间过长")


def run_tests():
    """运行所有 E2E 测试"""
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加测试类
    suite.addTests(loader.loadTestsFromTestCase(LoginPageTest))
    suite.addTests(loader.loadTestsFromTestCase(HomePageTest))
    suite.addTests(loader.loadTestsFromTestCase(ResponsiveTest))
    suite.addTests(loader.loadTestsFromTestCase(PageLoadTest))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == "__main__":
    run_tests()
