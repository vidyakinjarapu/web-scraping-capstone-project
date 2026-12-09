# web-scraping-Dashboard-project
Created End-to-end web scraping, pandas to scrape and clean, SQL database for saving the data and build visualisations. This project uses 4 different milestones
1. Web Scraping : 
    - Uses Selenium to retrieve data from the web
    - Handles common scraping challenges like missing tags, pagination
    - user-agent headers.
    - Saves raw data as a CSV.
    - Avoids scraping duplication or redundant requests.

2. Data Cleaning & Transformation : 
    - Loads raw data into a Pandas DataFrame.
    - Cleans missing, duplicate, or malformed entries effectively.
    - Applies appropriate transformations, groupings, or filters.
    - Shows before/after stages of cleaning or reshaping.
    - Saves the clean, transformed data into a Sqlite database.

3. Data Visualization :
    - Includes at least three visualizations using Streamlit.
    - Visuals are relevant, well-labeled, and support the data story.
    - User interactions such as dropdowns or sliders are implemented.
    - Visualizations respond correctly to user input or filters.

4. Dashboard / App Functionality :
    - Built with Streamlit to display data and insights.
    - Features clean layout and responsive components.
    - Allows users to explore different aspects of the data.
    - Provides clear titles, instructions, and descriptions for user guidance.


Setup :
 - In this project uses a virtual environment (.venv), and selenium, webdriver-manager, and pandas installed. Scripts are run from inside the project folder so the CSV and database files land next to them.
 - On timeanddate.com/weather, the main <table> holds about 143 cities, one per row, with class-named cells (tad-weather-table__city-cell, __temperature-cell, and so on). The condition is in the icon's data-tooltip attribute, the wind direction is in an SVG <title>, and each city links to a detail page with a label/value table (Humidity, Pressure, Visibility, Dew Point).
 - In scraper.py, Selenium reads the overview rows using CSS selectors where classes exist and XPath only where they don't. The SVG title, and detail-table values found by their <th> label. It then visits a capped number of city pages (DETAIL_LIMIT) with random 2–4 second pauses. It handles missing tags safely, skips duplicate cities by URL, and saves everything to raw_weather.csv
 - In cleaning.py, we loaded the raw CSV into pandas, removes duplicates, and converts malformed text into numbers (41 °F → 5.0 °C, 6 mph → 9.7 km/h, 68% → 68). It splits combined fields (California, Los Angeles → city; Clear. Quite cool → sky + feel) and fills or drops missing values: wind direction becomes "Calm", and rows without a temperature are dropped. It also adds temperature bands with pd.cut and prints before/after stages plus groupings by country, sky condition, and temperature band.
 - For Storage, we used clean_weather.csv file to save the cleaned data and a SQLite database (weather.db, table weather)