"""
Zomato Settlement Report Email Downloader
This script uses Selenium to login to Gmail and download all attachments 
containing "Zomato_Settlement_Report_" from emails.
"""

import os
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from datetime import datetime


class ZomatoEmailDownloader:
    def __init__(self, config_file='config.json'):
        """Initialize the downloader with configuration"""
        self.config = self.load_config(config_file)
        self.driver = None
        self.download_folder = self.config.get('download_folder', 'downloads')
        self.debug_port = self.config.get('debug_port', 9222)
        
        # Create download folder if it doesn't exist
        if not os.path.exists(self.download_folder):
            os.makedirs(self.download_folder)
    
    def load_config(self, config_file):
        """Load configuration from JSON file"""
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        else:
            print(f"Warning: {config_file} not found. Using default configuration.")
            return {}
    
    def setup_driver(self):
        """Connect to existing Chrome browser using remote debugging"""
        chrome_options = webdriver.ChromeOptions()
        
        # Connect to existing Chrome instance
        chrome_options.add_experimental_option("debuggerAddress", f"127.0.0.1:{self.debug_port}")
        
        print(f"Connecting to existing Chrome browser on port {self.debug_port}...")
        self.driver = webdriver.Chrome(options=chrome_options)
        print("Successfully connected to existing browser!")
        
        # Set download preferences via Chrome DevTools Protocol
        download_path = os.path.abspath(self.download_folder)
        print(f"Setting download directory to: {download_path}")
        
        self.driver.execute_cdp_cmd("Page.setDownloadBehavior", {
            "behavior": "allow",
            "downloadPath": download_path
        })
    
    def navigate_to_gmail(self):
        """Navigate to Gmail if not already there"""
        current_url = self.driver.current_url
        
        if "mail.google.com" not in current_url:
            print("Navigating to Gmail...")
            self.driver.get("https://mail.google.com")
            time.sleep(3)
        else:
            print("Already on Gmail!")
        
        # Wait for inbox to be available
        try:
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[aria-label='Search mail']"))
            )
            print("Gmail is ready!")
        except TimeoutException:
            print("Please make sure you're logged into Gmail in the browser.")
            raise
    
    def search_emails(self, search_query="Zomato_Settlement_Report_"):
        """Search for emails containing specific text"""
        print(f"Searching for emails with: {search_query}")
        
        try:
            # First ensure we're on Gmail main page and it's loaded
            print("Ensuring Gmail is fully loaded...")
            self.driver.get("https://mail.google.com/mail/u/0/#inbox")
            time.sleep(2)
            
            # Wait for Gmail to be fully interactive
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[aria-label='Search mail']"))
            )
            print("Gmail interface is ready")
            
            # Now perform search using the search box (more reliable than URL)
            print("Locating search box...")
            search_box = WebDriverWait(self.driver, 8).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "input[aria-label='Search mail']"))
            )
            
            # Click on search box
            search_box.click()
            time.sleep(0.3)
            
            # Clear any existing content
            search_box.clear()
            time.sleep(0.3)
            
            # Type the search query
            search_text = f"has:attachment {search_query}"
            print(f"Typing search query: {search_text}")
            search_box.send_keys(search_text)
            time.sleep(0.5)
            
            # Press Enter to search
            print("Executing search...")
            search_box.send_keys(Keys.RETURN)
            
            # Wait for search results page to load
            print("Waiting for search results...")
            time.sleep(3)
            
            # Verify we're on search page
            for attempt in range(3):
                current_url = self.driver.current_url
                if "#search" in current_url:
                    print("Successfully on search results page!")
                    break
                else:
                    print(f"Attempt {attempt + 1}: Still not on search page, waiting...")
                    time.sleep(2)
            
            # Final check
            if "#search" not in self.driver.current_url:
                print("\nAutomatic search failed. Please manually search:")
                print(f"1. Click on the search box in Gmail")
                print(f"2. Type: has:attachment {search_query}")
                print(f"3. Press Enter")
                print(f"4. Wait for results to load")
                print(f"\nPress Enter here when you see the search results...")
                input()
            
            print("Search completed. Processing results...")
            
        except Exception as e:
            print(f"Error during search: {e}")
            print("\nPlease manually search in Gmail:")
            print(f"Type: has:attachment {search_query}")
            print("Press Enter here when ready...")
            input()
            raise
    
    def download_attachments_from_emails(self):
        """Navigate through emails and download Zomato Settlement Report attachments"""
        print("Starting to download attachments...")
        downloaded_count = 0
        
        try:
            # Verify we're on search results
            current_url = self.driver.current_url
            print(f"Current page: {current_url}")
            
            if "#search" not in current_url:
                print("\nWARNING: Not on search results page!")
                print("Please manually search for: has:attachment Zomato_Settlement_Report_")
                print("Press Enter when you can see the search results...")
                input()
            
            # Wait for email list to load
            time.sleep(2)
            
            # Try multiple selectors for email rows
            email_selectors = ["tr.zA", "tr[role='row']", "div[role='main'] tr", ".ae4.zt"]
            emails = []
            
            for selector in email_selectors:
                try:
                    emails = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if len(emails) > 0:
                        print(f"Found {len(emails)} emails using selector: {selector}")
                        break
                except:
                    continue
            
            if len(emails) == 0:
                print("No emails found with the specified criteria.")
                print("Trying alternative method...")
                
                # Alternative: Look for any clickable email element
                emails = self.driver.find_elements(By.CSS_SELECTOR, "[data-legacy-message-id]")
                
            total_emails = len(emails)
            print(f"Total emails to process: {total_emails}")
            
            if total_emails == 0:
                print("No emails found. Make sure you're viewing the search results.")
                return 0
            
            # Process each email
            for i in range(min(total_emails, 50)):  # Limit to first 50 emails for safety
                try:
                    # Re-fetch emails list to avoid stale element reference
                    time.sleep(0.5)
                    emails = self.driver.find_elements(By.CSS_SELECTOR, "tr.zA, tr[role='row'], [data-legacy-message-id]")
                    
                    if i >= len(emails):
                        break
                    
                    email = emails[i]
                    print(f"\nProcessing email {i+1}/{min(total_emails, 50)}...")
                    
                    # Scroll element into view
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", email)
                    time.sleep(0.3)
                    
                    # Click using JavaScript if normal click fails
                    try:
                        email.click()
                    except:
                        self.driver.execute_script("arguments[0].click();", email)
                    
                    time.sleep(1.5)
                    
                    # Look for attachments with various methods
                    downloaded_in_email = False
                    
                    # Method 1: Look for direct download links/buttons
                    try:
                        # Look for download buttons specifically (not just attachment cards)
                        download_buttons = self.driver.find_elements(By.CSS_SELECTOR, 
                            "[data-tooltip='Download'], [aria-label='Download'], [data-tooltip-delay='800'][role='button']")
                        
                        for btn in download_buttons:
                            try:
                                # Check if this is associated with a Zomato file
                                parent_text = btn.find_element(By.XPATH, "./ancestor::div[contains(@class, 'aQH')]").text
                                if "Zomato" in parent_text or "Settlement" in parent_text:
                                    print(f"  Downloading: {parent_text[:60]}")
                                    
                                    # Click the download button
                                    try:
                                        btn.click()
                                    except:
                                        self.driver.execute_script("arguments[0].click();", btn)
                                    
                                    print(f"  Waiting for download to complete...")
                                    time.sleep(3)
                                    downloaded_count += 1
                                    downloaded_in_email = True
                            except:
                                continue
                                
                    except Exception as e:
                        print(f"  Error finding download buttons: {e}")
                    
                    # Method 2: Look for attachment area and find download span/div
                    if not downloaded_in_email:
                        try:
                            # Find attachment cards that contain Zomato
                            attachment_areas = self.driver.find_elements(By.CSS_SELECTOR, ".aQH, [role='list'] [role='listitem']")
                            
                            for area in attachment_areas:
                                area_text = area.text
                                if "Zomato_Settlement_Report_" in area_text:
                                    print(f"  Found Zomato attachment: {area_text[:60]}")
                                    
                                    # Look for download icon/button within this area
                                    try:
                                        # Try multiple selectors for download button
                                        download_selectors = [
                                            ".aZi",  # Download span in Gmail
                                            "[data-tooltip='Download']",
                                            "[aria-label='Download']",
                                            "span[role='link'][data-tooltip-delay]"
                                        ]
                                        
                                        download_found = False
                                        for selector in download_selectors:
                                            try:
                                                download_btn = area.find_element(By.CSS_SELECTOR, selector)
                                                print(f"  Clicking download button...")
                                                
                                                # Scroll into view and click
                                                self.driver.execute_script("arguments[0].scrollIntoView(true);", download_btn)
                                                time.sleep(0.2)
                                                
                                                try:
                                                    download_btn.click()
                                                except:
                                                    self.driver.execute_script("arguments[0].click();", download_btn)
                                                
                                                print(f"  Waiting for download to complete...")
                                                time.sleep(3)
                                                downloaded_count += 1
                                                downloaded_in_email = True
                                                download_found = True
                                                break
                                            except:
                                                continue
                                        
                                        if not download_found:
                                            # Last resort: click on the attachment name itself
                                            print(f"  Trying to click attachment name...")
                                            self.driver.execute_script("arguments[0].click();", area)
                                            time.sleep(1)
                                            
                                    except Exception as e:
                                        print(f"  Could not find download button: {e}")
                                        
                        except Exception as e:
                            print(f"  Error in attachment area search: {e}")
                    
                    # Method 3: Use keyboard shortcut (Gmail download shortcut doesn't exist, skip)
                    
                    if not downloaded_in_email:
                        print("  No downloads triggered for this email")
                    
                    # Go back to search results
                    try:
                        # Try multiple methods to go back
                        back_buttons = self.driver.find_elements(By.CSS_SELECTOR, "[aria-label*='Back'], [data-tooltip*='Back'], .lS")
                        if back_buttons:
                            back_buttons[0].click()
                        else:
                            # Use browser back
                            self.driver.back()
                        
                        time.sleep(1)
                    except Exception as e:
                        print(f"  Error going back: {e}")
                        self.driver.back()
                        time.sleep(1)
                    
                except Exception as e:
                    print(f"  Error processing email {i+1}: {e}")
                    # Try to go back to search results
                    try:
                        self.driver.back()
                        time.sleep(0.5)
                    except:
                        pass
            
            print(f"\nDownload complete! Total attachments downloaded: {downloaded_count}")
            
            # Give time for downloads to complete
            if downloaded_count > 0:
                print(f"\nWaiting for all downloads to finish...")
                print(f"Total download clicks: {downloaded_count}")
                time.sleep(10)
                
                # Check if files exist
                files_in_folder = os.listdir(self.download_folder) if os.path.exists(self.download_folder) else []
                actual_files = [f for f in files_in_folder if os.path.isfile(os.path.join(self.download_folder, f))]
                
                print(f"Files found in download folder: {len(actual_files)}")
                
                if len(actual_files) == 0:
                    print("\nWARNING: No files found in download folder!")
                    print("Files may have been downloaded to Chrome's default download location.")
                    print("Check your Chrome downloads (Ctrl+J) or default Downloads folder.")
                
            return downloaded_count
            
        except Exception as e:
            print(f"Error during attachment download: {e}")
            return downloaded_count
    
    def run(self):
        """Main execution method"""
        try:
            print("=" * 60)
            print("Zomato Settlement Report Email Downloader")
            print("=" * 60)
            print("\nNote: Make sure Chrome is running with remote debugging enabled.")
            print("If not, close Chrome and run:")
            print(f"chrome.exe --remote-debugging-port={self.debug_port}\n")
            
            self.setup_driver()
            self.navigate_to_gmail()
            self.search_emails("Zomato_Settlement_Report_")
            count = self.download_attachments_from_emails()
            
            print("\n" + "=" * 60)
            print(f"Process completed successfully!")
            print(f"Downloaded {count} attachment(s) to: {os.path.abspath(self.download_folder)}")
            print("=" * 60)
            
            print("\nBrowser session will remain open.")
            
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            print("Please check your configuration and try again.")
            print("\nMake sure Chrome is running with remote debugging:")
            print(f"chrome.exe --remote-debugging-port={self.debug_port}")


if __name__ == "__main__":
    downloader = ZomatoEmailDownloader()
    downloader.run()
