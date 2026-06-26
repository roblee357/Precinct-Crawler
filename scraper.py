import requests
from bs4 import BeautifulSoup
import re
import csv

BASE_URL = "https://www.enr-scvotes.org/SC/Greenville/126317/web.345435/#/detail/0014"

def fetch_page(url):
    """Fetch the webpage content"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching page: {e}")
        return None

def parse_precinct_data(html):
    """Parse precinct voting data from HTML"""
    soup = BeautifulSoup(html, 'html.parser')
    results = []
    
    # Find all precinct headings (format appears to be "GREENVILLE xx")
    precinct_headings = soup.find_all(text=re.compile(r'GREENVILLE \d+'))
    
    for heading in precinct_headings:
        precinct_name = heading.strip()
        parent_div = heading.find_parent('div')
        
        if not parent_div:
            continue
            
        votes = {}
        
        # Extract candidate votes - looking for patterns like "75 (23.15%)"
        candidates = ['David Atchley', 'Robert E Lee', 'William Timmons']
        
        # Find all percentage patterns following candidate names
        for candidate in candidates:
            candidate_pattern = re.compile(rf'{re.escape(candidate)}.*?(\d+) \((\d+\.\d+%)\)')
            match = candidate_pattern.search(str(parent_div))
            if match:
                votes[candidate] = {
                    'votes': int(match.group(1)),
                    'percentage': match.group(2)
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
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['precinct', 'candidate', 'votes', 'percentage'])
        writer.writeheader()
        
        for precinct in data:
            for candidate, vote_data in precinct['votes'].items():
                writer.writerow({
                    'precinct': precinct['precinct'],
                    'candidate': candidate,
                    'votes': vote_data['votes'],
                    'percentage': vote_data['percentage']
                })

def main():
    html = fetch_page(BASE_URL)
    if html:
        data = parse_precinct_data(html)
        save_to_csv(data, 'precinct_results.csv')
        print(f"Saved data for {len(data)} precincts")

if __name__ == "__main__":
    main()
