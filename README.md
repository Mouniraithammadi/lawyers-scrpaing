# Lawyer Directory Data Collection

Python scripts for collecting business-lawyer directory listings in California and New York. The listing stage produces JSON and Excel files. Separate scripts open individual profiles to enrich the listing records.

## Choose a starting point

| Script | Purpose |
| --- | --- |
| [scraping_califorina.py](scraping_califorina.py) | California listing pages and state exports |
| [scraping_newyork.py](scraping_newyork.py) | New York listing pages and state exports |
| [scraping_details.py](scraping_details.py) | Profile parsing with Playwright |
| [scraping_details_optimized.py](scraping_details_optimized.py) | Alternative detail-processing implementation |
| [file_updater.py](file_updater.py) | Update records using saved detail data |

The spelling `califorina` also appears in the California output filenames. Keep the filenames consistent when passing results to the next script.

## Validate a small sample

Use a virtual environment with Playwright, pandas, tqdm, and an Excel writer such as openpyxl. Check the working directory and the `json/` and `excel/` output paths before running a script.

Start by inspecting the saved [response.html](response.html) and a sample JSON record. Compare profile links, names, and missing fields before merging a larger dataset. Keep an untouched copy of the original listing export so you can repeat the merge without collecting pages again.

Use only permitted sources and keep personal data out of shared debugging examples.

## Reconcile the exports

Use the profile URL to follow a record from a listing page to its detail page and Excel row. Names alone can identify multiple people.

| Symptom | First check |
| --- | --- |
| Fewer profiles than listing rows | Count distinct profile URLs across pages and cities. |
| Detail fields are blank | Compare one saved profile with the selectors in [scraping_details.py](scraping_details.py). |
| State totals differ after export | Compare the JSON and Excel files from the same collection run. |

Keep unmatched rows in a separate review list so an incomplete profile does not disappear from the final count.

---

**Topics** · [python](https://github.com/topics/python) · [playwright](https://github.com/topics/playwright) · [pandas](https://github.com/topics/pandas) · [web-scraping](https://github.com/topics/web-scraping) · [excel](https://github.com/topics/excel) · [data-processing](https://github.com/topics/data-processing)
