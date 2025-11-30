# Zomato Settlement Report Email Downloader

A Selenium-based Python script to automatically login to Gmail and download all email attachments containing "Zomato_Settlement_Report_" in their filename.

## Features

- Automated Gmail login using Selenium WebDriver
- Search for emails with specific attachments
- Download all Zomato Settlement Report attachments automatically
- Configurable download location
- Progress tracking and error handling

## Prerequisites

1. **Python 3.7 or higher**
2. **Google Chrome browser** (latest version)
3. **ChromeDriver** (will be installed automatically via webdriver-manager)

## Installation

1. **Clone or download this project**

2. **Install required packages:**
   ```powershell
   pip install -r requirements.txt
   ```

## Configuration

1. **Edit `config.json` file (optional):**
   ```json
   {
       "debug_port": 9222,
       "download_folder": "downloads"
   }
   ```
   
   - `debug_port`: Port for Chrome remote debugging (default: 9222)
   - `download_folder`: Where to save downloaded files (default: "downloads")

## Usage

### Method 1: Using the Batch File (Easiest)

1. **Close all Chrome windows**

2. **Double-click `start_chrome_debug.bat`**
   - This opens Chrome with remote debugging enabled
   
3. **Login to Gmail in the opened Chrome window**

4. **Run the script:**
   ```powershell
   python zomato_email_downloader.py
   ```

### Method 2: Manual Chrome Setup

1. **Close all Chrome windows**

2. **Start Chrome with remote debugging:**
   ```powershell
   & "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\selenium-chrome-profile"
   ```
   
   Or if Chrome is in a different location:
   ```powershell
   & "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\selenium-chrome-profile"
   ```

3. **Login to Gmail**

4. **Run the script:**
   ```powershell
   python zomato_email_downloader.py
   ```

### What the Script Does

The script will:
- Connect to your existing Chrome browser (where you're already logged in)
- Navigate to Gmail
- Search for emails with "Zomato_Settlement_Report_" attachments
- Download all matching attachments to the `downloads` folder
- Display progress and completion status
- Keep your browser open when done

## Troubleshooting

### Connection Issues
- **"Unable to connect to Chrome":** Make sure Chrome is running with remote debugging enabled
- **Port already in use:** Change the port in `config.json` and restart Chrome with the new port
- **Can't find Chrome:** Add Chrome to your PATH or use the full path in the batch file

### Gmail Issues
- **Not logged in:** Login to Gmail in the Chrome browser before running the script
- **Session expired:** Re-login to Gmail in the browser

### Download Issues
- Make sure Chrome has permission to download files
- Check that the download folder path is valid
- Verify the attachment names contain "Zomato_Settlement_Report_"

## Customization

### Change Search Criteria
Edit the search query in `zomato_email_downloader.py`:
```python
self.search_emails("Zomato_Settlement_Report_")
```

### Download Folder
Change the `download_folder` in `config.json`:
```json
{
    "download_folder": "C:\\Users\\YourName\\Documents\\ZomatoReports"
}
```

### Headless Mode
To run without opening the browser window, uncomment this line:
```python
# chrome_options.add_argument("--headless")
```

## Security Recommendations

1. **No credentials stored** - You login manually in the browser
2. **Browser session remains secure** - Uses your existing logged-in session
3. **Add `config.json` to `.gitignore` if using version control**

## Limitations

- Currently only supports Gmail
- Requires Chrome browser
- May require manual intervention for captchas or security checks
- Gmail's interface changes may require code updates

## Future Enhancements

- Support for Outlook/other email providers
- Email date range filtering
- Duplicate file detection
- Multi-threaded downloads
- GUI interface
- Scheduling/automation support

## License

This project is provided as-is for personal use.

## Disclaimer

This tool is for personal use only. Make sure to comply with Gmail's Terms of Service and your organization's policies when using automated tools to access email accounts.
