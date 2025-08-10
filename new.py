import time
import json
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import undetected_chromedriver as uc  # pip install undetected-chromedriver
from fake_useragent import UserAgent  # pip install fake-useragent

class StealthLeetCodeAutomation:
    def __init__(self):
        self.driver = None
        
    def create_stealth_driver(self):
        """Create an undetectable Chrome driver"""
        print("🕵️ Creating stealth browser...")
        
        try:
            # Method 1: Use undetected-chromedriver (most effective)
            options = uc.ChromeOptions()
            
            # Minimal flags to avoid detection
            options.add_argument("--no-first-run")
            options.add_argument("--no-service-autorun") 
            options.add_argument("--password-store=basic")
            options.add_argument("--use-mock-keychain")
            
            # Don't use headless - it's easily detected
            # options.add_argument("--headless")  # AVOID THIS
            
            # Create undetected Chrome instance
            self.driver = uc.Chrome(options=options, version_main=None)
            
            # Set realistic viewport
            self.driver.set_window_size(1366, 768)
            
            # Add human-like delays
            self.driver.implicitly_wait(10)
            
            print("✅ Stealth browser created")
            return True
            
        except Exception as e:
            print(f"❌ Failed to create stealth driver: {e}")
            return self.create_fallback_driver()
    
    def create_fallback_driver(self):
        """Fallback method with maximum stealth settings"""
        print("🔄 Trying fallback stealth method...")
        
        options = webdriver.ChromeOptions()
        
        # Anti-detection flags
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Human-like browser settings
        ua = UserAgent()
        options.add_argument(f"--user-agent={ua.random}")
        
        # Disable automation indicators
        options.add_argument("--disable-web-security")
        options.add_argument("--allow-running-insecure-content")
        options.add_argument("--disable-extensions")
        
        # Performance settings (less suspicious)
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        try:
            self.driver = webdriver.Chrome(options=options)
            
            # Execute stealth scripts
            self.driver.execute_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
                
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en'],
                });
                
                window.chrome = {
                    runtime: {},
                };
                
                Object.defineProperty(navigator, 'permissions', {
                    get: () => ({
                        query: () => Promise.resolve({state: 'granted'}),
                    }),
                });
            """)
            
            print("✅ Fallback stealth browser created")
            return True
            
        except Exception as e:
            print(f"❌ Fallback method failed: {e}")
            return False
    
    def clear_browser_data(self):
        """Clear all browser data that might trigger CAPTCHAs"""
        print("🧹 Clearing browser data...")
        
        try:
            # Clear cookies, cache, etc.
            self.driver.delete_all_cookies()
            
            # Clear local storage
            self.driver.execute_script("localStorage.clear();")
            self.driver.execute_script("sessionStorage.clear();")
            
            # Clear browser cache via DevTools (if available)
            try:
                self.driver.execute_cdp_cmd('Network.clearBrowserCache', {})
                self.driver.execute_cdp_cmd('Network.clearBrowserCookies', {})
                print("✅ Browser data cleared via CDP")
            except:
                print("⚠️ CDP clear failed, using basic clear")
            
            print("✅ Browser data cleared")
            
        except Exception as e:
            print(f"⚠️ Error clearing browser data: {e}")
    
    def human_like_navigation(self, url, delay_range=(3, 7)):
        """Navigate like a human with realistic delays"""
        print(f"👤 Human-like navigation to: {url}")
        
        try:
            # Random delay before navigation
            time.sleep(random.uniform(*delay_range))
            
            self.driver.get(url)
            
            # Wait for page load with human-like delay
            time.sleep(random.uniform(4, 8))
            
            # Simulate human scrolling
            self.driver.execute_script("""
                window.scrollTo({
                    top: Math.floor(Math.random() * 300),
                    behavior: 'smooth'
                });
            """)
            
            time.sleep(random.uniform(2, 4))
            
            print("✅ Human-like navigation completed")
            return True
            
        except Exception as e:
            print(f"❌ Navigation failed: {e}")
            return False
    
    def manual_login_helper(self):
        """Helper for manual login without triggering CAPTCHAs"""
        print("🔑 Starting manual login helper...")
        
        if not self.human_like_navigation("https://leetcode.com/"):
            return False
        
        try:
            # Find and click login button
            login_selectors = [
                "a[href='/accounts/login/']",
                "//a[contains(text(), 'Sign In')]",
                ".btn-login"
            ]
            
            login_btn = None
            for selector in login_selectors:
                try:
                    if selector.startswith("//"):
                        login_btn = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                    else:
                        login_btn = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                    break
                except:
                    continue
            
            if login_btn:
                # Human-like click
                self.driver.execute_script("""
                    arguments[0].scrollIntoView({
                        behavior: 'smooth',
                        block: 'center'
                    });
                """, login_btn)
                
                time.sleep(random.uniform(1, 3))
                login_btn.click()
                
                print("✅ Login page opened")
                print("👤 Please complete login manually...")
                print("⚠️ DO NOT use automation tools in other tabs")
                print("⚠️ Complete login in the same browser window")
                
                # Wait for user to complete login
                input("Press Enter after you've successfully logged in...")
                
                return True
            else:
                print("❌ Could not find login button")
                return False
                
        except Exception as e:
            print(f"❌ Login helper failed: {e}")
            return False
    
    def save_authenticated_session(self):
        """Save session after successful manual login"""
        print("💾 Saving authenticated session...")
        
        try:
            # Save cookies
            cookies = self.driver.get_cookies()
            with open("leetcode_cookies.json", "w") as f:
                json.dump(cookies, f, indent=2)
            
            # Save local storage
            local_storage = self.driver.execute_script("""
                let ls = {};
                for (let i = 0; i < localStorage.length; i++) {
                    let key = localStorage.key(i);
                    ls[key] = localStorage.getItem(key);
                }
                return ls;
            """)
            
            with open("leetcode_storage.json", "w") as f:
                json.dump(local_storage, f, indent=2)
            
            print("✅ Session saved successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to save session: {e}")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.driver:
                self.driver.quit()
        except:
            pass

# Additional solutions and tips
class CAPTCHASolutions:
    """
    Alternative solutions for CAPTCHA issues
    """
    
    @staticmethod
    def ip_rotation_setup():
        """Set up IP rotation using proxies"""
        return """
        # Use residential proxies or VPN rotation
        PROXY_LIST = [
            "proxy1:port",
            "proxy2:port", 
            # Add your proxy list here
        ]
        
        options.add_argument(f"--proxy-server={random.choice(PROXY_LIST)}")
        """
    
    @staticmethod
    def manual_session_method():
        """Method to use authenticated browser session"""
        return """
        1. Open a clean Chrome browser (not automated)
        2. Go to leetcode.com and login normally
        3. Export cookies using browser extension
        4. Use those cookies in your script
        5. Never run automation and manual browsing simultaneously
        """
    
    @staticmethod
    def captcha_bypass_services():
        """Information about CAPTCHA solving services"""
        return """
        Consider using CAPTCHA solving services:
        - 2captcha.com
        - AntiCaptcha
        - DeathByCaptcha
        
        These require additional API integration and cost money.
        """

def main():
    """Main function with multiple approaches"""
    automation = StealthLeetCodeAutomation()
    
    print("🚀 LeetCode CAPTCHA Solutions")
    print("=" * 50)
    
    approach = input("""
Choose approach:
1. Stealth automation (recommended)
2. Manual login helper
3. Just show tips
Choice (1-3): """).strip()
    
    try:
        if approach == "1":
            print("\n🕵️ Using stealth automation...")
            if automation.create_stealth_driver():
                automation.clear_browser_data()
                if automation.human_like_navigation("https://leetcode.com/problemset/"):
                    print("✅ Ready for automation")
                    input("Press Enter to continue or Ctrl+C to stop...")
        
        elif approach == "2":
            print("\n👤 Manual login helper...")
            if automation.create_stealth_driver():
                automation.clear_browser_data()
                if automation.manual_login_helper():
                    automation.save_authenticated_session()
                    print("✅ Session saved for future use")
        
        elif approach == "3":
            solutions = CAPTCHASolutions()
            print("\n💡 CAPTCHA Solutions:")
            print("-" * 30)
            print("1. IP Rotation:", solutions.ip_rotation_setup())
            print("\n2. Manual Session:", solutions.manual_session_method())
            print("\n3. CAPTCHA Services:", solutions.captcha_bypass_services())
    
    except KeyboardInterrupt:
        print("\n⏸️ Stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        automation.cleanup()

if __name__ == "__main__":
    import random
    main()