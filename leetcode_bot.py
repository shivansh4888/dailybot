import time
import json
import openai
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import requests
import psutil
import gc
import threading

# Load OpenAI API key from credentials.json
with open("credential.json", "r") as f:
    creds = json.load(f)

# Initialize OpenAI client (new API v1.0+)
client = openai.OpenAI(api_key=creds["openai_api_key"])

class WiFiSafeAutomation:
    def __init__(self):
        self.driver = None
        self.network_monitor_active = False
        self.last_network_check = time.time()
        
    def monitor_system_resources(self):
        """Monitor CPU and memory to prevent system overload"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory_percent = psutil.virtual_memory().percent
            
            print(f"💻 System Resources - CPU: {cpu_percent}%, Memory: {memory_percent}%")
            
            if cpu_percent > 80:
                print("⚠️ High CPU usage detected - pausing operations")
                time.sleep(5)
                return False
                
            if memory_percent > 85:
                print("⚠️ High memory usage detected - running garbage collection")
                gc.collect()
                time.sleep(3)
                return False
                
            return True
        except:
            return True
    
    def gentle_network_check(self):
        """Gentle network connectivity check that won't overwhelm the connection"""
        current_time = time.time()
        
        # Rate limit network checks to every 30 seconds minimum
        if current_time - self.last_network_check < 30:
            return True
        
        try:
            # Use a very lightweight request with short timeout
            response = requests.head("https://leetcode.com", timeout=5, 
                                   headers={'User-Agent': 'Mozilla/5.0'})
            self.last_network_check = current_time
            return response.status_code == 200
        except:
            self.last_network_check = current_time
            return False

    def create_wifi_safe_driver(self):
        """Create Chrome driver with WiFi-safe options"""
        print("🌐 Creating WiFi-safe browser instance...")
        
        options = webdriver.ChromeOptions()
        
        # CRITICAL: Network-friendly options
        options.add_argument("--max_old_space_size=4096")  # Limit memory usage
        options.add_argument("--memory-pressure-off")  # Reduce memory pressure
        options.add_argument("--max-active-webgl-contexts=1")  # Limit WebGL contexts
        options.add_argument("--disable-background-networking")  # Disable background requests
        options.add_argument("--disable-background-timer-throttling")  # Reduce background activity
        options.add_argument("--disable-backgrounding-occluded-windows")
        options.add_argument("--disable-renderer-backgrounding")
        options.add_argument("--disable-features=TranslateUI,BlinkGenPropertyTrees")
        
        # Reduce network requests
        options.add_argument("--disable-sync")  # Disable Chrome sync
        options.add_argument("--disable-default-apps")  # Don't load default apps
        options.add_argument("--disable-extensions")  # Disable extensions
        options.add_argument("--disable-plugins")  # Disable plugins
        options.add_argument("--disable-images")  # Don't load images (saves bandwidth)
        options.add_argument("--disable-javascript-harmony-shipping")
        
        # Performance and stability
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")  # Reduce GPU usage
        options.add_argument("--disable-software-rasterizer")
        options.add_argument("--disable-web-security")
        
        # Network throttling
        options.add_argument("--aggressive-cache-discard")
        options.add_argument("--purge_hint_cache_size=1")  # Reduce cache size
        
        # Reduce concurrent connections
        options.add_argument("--max-connections-per-host=2")  # Limit connections per host
        options.add_argument("--socket-reuse-policy=0")  # Conservative socket reuse
        
        # Anti-automation (less aggressive to avoid triggering defenses)
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument("--disable-blink-features=AutomationControlled")
        
        # Page load strategy
        options.page_load_strategy = 'eager'  # Don't wait for all resources
        
        try:
            self.driver = webdriver.Chrome(options=options)
            
            # Conservative timeouts to prevent hanging
            self.driver.set_page_load_timeout(20)  # Shorter timeout
            self.driver.implicitly_wait(8)  # Reduced wait time
            
            # Limit window size to reduce resource usage
            self.driver.set_window_size(1280, 720)  # Smaller than full screen
            
            # Inject script to reduce resource usage
            self.driver.execute_script("""
                // Disable unnecessary features
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                
                // Reduce network requests
                window.addEventListener('beforeunload', function() {
                    // Cancel any pending requests
                    if (window.fetch) {
                        window.fetch = function() { return Promise.reject('Disabled'); };
                    }
                });
                
                // Limit WebSocket connections
                if (window.WebSocket) {
                    const originalWebSocket = window.WebSocket;
                    window.WebSocket = function() {
                        console.log('WebSocket creation blocked');
                        return null;
                    };
                }
            """)
            
            print("✅ WiFi-safe browser created successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to create browser: {e}")
            return False

    def safe_navigation(self, url, max_retries=2):
        """Navigate with WiFi-safe practices"""
        print(f"🌐 Safely navigating to: {url}")
        
        for attempt in range(max_retries):
            try:
                # Check system resources before navigation
                if not self.monitor_system_resources():
                    print("⚠️ System resources high, waiting...")
                    time.sleep(10)
                
                # Check network before navigation
                if not self.gentle_network_check():
                    print("⚠️ Network connectivity issue detected")
                    time.sleep(5)
                    continue
                
                # Navigate with conservative approach
                print(f"   Navigation attempt {attempt + 1}...")
                self.driver.get(url)
                
                # Wait conservatively
                time.sleep(8)
                
                # Verify successful navigation
                if self.driver.current_url and "leetcode.com" in self.driver.current_url:
                    print("✅ Navigation successful")
                    return True
                else:
                    print(f"⚠️ Navigation may have failed, current URL: {self.driver.current_url}")
                    
            except WebDriverException as e:
                print(f"⚠️ Navigation attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    print("   Waiting before retry...")
                    time.sleep(15)  # Longer wait between retries
                    
        return False

    def login_with_cookies(self):
        """Login with conservative approach"""
        print("🔑 Loading cookies with WiFi-safe approach...")
        
        # Navigate safely to LeetCode
        if not self.safe_navigation("https://leetcode.com/"):
            raise Exception("Failed to navigate to LeetCode")
        
        try:
            with open("cookies.json", "r") as f:
                cookies = json.load(f)
            
            # Add cookies more conservatively
            successful_cookies = 0
            for i, cookie in enumerate(cookies):
                try:
                    # Small delay between each cookie to avoid overwhelming
                    if i > 0 and i % 5 == 0:  # Pause every 5 cookies
                        time.sleep(1)
                    
                    # Fix sameSite values
                    if "sameSite" in cookie:
                        samesite = cookie["sameSite"].lower() if cookie["sameSite"] else "lax"
                        if samesite == "strict":
                            cookie["sameSite"] = "Strict"
                        elif samesite == "none":
                            cookie["sameSite"] = "None"
                        else:
                            cookie["sameSite"] = "Lax"
                    else:
                        cookie["sameSite"] = "Lax"
                    
                    # Remove problematic keys
                    cookie.pop("storeId", None)
                    cookie.pop("id", None)
                    
                    self.driver.add_cookie(cookie)
                    successful_cookies += 1
                    
                except Exception as e:
                    # Don't print every cookie error to reduce log spam
                    continue
            
            print(f"✅ Loaded {successful_cookies}/{len(cookies)} cookies")
            
            # Gentle refresh
            time.sleep(2)
            self.driver.refresh()
            time.sleep(8)  # Conservative wait after refresh
            
        except FileNotFoundError:
            print("❌ cookies.json not found. Please export cookies from Firefox.")
            raise
        except Exception as e:
            print(f"❌ Error loading cookies: {e}")
            raise

    def fetch_problem(self):
        """Fetch problem with network-safe approach"""
        print("🔍 Navigating to LeetCode problemset...")
        
        problemset_url = "https://leetcode.com/problemset/all/?sorting=RECENTLY_PUBLISHED"
        if not self.safe_navigation(problemset_url):
            raise Exception("Failed to navigate to problemset")
        
        # Wait longer for page to fully load
        print("⏳ Waiting for problemset to load...")
        time.sleep(12)  # Longer wait
        
        # Conservative approach to finding problems
        problem_selectors = [
            'a[href*="/problems/"]',  # Simple CSS selector first
            '//a[contains(@href, "/problems/")]',  # Then XPath
        ]
        
        first_problem = None
        
        for selector in problem_selectors:
            try:
                print(f"   Trying selector: {selector}")
                if selector.startswith('//'):
                    elements = self.driver.find_elements(By.XPATH, selector)
                else:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                
                if elements:
                    # Take the first visible problem
                    for element in elements:
                        if element.is_displayed() and element.get_attribute("href"):
                            first_problem = element
                            break
                    
                    if first_problem:
                        print(f"✅ Found {len(elements)} problems")
                        break
                        
            except Exception as e:
                print(f"   Selector failed: {e}")
                continue
        
        if not first_problem:
            print("❌ Could not find any problem links")
            
            # Debug with minimal resource usage
            try:
                print(f"📋 Page title: {self.driver.title}")
                print(f"📋 Current URL: {self.driver.current_url}")
            except:
                pass
                
            raise Exception("No problem links found")
        
        problem_url = first_problem.get_attribute("href")
        problem_title = first_problem.text.strip()
        
        print(f"🌐 Selected problem: {problem_title}")
        print(f"🌐 Problem URL: {problem_url}")
        
        # Navigate to problem page safely
        if not self.safe_navigation(problem_url):
            raise Exception("Failed to navigate to problem page")
        
        return problem_url

    def get_problem_text(self):
        """Get problem text with conservative approach"""
        print("📄 Extracting problem content...")
        
        # Wait for page to load completely
        time.sleep(8)
        
        # Conservative selectors
        content_selectors = [
            ".content__u3I1",
            "[class*='content']",
            ".question-content"
        ]
        
        content = None
        
        for selector in content_selectors:
            try:
                print(f"   Trying content selector: {selector}")
                element = WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                
                content = element.text.strip()
                if content and len(content) > 50:
                    print(f"✅ Found content: {len(content)} characters")
                    break
                    
            except Exception as e:
                print(f"   Failed: {e}")
                continue
        
        if not content:
            raise Exception("Could not find problem content")
        
        return content

    def get_solution_from_openai(self, prompt):
        """Get solution with network error handling"""
        print("🎯 Getting solution from OpenAI...")
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Check network before API call
                if not self.gentle_network_check():
                    print("⚠️ Network issue detected, waiting...")
                    time.sleep(10)
                    continue
                
                response = client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {
                            "role": "system", 
                            "content": "You are a competitive programming expert. Provide only clean, optimal C++ code without explanations, comments, or markdown. Return only the code that goes inside class Solution."
                        },
                        {
                            "role": "user", 
                            "content": f"Solve this LeetCode problem with clean C++ code:\n\n{prompt}"
                        }
                    ],
                    max_tokens=1500,
                    temperature=0.1,
                    timeout=30  # Add timeout
                )
                
                solution = response.choices[0].message.content.strip()
                
                # Clean solution
                if solution.startswith("```"):
                    lines = solution.split('\n')
                    solution = '\n'.join([line for line in lines if not line.startswith('```')])
                    if solution.startswith(('cpp', 'c++')):
                        solution = '\n'.join(solution.split('\n')[1:])
                
                print("✅ Solution received from OpenAI")
                return solution.strip()
                
            except Exception as e:
                print(f"⚠️ OpenAI attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    print("   Waiting before retry...")
                    time.sleep(5)
        
        raise Exception("Failed to get solution from OpenAI")

    def paste_solution(self, code):
        """Paste solution with minimal resource usage"""
        print("🧠 Pasting code into editor...")
        
        # Switch to C++
        cpp_selectors = [
            "//div[text()='C++']",
            "//button[text()='C++']"
        ]
        
        for selector in cpp_selectors:
            try:
                cpp_tab = WebDriverWait(self.driver, 8).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                cpp_tab.click()
                print("✅ C++ tab clicked")
                time.sleep(3)
                break
            except:
                continue
        
        # Find editor
        editor_selectors = [
            ".monaco-editor textarea",
            ".monaco-editor .view-lines",
            "textarea"
        ]
        
        editor = None
        for selector in editor_selectors:
            try:
                editor = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                break
            except:
                continue
        
        if not editor:
            raise Exception("Could not find code editor")
        
        # Paste code conservatively
        try:
            # Focus and clear
            self.driver.execute_script("arguments[0].focus();", editor)
            time.sleep(1)
            
            # Clear existing content
            ActionChains(self.driver).move_to_element(editor).click().perform()
            time.sleep(0.5)
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys("a").key_up(Keys.CONTROL).perform()
            time.sleep(0.5)
            ActionChains(self.driver).send_keys(Keys.DELETE).perform()
            time.sleep(1)
            
            # Paste code in smaller chunks to avoid network issues
            lines = code.split('\n')
            chunk_size = 3
            
            for i in range(0, len(lines), chunk_size):
                chunk = '\n'.join(lines[i:i+chunk_size])
                if i > 0:
                    chunk = '\n' + chunk
                
                ActionChains(self.driver).send_keys(chunk).perform()
                time.sleep(0.3)  # Small delay between chunks
            
            print("✅ Code pasted successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to paste code: {e}")
            return False

    def submit_solution(self):
        """Submit solution with network safety"""
        print("📤 Preparing safe submission...")
        
        # Check system resources
        if not self.monitor_system_resources():
            print("⚠️ System resources too high, waiting...")
            time.sleep(15)
        
        # Check network connectivity
        if not self.gentle_network_check():
            print("❌ Network connectivity issues detected")
            return False
        
        # Wait for page to be ready
        print("⏳ Waiting for page readiness...")
        time.sleep(12)
        
        # Find submit button conservatively
        submit_selectors = [
            "//button[contains(text(), 'Submit')]",
            "button[data-cy='submit-code-btn']",
            ".bg-green-s button"
        ]
        
        submit_button = None
        for selector in submit_selectors:
            try:
                if selector.startswith("//"):
                    elements = self.driver.find_elements(By.XPATH, selector)
                else:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                
                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        submit_button = element
                        break
                
                if submit_button:
                    break
                    
            except:
                continue
        
        if not submit_button:
            print("❌ Could not find submit button")
            return False
        
        # Submit with final network check
        try:
            print("🚀 Submitting solution...")
            
            # Final network verification
            if not self.gentle_network_check():
                print("❌ Lost network connectivity before submission")
                return False
            
            # Scroll to button
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_button)
            time.sleep(2)
            
            # Click submit
            submit_button.click()
            print("✅ Solution submitted")
            
            # Wait for results with periodic network checks
            print("⏳ Waiting for results...")
            max_wait = 30
            start_time = time.time()
            
            while time.time() - start_time < max_wait:
                time.sleep(5)
                
                # Periodic network check
                if int(time.time() - start_time) % 15 == 0:
                    if not self.gentle_network_check():
                        print("⚠️ Network lost during submission wait")
                        break
                
                # Check for results
                result_texts = ["Accepted", "Wrong Answer", "Time Limit", "Runtime Error"]
                for result in result_texts:
                    try:
                        elements = self.driver.find_elements(By.XPATH, f"//*[contains(text(), '{result}')]")
                        if any(el.is_displayed() for el in elements):
                            print(f"🎯 Result: {result}")
                            return True
                    except:
                        continue
            
            print("⏳ Submission completed (timeout reached)")
            return True
            
        except Exception as e:
            print(f"❌ Submission failed: {e}")
            return False

    def cleanup(self):
        """Clean up resources"""
        print("🧹 Cleaning up resources...")
        try:
            if self.driver:
                self.driver.quit()
            gc.collect()  # Force garbage collection
            print("✅ Cleanup completed")
        except:
            pass

def main():
    automation = WiFiSafeAutomation()
    
    try:
        print("🚀 Starting WiFi-safe LeetCode automation...")
        
        # Create safe driver
        if not automation.create_wifi_safe_driver():
            print("❌ Failed to create browser")
            return
        
        # Check initial system state
        if not automation.monitor_system_resources():
            print("⚠️ System resources high at start")
            time.sleep(10)
        
        # Login
        automation.login_with_cookies()
        
        # Fetch problem
        problem_url = automation.fetch_problem()
        
        # Get problem text
        problem_text = automation.get_problem_text()
        
        print(f"📝 Problem preview:")
        print("-" * 50)
        print(problem_text[:200] + "..." if len(problem_text) > 200 else problem_text)
        print("-" * 50)
        
        # Get solution
        solution = automation.get_solution_from_openai(problem_text)
        
        print("🔍 Generated solution:")
        print("-" * 30)
        print(solution)
        print("-" * 30)
        
        # Paste solution
        if not automation.paste_solution(solution):
            print("❌ Failed to paste solution")
            return
        
        # Confirm submission
        confirmation = input("🤔 Submit solution? (y/N): ")
        if confirmation.lower() in ['y', 'yes']:
            success = automation.submit_solution()
            if success:
                print("✅ Process completed!")
            else:
                print("⚠️ Submission had issues")
        else:
            print("⏸️ Submission cancelled")
        
        # Wait before cleanup
        print("⏳ Waiting before cleanup...")
        time.sleep(8)
        
    except KeyboardInterrupt:
        print("\n⏸️ Process interrupted by user")
    except Exception as e:
        print(f"❌ Error occurred: {e}")
    finally:
        automation.cleanup()

if __name__ == "__main__":
    main()