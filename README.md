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
