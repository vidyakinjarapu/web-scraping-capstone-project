import pandas as pd
import numpy as np
import sqlite3


df = pd.read_csv("raw_weather.csv")

print("===== BEFORE CLEANING =====")
print("Shape:", df.shape)
print(df.isna().sum())
print(df[["city", "temperature", "wind_speed", "condition", "humidity"]].head())

# ========== 2. Remove Duplicates ==========
before = len(df)
df = df.drop_duplicates(subset=["url"])
print("\nDuplicates removed:", before - len(df))

# ========== 3. Handling bad entries: text → numbers ==========
# Temperature: "41 °F" → 5.0 (°C)
temp_f = df["temperature"].str.extract(r"(-?\d+)", expand=False).astype(float)
df["temp_c"] = ((temp_f - 32) * 5 / 9).round(1)

# Wind: "6 mph" → 9.7 (km/h)
wind_mph = df["wind_speed"].str.extract(r"(\d+)", expand=False).astype(float)
df["wind_kmh"] = (wind_mph * 1.609).round(1)

# Humidity: "68%" → 68.0
df["humidity_pct"] = df["humidity"].str.extract(r"(\d+)", expand=False).astype(float)

# City: "California, Los Angeles" → "Los Angeles"
df["city_name"] = df["city"].str.split(", ").str[-1]

# Condition: "Clear. Quite cool" → sky = "Clear", feel = "Quite cool"
df["sky"] = df["condition"].str.split(". ", regex=False).str[0].str.rstrip(".")
df["feel"] = df["condition"].str.split(". ", regex=False).str[1].str.rstrip(".")

# ========== 4. Missing values ==========
df = df.dropna(subset=["temp_c"])
df["wind_direction"] = df["wind_direction"].fillna("Calm")   # no arrow = no wind
df["sky"] = df["sky"].fillna("Unknown")

# ========== 5. Transformations ==========
df["temp_band"] = pd.cut(
    df["temp_c"],
    bins=[-90, 0, 10, 20, 30, 60],
    labels=["Freezing", "Cold", "Mild", "Warm", "Hot"],
)

clean_df = df[["city_name", "country", "sky", "feel", "temp_c", "temp_band",
            "wind_kmh", "wind_direction", "humidity_pct", "local_time", "url"]]

print("\n===== AFTER CLEANING =====")
print("Shape:", clean_df.shape)
print(clean_df.isna().sum())
print(clean_df.head())


# ========== 6. Groupings and filters ==========
print("\nWarmest countries (average °C):")
print(clean_df.groupby("country")["temp_c"].mean().round(1).sort_values(ascending=False).head(10))

print("\nCities per sky condition:")
print(clean_df["sky"].value_counts())

print("\nCities per temperature band:")
print(clean_df["temp_band"].value_counts().sort_index())

print("\nCities above 30 °C:")
print(clean_df[clean_df["temp_c"] > 30][["city_name", "country", "temp_c"]])

# ========== 7. Save ==========
clean_df.to_csv("clean_weather.csv", index=False)

with sqlite3.connect("weather.db") as conn:
    clean_df.assign(temp_band=clean_df["temp_band"].astype(str)).to_sql(
        "weather", conn, if_exists="replace", index=False)

conn.close()

print("\nSaved clean_weather.csv and weather.db")