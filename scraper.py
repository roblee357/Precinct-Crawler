from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import re
import csv
import os

BASE_URL = "https://www.enr-scvotes.org/SC/Greenville/126317/web.345435/#/detail/0014?v=375567%2F&voteType=ALL&precinct=ALL&party=ALL"

def fetch_page(url):
    """Fetch the webpage content using Selenium"""
    options = webdriver.ChromeOptions()
    
    # Set Chrome binary location explicitly
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if os.path.exists(chrome_path):
        options.binary_location = chrome_path
    
    options.add_argument('--headless')  # Run in headless mode
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
    
    try:
        # Explicitly specify ChromeDriver path for 64-bit Windows
        chrome_version = ChromeDriverManager().install()
        print(f"Using ChromeDriver version: {chrome_version}")
        
        # Configure ChromeDriver service
        service = Service(executable_path=chrome_version)
        
        # Specify ChromeDriver options
        driver = webdriver.Chrome(
            service=service,
            options=options
        )
        driver.get(url)
        time.sleep(5)  # Wait for JavaScript to load
        html = driver.page_source
        driver.quit()
        return html
    except Exception as e:
        print(f"Error fetching page: {e}")
        print("Please ensure:")
        print("1. Google Chrome is installed")
        print("2. Chrome version matches ChromeDriver version")
        print("3. You're using 64-bit Chrome on a 64-bit system")
        return None

def parse_precinct_data(html):
    """Parse precinct voting data from HTML"""
    soup = BeautifulSoup(html, 'html.parser')
    results = []
    
    # Find all precinct sections
    precinct_sections = soup.find_all('div', {'class': 'precinct-section'})
    
    for section in precinct_sections:
        # Extract precinct name
        precinct_name = section.find('h3').get_text(strip=True)
        if not precinct_name.startswith('GREENVILLE'):
            continue
            
        # Find all candidate rows
        candidate_rows = section.find_all('tr', {'class': 'candidate-row'})
        
        votes = {}
        for row in candidate_rows:
            # Extract candidate name and votes
            name = row.find('td', {'class': 'candidate-name'}).get_text(strip=True)
            vote_text = row.find('td', {'class': 'votes'}).get_text(strip=True)
            
            # Clean and parse the numbers
            vote_count = int(re.sub(r'[^\d]', '', vote_text.split()[0]))
            percentage = float(re.search(r'(\d+\.\d+)%', vote_text).group(1))
            
            votes[name] = {
                'votes': vote_count,
                'percentage': percentage
            }
        
        if votes:
            results.append({
                'precinct': precinct_name,
                'votes': votes,
                'total_votes': sum(v['votes'] for v in votes.values())
            })
    
    return results

def save_to_csv(data, filename):
    """Save scraped data to CSV"""
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'precinct', 
            'candidate', 
            'votes', 
            'percentage',
            'total_votes'
        ])
        writer.writeheader()
        
        for precinct in data:
            for candidate, vote_data in precinct['votes'].items():
                writer.writerow({
                    'precinct': precinct['precinct'],
                    'candidate': candidate,
                    'votes': vote_data['votes'],
                    'percentage': f"{vote_data['percentage']}%",
                    'total_votes': precinct['total_votes']
                })

def check_chrome_installation():
    """Check if Chrome is properly installed"""
    try:
        # Try to get Chrome binary location
        options = webdriver.ChromeOptions()
        
        # Common Chrome installation paths on Windows
        chrome_paths = [
            os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe")
        ]
        
        # Check if Chrome exists in any of the common locations
        for path in chrome_paths:
            if os.path.exists(path):
                print(f"Chrome found at: {path}")
                return True
                
        print("Chrome not found in default locations. Please install Google Chrome.")
        return False
    except Exception as e:
        print(f"Chrome detection failed: {str(e)}")
        print("Requirements:")
        print("1. Install Chrome from https://www.google.com/chrome/")
        print("2. Ensure Chrome.exe is in your PATH environment variable")
        print("3. Make sure you're using 64-bit Chrome on 64-bit Windows")
        return False

def main():
    if not check_chrome_installation():
        return
    
    html = fetch_page(BASE_URL)
    if html:
        data = parse_precinct_data(html)
        save_to_csv(data, 'precinct_results.csv')
        print(f"Saved data for {len(data)} precincts")

if __name__ == "__main__":
    main()
