import json

# File paths
scrap_file = 'json/scrap_lawyers_califorina.json'
detailed_file = 'json/detailed_scrap_lawyers_califorina.json'

# Load main scrap data
with open(scrap_file, 'r', encoding='utf-8') as f:
    scrap_data = json.load(f)

# Load detailed data
with open(detailed_file, 'r', encoding='utf-8') as f:
    detailed_data = json.load(f)

# Build a mapping from Link to detailed info (assume the outer array is a list of dicts or merge dicts with Link)
detail_by_link = {}
for item in detailed_data:
    # Each entry is expected to have "Link" as unique key
    link = item.get("Link")
    if link:
        detail_by_link[link] = item

# Update the scrap data in-place without removing any row
for i, row in enumerate(scrap_data):
    link = row.get("Link")
    if link and link in detail_by_link:
        # Update all keys from the detailed info EXCEPT 'Link' (to avoid breaking the ID)
        detailed_row = detail_by_link[link]
        for k, v in detailed_row.items():
            if k != "Link":
                row[k] = v  # add/overwrite field with whatever is in the detailed dict

# Write updated scrap data back
with open(scrap_file, 'w', encoding='utf-8') as f:
    json.dump(scrap_data, f, ensure_ascii=False, indent=4)

