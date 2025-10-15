from playwright.sync_api import sync_playwright
import time
import csv
import json
from tqdm import tqdm


css_selector = {
    'card': 'div.gtm-tracking-container.serp-card',
    'name': '.profile-name > a',
    'link': '.profile-name > a',
    'picture': 'a.gtm-profile-link',#get source or img .src,
    'number Phone': 'span.overridable-lawyer-phone-copy',
    'description': 'span.tagline-label',
    'license': 'div.license',
    'practice': 'div.aops.text-muted, div.practicee',
    'website': '.website-wrapper > a.gtm-tracking-cta',
    'rate': '.avvo-rating > strong'
}
static_location = 'New York, NY, USA'
specialty = 'Business Law'
profile_dir = "findlaw"

# Scrape all 3 pages and aggregate
number_of_pages = 383
city_code = 'ny'
base_url = lambda city_code , index : f'https://www.avvo.com/business-lawyer/{city_code}.html?page={index}'
urls = [base_url(city_code, index) for index in range(1, number_of_pages)]
def get_profiles_from_page(url):
    profiles = []

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=profile_dir, 
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor'
            ]
        )  
        page = browser.new_page()
        
        # Set user agent to look more like a real browser
        page.set_extra_http_headers({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
        page.goto(url , timeout=60000 , wait_until='domcontentloaded')
        
          # wait for span.next
        try:page.wait_for_selector('span.next', timeout=10000)
        except :print("end of urls")
        # Wait for the page to fully load and cards to appear
        try:
            page.wait_for_selector(css_selector['card'], timeout=10000)
            # print("Cards loaded successfully")
        except Exception as e:
            # print(f"Timeout waiting for cards: {e}")
            pass

        # Each lawyer card is a .law-firm block
        cards = page.query_selector_all(css_selector['card'])
        # print(f"Found {len(cards)} cards")
        
        # If no cards found, try alternative selectors
        if len(cards) == 0:
            # print("Trying alternative selectors...")
            cards = page.query_selector_all(css_selector['card'])
            # print(f"Found {len(cards)} cards with alternative selector")
       
        for card in cards:
            # Name (Firm name usually in first <a>)
            name_tag = card.query_selector(css_selector['name'])
            name = name_tag.inner_text().strip() if name_tag else None

            

            # Profile or firm page link
            link = name_tag.get_attribute('href') if name_tag else None
            if link and not link.startswith('http'):
                link = 'https://lawyers.findlaw.com' + link

            
            # Picture (some may not show, often in <img> inside .law-firm)
            picture = None
            pic_tag = None
            try:
                pic_tag = card.query_selector(css_selector['picture'])
            except Exception:
                pass
            picture = None
            if pic_tag:
                try:
                    source_tag = pic_tag.query_selector('source')
                    if source_tag:
                        try:
                            picture = source_tag.get_attribute('srcset')
                        except Exception:
                            pass
                    else:
                        try:
                            img_tag = pic_tag.query_selector('img')
                        except Exception:
                            img_tag = None
                        if img_tag:
                            try:
                                picture = img_tag.get_attribute('src')
                            except Exception:
                                pass
                except Exception:
                    pass
            
            
                

            

            # Description (snippet, sometimes inside firm profile)
            desc_tag = card.query_selector(css_selector['description'])
            description = None
            if desc_tag:
                desc_text = desc_tag.inner_text().strip()
                # Filter out address lines, keep longest snippet
                if desc_text and len(desc_text) > 5:
                    description = desc_text
                    # print(description)
            license_tag = card.query_selector(css_selector['license'])
            license = license_tag.inner_text().strip() if license_tag else None
            practice_tag = card.query_selector(css_selector['practice'])
            practice = practice_tag.inner_text().strip() if practice_tag else None
            website_tag = card.query_selector(css_selector['website'])
            website = website_tag.get_attribute('href') if website_tag else None
            rate_tag = card.query_selector(css_selector['rate'])
            rate = rate_tag.inner_text().strip() if rate_tag else None
            number_phone_tag = card.query_selector(css_selector['number Phone'])
            number_phone = number_phone_tag.inner_text().strip() if number_phone_tag else None
            address = static_location
            profiles.append({
                'Name': name,
                'Specialty': specialty,
                'Link': link,
                'Picture': picture,
                'Region': address,
                'Description': description,
                'License': license,
                'Practice': practice,
                'Website': website,
                'Rate': rate,
                'Number Phone': number_phone
            })

        browser.close()
    return profiles




all_profiles = []
for url in tqdm(urls):
    # print(f"Scraping {url}...")
    profiles = get_profiles_from_page(url)
    # print(f"Found {len(profiles)} profiles in page {url.split('?page=')[1]}")
    all_profiles.extend(profiles)
    # save to json file
    with open('json/scrap_lawyers_newyork.json', 'w') as f:
        json.dump(all_profiles, f)




# savve as excel file too
import pandas as pd
df = pd.DataFrame(all_profiles)
df.to_excel('excel/scrap_lawyers_newyork.xlsx', index=False)

