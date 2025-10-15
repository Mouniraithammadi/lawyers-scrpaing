from playwright.sync_api import sync_playwright
import time
import json
from tqdm import tqdm
import os
import random

selectors = {
    'Biography': 'div#bio-content',
    'Address': 'div#masthead-location',
    'Location': 'div#profile-map',
    'License card': 'div.license',
    'License title': 'h4.license-title',
    'License state': 'div.license-detail p.license-state span.state',
    'License acquired date': 'div.license-detail p.license-acquired-date span.date',
    'License status pill': 'span.status-pill',
    'License status': 'p.license-status',
    'Practice Area Cards': 'div.practice-area-detail',
    'Practice Area Title': 'div.practice-area-title strong:first-child',
    'Practice Area Percent': 'div.practice-area-title strong:nth-child(2)',
    'Practice Area Legend': 'div.collapsedElement > p',
    'Practice Area Years Cases': 'p:not([class])',
}

user_agents = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15'
]


target_file = None
def get_profiles():
    available_file = os.listdir("json")
    available_file = [f for f in available_file if "detailed" in f]
    print("write the file ID :")
    i= 0
    for f in available_file:
        print(f"[{i}] {f}")
        i += 1
    file_id = int(input("Enter the file ID: "))
    global target_file
    target_file = available_file[file_id]
    return json.load(open(f"json/{available_file[file_id]}"))
def get_random_headers():
    return {
        'User-Agent': random.choice(user_agents),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }

def scrap_details(page, url):
    page.goto(url, timeout=60000)
    scraped_info = {}

    bio_elem = page.query_selector(selectors['Biography'])
    scraped_info["Biography"] = bio_elem.inner_text().strip() if bio_elem else None

    addr_elem = page.query_selector(selectors['Address'])
    scraped_info["Address"] = addr_elem.inner_text().strip() if addr_elem else None

    location_elem = page.query_selector(selectors['Location'])
    if location_elem:
        data_map = location_elem.get_attribute("data-map")
        if data_map:
            try:
                loc = json.loads(data_map)
                scraped_info["Location"] = loc
            except:
                scraped_info["Location"] = None

    licenses = []
    license_cards = page.query_selector_all(selectors['License card'])
    if license_cards:
        for card in license_cards:
            lic = {}
            title_elem = card.query_selector(selectors['License title'])
            lic['Title'] = title_elem.inner_text().strip() if title_elem else None

            state_elem = card.query_selector(selectors['License state'])
            lic['State'] = state_elem.inner_text().strip() if state_elem else None

            acq_date_elem = card.query_selector(selectors['License acquired date'])
            lic['Acquired Date'] = acq_date_elem.inner_text().strip() if acq_date_elem else None

            status_pill_elem = card.query_selector(selectors['License status pill'])
            lic['Status Pill'] = status_pill_elem.inner_text().strip() if status_pill_elem else None

            status_elem = card.query_selector(selectors['License status'])
            lic['Status Note'] = status_elem.inner_text().strip() if status_elem else None

            licenses.append(lic)
    scraped_info["Licenses"] = licenses

    practice_areas = []
    practice_cards = page.query_selector_all(selectors['Practice Area Cards'])
    if practice_cards:
        for pc in practice_cards:
            pa = {}
            title_elem = pc.query_selector(selectors['Practice Area Title'])
            pa['Title'] = title_elem.inner_text().strip() if title_elem else None

            percent_elem = pc.query_selector(selectors['Practice Area Percent'])
            pa['Percent'] = percent_elem.inner_text().strip() if percent_elem else None

            legend_elem = pc.query_selector(selectors['Practice Area Legend'])
            pa['Legend'] = legend_elem.inner_text().strip() if legend_elem else None

            years_cases_elem = pc.query_selector(selectors['Practice Area Years Cases'])
            pa['YearsCases'] = years_cases_elem.inner_text().strip() if years_cases_elem else None

            practice_areas.append(pa)
    scraped_info["Practice Areas"] = practice_areas
    return scraped_info

def get_profile_details(profiles):
    
    batch_size = 50
    # Filter out all profiles that already have 'details' and non-None 'Location'
    profiles_to_scrape = [p for p in profiles if "details" not in p or "Location" not in p["details"] or p["details"]["Location"] is None]
    profiles_detailed = [p for p in profiles if "details" in p and "Location" in p["details"] and p["details"]["Location"] is not None]
    total_profiles = len(profiles_to_scrape)
    
    for batch_start in range(0, total_profiles, batch_size):
        batch_end = min(batch_start + batch_size, total_profiles)
        batch_profiles = profiles[batch_start:batch_end]
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_extra_http_headers(get_random_headers())
            
            for profile in tqdm(batch_profiles, desc=f"Processing batch {batch_start//batch_size + 1}"):
                if "details" not in profile or "Location" not in profile["details"] or profile["details"]["Location"] is None:
                    try:
                        page.set_extra_http_headers(get_random_headers())
                        profile["details"] = scrap_details(page, profile['Link'])
                        if "Location" in profile["details"] and profile["details"]["Location"] is not None:
                            profiles_detailed.append(profile)
                        else:
                            print(f"stopping at {profile['Link']}")
                            break
                    except Exception as e:
                        continue
            
            browser.close()
            
            # Explanation for line 158:
            # The condition "if batch_end < total_profiles:" checks whether there are more profiles left to process after the current batch.
            # If true, it means this is not the last batch and the script should pause for 5 seconds (time.sleep(5))
            # before starting the next batch. This pause helps avoid overloading the server or triggering anti-bot mechanisms
            # by making several requests too quickly in succession.
            if batch_end < total_profiles:
                time.sleep(5)
                print(f"sleeping for 5 seconds")
    
            
            json.dump(profiles_detailed, open(f'json/{target_file}', 'w'))

if __name__ == "__main__":
    profiles = get_profiles()
    get_profile_details(profiles)
