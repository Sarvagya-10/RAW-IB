import json
import time
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from dotenv import load_dotenv
load_dotenv()

REG_NUMBER = os.getenv("registration_number")
PASSWORD = os.getenv("ums_password")

LOGIN_URL = "https://ums.lpu.in/lpuums/loginnew.aspx"
DASHBOARD_URL_KEYWORD = "StudentDashboard.aspx"
JSON_FILE_NAME = "D:/RAWIB/info/ums_messages.json"




def get_todays_date_str():
    """
    Returns today's date in the format used by UMS: 'Dec 09, 2025'
    """
    return datetime.now().strftime("%b %d, %Y")

def main():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 20)

    try:
        print(f"Opening {LOGIN_URL}...")
        driver.get(LOGIN_URL)

        user_input = wait.until(EC.presence_of_element_located((By.NAME, "txtU")))
        user_input.clear()
        user_input.send_keys(REG_NUMBER)

        driver.find_element(By.TAG_NAME, "body").click()
        time.sleep(2) 

        pass_input = wait.until(EC.element_to_be_clickable((By.ID, "TxtpwdAutoId_8767")))
        pass_input.clear()
        pass_input.send_keys(PASSWORD)

        print("\n" + "="*60)
        print("ACTION REQUIRED: Enter CAPTCHA and login manually.")
        print("Script will resume once Dashboard loads...")
        print("="*60 + "\n")

        WebDriverWait(driver, 300).until(EC.url_contains(DASHBOARD_URL_KEYWORD))
        print("Dashboard detected! Waiting 5 seconds for messages to load fully...")
        time.sleep(5) 

        print("Scraping 'My Messages'...")
        
        message_elements = driver.find_elements(By.CSS_SELECTOR, "#MyMessage .mycoursesdiv")
        
        todays_messages = []
        target_date_str = get_todays_date_str()
        print(f"Looking for messages containing date: '{target_date_str}'")
        print(f"Total message blocks found: {len(message_elements)}")

        for msg_el in message_elements:
            try:
                header_text = msg_el.find_element(By.CLASS_NAME, "font-weight-medium").get_attribute("innerText").strip()
                body_text = msg_el.find_element(By.CLASS_NAME, "text-muted").get_attribute("innerText").strip()

                header_raw = header_text.lower()

                today_str = get_todays_date_str().lower()
                alt_today = datetime.now().strftime("%b %d %Y").lower()  # no comma version

                if ("today" in header_raw) or (today_str in header_raw) or (alt_today in header_raw):
                    clean_subject = header_text.split(" - By")[0] 
                    print(f"[FOUND] {clean_subject}")
                    
                    todays_messages.append({
                        "full_header": header_text,
                        "subject": clean_subject,
                        "body": body_text,
                        "scraped_at": datetime.now().isoformat()
                    })
            except Exception as e:
                continue

        if todays_messages:
            with open(JSON_FILE_NAME, 'w', encoding='utf-8') as f:
                json.dump(todays_messages, f, indent=4, ensure_ascii=False)
            print(f"\nSUCCESS: Saved {len(todays_messages)} messages to {JSON_FILE_NAME}")
        else:
            print(f"\nWARNING: No messages found matching date '{target_date_str}'.")

    except Exception as e:
        print(f"An error occurred: {e}")
    
    finally:
        print("Closing browser...")
        driver.quit()

if __name__ == "__main__":
    main()
