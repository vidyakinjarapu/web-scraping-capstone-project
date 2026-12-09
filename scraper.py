import csv
import os
import re
import time
import random
from datetime import datetime, timezone

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

options = Options()
options.page_load_strategy = "eager"                 # don't wait for ads/images
options.add_argument("--headless=new")               # no visible window (faster)
options.add_experimental_option(
    "prefs", {"profile.managed_default_content_settings.images": 2}   # skip images
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_CSV = os.path.join(BASE_DIR, "raw_weather.csv")
DETAIL_LIMIT = 20          # how many city pages to visit


def first(parent, by, selector):
    found = parent.find_elements(by, selector)
    return found[0] if found else None


def text_of(element):
    return element.text.replace("\xa0", " ").strip() if element else None


driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=Options)
results = []

try:
    # ---------- 1. Overview table ----------
    driver.get("https://www.timeanddate.com/weather/")
    print("Title: ", driver.title)
    table = driver.find_element(By.TAG_NAME, "table")
    rows = table.find_elements(By.TAG_NAME, "tr")
    print(len(rows))

    scraped_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    seen_urls = set()

    for row in rows:
        link = first(row, By.CSS_SELECTOR, "td.tad-weather-table__city-cell a")
        if link is None:
            continue                          # header row
        url = link.get_attribute("href")
        if url in seen_urls:
            continue                          # duplicate city
        seen_urls.add(url)

        icon = first(row, By.CSS_SELECTOR, "div.tad-weather-table__tooltip-wrapper")
        arrow = first(row, By.XPATH, ".//td[contains(@class,'wind-cell')]//*[local-name()='title']")

        results.append({
            "city": text_of(link),
            "country": text_of(first(row, By.CSS_SELECTOR, "td.tad-weather-table__country-cell")),
            "condition": icon.get_attribute("data-tooltip") if icon else None,
            "temperature": text_of(first(row, By.CSS_SELECTOR, "td.tad-weather-table__temperature-cell")),
            "wind_speed": text_of(first(row, By.CSS_SELECTOR, "div.tad-weather-table__wind-cell-inner")),
            "wind_direction": arrow.get_attribute("textContent").strip() if arrow else None,
            "local_time": text_of(first(row, By.CSS_SELECTOR, "span.tad-weather-table__row-time-value")),
            "url": url,
            "scraped_at": scraped_at,
        })

    print(f"Overview: {len(results)} cities")

    # ---------- 2. Individual city pages ----------
    for record in results[:DETAIL_LIMIT]:
        time.sleep(random.uniform(2, 4))      # polite pause between pages
        driver.get(record["url"])

        # Label/value table: <th>Humidity: </th><td>68%</td>  (no classes → XPath by label)
        for label, key in [("Location:", "station"), ("Latest Report:", "latest_report"),
                           ("Visibility:", "visibility"), ("Pressure:", "pressure"),
                           ("Humidity:", "humidity"), ("Dew Point:", "dew_point")]:
            cell = first(driver, By.XPATH, f"//th[contains(., '{label}')]/following-sibling::td[1]")
            record[key] = text_of(cell)

        # "Now" box: Feels Like and Forecast are plain lines of text
        body = driver.find_element(By.TAG_NAME, "body").text
        feels = re.search(r"Feels Like:\s*(-?\d+\s*°[FC])", body)
        forecast = re.search(r"Forecast:\s*(-?\d+\s*/\s*-?\d+\s*°[FC])", body)
        record["feels_like"] = feels.group(1) if feels else None
        record["forecast"] = forecast.group(1) if forecast else None

        # print(f"{record['city']}: humidity={record['humidity']}, feels_like={record['feels_like']}")

finally:
    driver.quit()

# ---------- 3. Save raw data ----------
FIELDS = ["city", "country", "condition", "temperature", "wind_speed", "wind_direction",
          "local_time", "url", "scraped_at", "station", "latest_report", "visibility",
          "pressure", "humidity", "dew_point", "feels_like", "forecast"]

with open(RAW_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDS, restval="")
    writer.writeheader()
    writer.writerows(results)

print(f"Saved {len(results)} rows to {RAW_CSV}")