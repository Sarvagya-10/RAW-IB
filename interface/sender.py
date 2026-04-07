import time
import json
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import sys
sys.stdout.reconfigure(encoding='utf-8')


COOKIES_FILE = Path(r"D:\RAWIB\IB\whatsapp_cookies.json")
STRATEGY_FILE = Path(r"D:\RAWIB\current_strategy.txt")

TARGET_CHAT = "Rose"   # Replace with the name of your own chat

# -----------------------------------------------------------------
# Load cookies if they exist
# -----------------------------------------------------------------
def load_cookies(driver):
    if COOKIES_FILE.exists():
        with open(COOKIES_FILE, "r") as f:
            cookies = json.load(f)
        for cookie in cookies:
            driver.add_cookie(cookie)
        return True
    return False

# -----------------------------------------------------------------
# Save cookies to avoid scanning QR next time
# -----------------------------------------------------------------
def save_cookies(driver):
    cookies = driver.get_cookies()
    with open(COOKIES_FILE, "w") as f:
        json.dump(cookies, f)

# -----------------------------------------------------------------
# Send a message
# -----------------------------------------------------------------
def send_message(driver, message):
    # Wait for message box
    textarea = WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.XPATH, "(//div[@contenteditable='true'])[last()]"))
    )

    textarea.click()
    time.sleep(0.15)

    # Use WhatsApp's internal paste logic
    driver.execute_script("""
        const text = arguments[1];
        const el = arguments[0];

        const clipboardEvent = new ClipboardEvent('paste', {
            bubbles: true,
            cancelable: true,
            clipboardData: new DataTransfer()
        });

        clipboardEvent.clipboardData.setData('text/plain', text);
        el.dispatchEvent(clipboardEvent);
    """, textarea, message)

    time.sleep(0.3)

    # Locate send button (try all variants)
    send_btn_xpaths = [
        "//span[@data-icon='send']",
        "//span[@data-icon='send-alt']",
        "//span[@data-icon='send-outline']",
        "//span[@data-icon='send-round']",
        "//button[@aria-label='Send']",
        "//button[@data-testid='compose-btn-send']"
    ]

    send_button = None
    for xpath in send_btn_xpaths:
        try:
            send_button = WebDriverWait(driver, 3).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            break
        except:
            continue

    if send_button is None:
        raise Exception("Send button not found — WhatsApp did not detect pasted content!")

    send_button.click()
    time.sleep(0.4)


# -----------------------------------------------------------------
# Load strategy file and split into messages
# -----------------------------------------------------------------
def load_strategy_points():
    if not STRATEGY_FILE.exists():
        raise FileNotFoundError(f"{STRATEGY_FILE} not found")

    text = STRATEGY_FILE.read_text(encoding="utf-8")
    blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
    return blocks

# -----------------------------------------------------------------
# MAIN WORKFLOW
# -----------------------------------------------------------------
def main():
    print("[+] Launching WhatsApp automation...")

    CHROME_PROFILE = r"D:\RAWIB\chrome-profile-whatsapp"

    options = webdriver.ChromeOptions()
    options.add_argument(f"user-data-dir={CHROME_PROFILE}")
    options.add_argument("--profile-directory=Default")
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    driver.get("https://web.whatsapp.com")

    driver.maximize_window()

    time.sleep(60)

    # Try loading cookies
    if load_cookies(driver):
        driver.refresh()
        time.sleep(15)
    else:
        print("[ACTION] Scan the QR code to log in...")
        time.sleep(20)  # give time for login
        save_cookies(driver)

    # Search for your own chat
    print("[+] Searching chat...")
    # WhatsApp Web search bar (updated selector)
    search_box = driver.find_element(
        By.XPATH, "(//div[@contenteditable='true'])[1]"
    )

    search_box.click()
    time.sleep(0.5)
    search_box.send_keys(TARGET_CHAT)
    time.sleep(1)

    chat = driver.find_element(By.XPATH, f"//span[@title='{TARGET_CHAT}']")
    chat.click()
    time.sleep(1)

    # Send messages
    points = load_strategy_points()
    print(f"[+] Sending {len(points)} messages...")

    send_message(driver, "📋 Updated Strategic Briefing:")

    for p in points:
        if len(p) > 3000:
            p = p[:3000] + "\n\n[truncated]"
        print("Sending:", p[:40], "...")
        send_message(driver, p)

    send_message(driver, "All info reported sir! \nOver\n🫡")
    
    print("[✓] All messages sent.")
    time.sleep(2)
    driver.quit()


if __name__ == "__main__":
    main()
