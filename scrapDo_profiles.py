# import the same library as the other scraping files
import requests
import urllib3
import urllib.parse
import time
import random
import csv
import json
from tqdm import tqdm
import os
import uuid
from bs4 import BeautifulSoup

   
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# main objective is get more details, Biography and Practice Areas, Licenses, lat/long coordinate, no need for review, and add the new details to the profile and save it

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

def fetch_html_via_scrapedo(target_url: str, token: str, max_retries: int = 1) -> str | None:
    """
    Fetch HTML content via Scrape.do API mode.
    Returns decoded HTML text on success, or None on failure.
    """
    session = requests.Session()
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Referer": "https://www.findlaw.com/"
    })

    quoted = urllib.parse.quote(target_url, safe="")
    api_url = f"https://api.scrape.do/?token={token}&url={quoted}&render=true"

    for attempt in range(1, max_retries + 1):
        try:
            resp = session.get(api_url, verify=False, timeout=30)
            # print("Attempt", attempt, "Status:", resp.status_code)
            if resp.status_code == 200:
                return resp.text
            else:
                print("Non-200 status, retrying...")
        except Exception as e:
            # print("Exception:", e)
            pass
        time.sleep(random.uniform(1.5, 3.5))
    return None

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
    
def scrap_details(html_content, url):
    """
    Scrape details from HTML content using BeautifulSoup
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    scraped_info = {}

    # Scrape the Biography
    bio_elem = soup.select_one(selectors['Biography'])
    biography = bio_elem.get_text().strip() if bio_elem else None
    scraped_info["Biography"] = biography

    # Scrape the Address
    addr_elem = soup.select_one(selectors['Address'])
    address = addr_elem.get_text().strip() if addr_elem else None
    scraped_info["Address"] = address

    # Scrape Location (latitude & longitude from data-map)
    location_elem = soup.select_one(selectors['Location'])
    lat, lng = None, None
    if location_elem:
        data_map = location_elem.get("data-map")
        if data_map:
            try:
                loc = json.loads(data_map)
                scraped_info["Location"] = loc
            except json.JSONDecodeError:
                scraped_info["Location"] = None

    # Scrape Licenses
    licenses = []
    license_cards = soup.select(selectors['License card'])
    if license_cards:
        for card in license_cards:
            lic = {}
            title_elem = card.select_one(selectors['License title'])
            lic['Title'] = title_elem.get_text().strip() if title_elem else None

            state_elem = card.select_one(selectors['License state'])
            lic['State'] = state_elem.get_text().strip() if state_elem else None

            acq_date_elem = card.select_one(selectors['License acquired date'])
            lic['Acquired Date'] = acq_date_elem.get_text().strip() if acq_date_elem else None

            status_pill_elem = card.select_one(selectors['License status pill'])
            lic['Status Pill'] = status_pill_elem.get_text().strip() if status_pill_elem else None

            status_elem = card.select_one(selectors['License status'])
            lic['Status Note'] = status_elem.get_text().strip() if status_elem else None

            licenses.append(lic)
        
    scraped_info["Licenses"] = licenses

    # Scrape Practice Areas
    practice_areas = []
    practice_cards = soup.select(selectors['Practice Area Cards'])
    if practice_cards:
        for pc in practice_cards:
            pa = {}
            # Title (area name)
            title_elem = pc.select_one(selectors['Practice Area Title'])
            pa['Title'] = title_elem.get_text().strip() if title_elem else None

            # Percentage
            percent_elem = pc.select_one(selectors['Practice Area Percent'])
            pa['Percent'] = percent_elem.get_text().strip() if percent_elem else None

            # Legend/description
            legend_elem = pc.select_one(selectors['Practice Area Legend'])
            pa['Legend'] = legend_elem.get_text().strip() if legend_elem else None

            # Years and Cases (e.g., "19 years | 600 cases")
            years_cases_elem = pc.select_one(selectors['Practice Area Years Cases'])
            pa['YearsCases'] = years_cases_elem.get_text().strip() if years_cases_elem else None

            practice_areas.append(pa)
    scraped_info["Practice Areas"] = practice_areas
    return scraped_info


def get_profile_details(profiles, token):
    
    

    
    all_profiles = profiles

    # Create a mapping from unique link to profile for easy updating
    link_to_profile = {p.get("Link"): p for p in all_profiles}

    updated_count = 0
    scraped_this_batch = 0

    for idx, profile in enumerate(tqdm(profiles)):
        link = profile.get('Link')
        if not link:
            continue

        # Find corresponding record in all_profiles (safety: default to the current one if not found)
        target_profile = link_to_profile.get(link, profile)

        # Check if "details" is present and if "Location" is present in details
        if (
            "details" in target_profile
            and target_profile["details"]
            and isinstance(target_profile["details"], dict)
            and (
                "Location" in target_profile["details"]
                and target_profile["details"]["Location"]  # non-empty
            )
        ):
            # Already scraped, skip
            continue

        # Not scraped, scrape and update
        try:
            html_content = fetch_html_via_scrapedo(link, token)
            if html_content:
                details = scrap_details(html_content, link)
                target_profile["details"] = details
                # print(f"Scraped: {link}")
            else:
                # print(f"Failed to fetch HTML for {link}")
                target_profile["details"] = {}
        except Exception as e:
            print(f"Error processing profile {link}: {e}")
            target_profile["details"] = {}

        # Update in mapping for save
        link_to_profile[link] = target_profile
        updated_count += 1
        scraped_this_batch += 1

        # After each batch of 15 scrapes, persist changes
        if scraped_this_batch % 1000 == 0:
            # Overwrite the file with the updated profiles
            try:
                with open(f"json/{target_file}", "w", encoding="utf-8") as fw:
                    json.dump(list(link_to_profile.values()), fw, indent=4, ensure_ascii=False)
                # print(f"Saved progress after {scraped_this_batch} new scrapes.")
            except Exception as e:
                print(f"Error saving JSON: {e}")

    # Always save one last time at the end
    try:
        with open(f"json/{target_file}", "w", encoding="utf-8") as fw:
            json.dump(list(link_to_profile.values()), fw, indent=4, ensure_ascii=False)
        print(f"Saved all progress. Total profiles updated: {updated_count}")
    except Exception as e:
        print(f"Final save error: {e}")
        
    
    # """
    # Get detailed information for all profiles using Scrape.do API
    # """
    # profiles_detailed = []
    
    # print(str(len(profiles)) + " profiles to scrape")
    # for profile in tqdm(profiles):
    #     try:
    #         # Fetch HTML content using Scrape.do API
    #         html_content = fetch_html_via_scrapedo(profile['Link'], token)
            
    #         if html_content:
    #             # Scrape details from HTML content
    #             profile["details"] = scrap_details(html_content, profile['Link'])
    #             print(profile["details"])
    #             profiles_detailed.append(profile)
    #         else:
    #             print(f"Failed to fetch HTML for {profile['Link']}")
    #             # Add profile with empty details if scraping fails
    #             profile["details"] = {}
    #             profiles_detailed.append(profile)
                
    #     except Exception as e:
    #         print(f"Error processing profile {profile['Link']}: {e}")
    #         # Add profile with empty details if processing fails
    #         profile["details"] = {}
    #         profiles_detailed.append(profile)

    # # # Save to JSON file
    # # if target_file:
    # #     output_file = f'json/detailed_{target_file}'
    # #     with open(output_file, 'w') as f:
    # #         json.dump(profiles_detailed, f, indent=2)
    # #     print(f"Saved detailed profiles to {output_file}")
    
    # return profiles_detailed

if __name__ == "__main__":
    # Scrape.do API token
    token = "05a35087a7354f9aba3810157ba6ffb7cd1f2dad638"
    
    # Get profiles from JSON file
    profiles = get_profiles()
    
    # Test with first 4 profiles
    # profiles = profiles[:4]
    
    # Get detailed information
    detailed_profiles = get_profile_details(profiles, token)
