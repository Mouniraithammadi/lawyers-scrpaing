# import json
# import os


# files = ["chuncks/"+file_path for file_path in os.listdir('chuncks') if file_path.endswith('.json')]
# all_profiles = []
# for file in files:
#     with open(file, 'r') as f:
#         profiles = json.load(f)
#         all_profiles.extend(profiles)
# print(len(all_profiles))
# with open('details_example.json', 'w') as f:
#     json.dump(all_profiles, f)


# import json
# path = "json/detailed_scrap_lawyers_newyork.json"
# data = json.load(open(path))
# saved = []
# for profile in data:
#     if "Location" in  profile['details'] and profile['details']['Location'] is not None:
#         saved.append(profile)
# print(len(saved))
# with open('details_ny_.json', 'w') as f:
#     json.dump(saved, f)


import requests
import urllib3
import urllib.parse
import time
import random

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def fetch_html_via_scrapedo(target_url: str,  max_retries: int = 3) -> str | None:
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
        "Referer": "https://www.avvo.com/"
    })

    quoted = urllib.parse.quote(target_url, safe="")
    api_url = f"https://api.scrape.do/?token={token}&url={quoted}&render=true"

    for attempt in range(1, max_retries + 1):
        try:
            resp = session.get(api_url, verify=False, timeout=30)
            print("Attempt", attempt, "Status:", resp.status_code)
            if resp.status_code == 200:
                # requests handles brotli if brotli/brotlicffi is installed :contentReference[oaicite:0]{index=0}
                return resp.text
            else:
                print("Non-200 status, retrying...")
        except Exception as e:
            print("Exception:", e)
        time.sleep(random.uniform(1.5, 3.5))
    return None

if __name__ == "__main__":
    url = "https://www.avvo.com/attorneys/10005-ny-louis-black-779476.html"
    token = "28afaa4f19894696b39d97055a32fee2dcd68d954eb"
    html = fetch_html_via_scrapedo(url, token)
    if html:
        with open("response.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("Saved HTML.")
    else:
        print("Failed to fetch HTML.")
