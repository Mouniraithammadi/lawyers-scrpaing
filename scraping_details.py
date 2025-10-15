# import the same library as the other scraping files
from playwright.sync_api import sync_playwright
import time
import csv
import json
from tqdm import tqdm
import os
import uuid

# main objectig is  get more details,  Biography and Practice Areas, Licenses, lat/long cooredinate, no need for review , and add the new details to the prifle and save it 

profile_dir = "findlaw"
selectors = {
   
    'Biography': 'div#bio-content',
    'Address': 'div#masthead-location',
    'Location': 'div#profile-map',  # attr data-map
    'Licenses cards': 'div#license-content.license',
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
target_file = None
def get_profiles():
    available_file = os.listdir("json")
    print("write the file ID :")
    i= 0
    for f in available_file:
        print(f"[{i}] {f}")
        i += 1
    file_id = int(input("Enter the file ID: "))
    global target_file
    target_file = available_file[file_id]
    return json.load(open(f"json/{available_file[file_id]}"))
    
def scrap_details(page, url):

    page.goto(url , timeout=60000 )
    # time.sleep(4)
    # save screen shot in screen_shots dir use random id
    random_id = str(uuid.uuid4())
    # page.screenshot(path=f"screen_shots/{random_id}.png")

    scraped_info = {}

    # Scrape the Biography
    bio_elem = page.query_selector(selectors['Biography'])
    biography = bio_elem.inner_text().strip() if bio_elem else None
    scraped_info["Biography"] = biography

    # Scrape the Address
    addr_elem = page.query_selector(selectors['Address'])
    address = addr_elem.inner_text().strip() if addr_elem else None
    scraped_info["Address"] = address

    # Scrape Location (latitude & longitude from data-map)
    location_elem = page.query_selector(selectors['Location'])
    lat, lng = None, None
    if location_elem:
        data_map = location_elem.get_attribute("data-map")
        if data_map:
            loc = json.loads(data_map)
            scraped_info["Location"] = loc
            # import html
            

            # # Decode HTML entities in data_map (e.g. &quot; to ")
            # decoded_data_map = html.unescape(data_map)

            # # Try to parse as JSON
            # try:
            #     loc = json.loads(decoded_data_map)
            # except Exception as e:
            #     loc = None  # fallback if parsing failed


    # Scrape Licenses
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

    # Scrape Practice Areas
    practice_areas = []
    practice_cards = page.query_selector_all(selectors['Practice Area Cards'])
    if practice_cards:
        for pc in practice_cards:
            pa = {}
            # Title (area name)
            title_elem = pc.query_selector(selectors['Practice Area Title'])
            pa['Title'] = title_elem.inner_text().strip() if title_elem else None

            # Percentage
            percent_elem = pc.query_selector(selectors['Practice Area Percent'])
            pa['Percent'] = percent_elem.inner_text().strip() if percent_elem else None

            # Legend/description
            legend_elem = pc.query_selector(selectors['Practice Area Legend'])
            pa['Legend'] = legend_elem.inner_text().strip() if legend_elem else None

            # Years and Cases (e.g., "19 years | 600 cases")
            years_cases_elem = pc.query_selector(selectors['Practice Area Years Cases'])
            pa['YearsCases'] = years_cases_elem.inner_text().strip() if years_cases_elem else None

            practice_areas.append(pa)
    scraped_info["Practice Areas"] = practice_areas
    return scraped_info


def get_profile_details(profiles ):
    profiles_detailed = []
    # if os.path.exists(f'chuncks/chunck_{chunck_index}.json'):
    proxy_server = "http://proxy.scrape.do:8080"
    proxy_username = "token"
    proxy_password = "28afaa4f19894696b39d97055a32fee2dcd68d954eb"
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=True,
            proxy={
                "server": f"http://{proxy_server}",
                "username": proxy_username,
                "password": proxy_password,
            },
            args=[
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor'
            ]
        )
        
    
        page = browser.new_page()
        
        # # Set user agent to look more like a real browser
        # page.set_extra_http_headers({
        #     'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        # }) 
            # Add it all to the profile dict
        print(str(len(profiles)) + " profiles to scrape")
        for profile in tqdm(profiles):
            
            
            # url = profile['Link']
            
            profile["details"] = scrap_details(page, profile['Link'])
            # print(profile['details'])
            
            print(profile["details"])
            profiles_detailed.append(profile)

        # save to json in json dir use detailed_{target_file}
    # with open(f'json/detailed_{target_file}', 'w') as f:
    #     json.dump(profiles_detailed, f)
if __name__ == "__main__":
    profiles = get_profiles()
    # test with first 4 profiles
    profiles = profiles[:4]
    get_profile_details(profiles)
   


    
    
    


    




    