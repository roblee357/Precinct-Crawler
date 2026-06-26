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
    
    # Find all tables containing precinct data
    tables = soup.find_all('table')
    
    for table in tables:
        # Look for table rows containing candidate data
        rows = table.find_all('tr')
        if len(rows) < 4:  # Skip small tables that aren't results tables
            continue
            
        # Extract precinct name from first row if present
        first_row = rows[0].text.strip()
        if not first_row.startswith('GREENVILLE'):
            continue
            
        precinct_name = first_row.split('\n')[0].strip()
        votes = {}
        
        # Each candidate has 2 rows - name row and percentage row
        for i in range(1, len(rows)-1, 2):
            candidate_row = rows[i].text.strip()
            perc_row = rows[i+1].text.strip()
            
            # Extract candidate name and votes
            candidate_name = candidate_row.split('\n')[0].strip()
            if candidate_name not in ['David Atchley', 'Robert E Lee', 'William Timmons']:
                continue
                
            # Extract vote count and percentage
            vote_text = candidate_row.split('\n')[-1].strip()
            perc_text = perc_row.strip()
            
            # Clean and parse numbers
            vote_count = int(re.sub(r'[^\d]', '', vote_text.split()[0]))
            percentage = re.search(r'(\d+\.\d+)%', perc_text).group(1)
            
            votes[candidate_name] = {
                'votes': vote_count,
                'percentage': float(percentage)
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

def main():
    html = fetch_page(BASE_URL)
    if html:
        data = parse_precinct_data(html)
        save_to_csv(data, 'precinct_results.csv')
        print(f"Saved data for {len(data)} precincts")

if __name__ == "__main__":
    main()
