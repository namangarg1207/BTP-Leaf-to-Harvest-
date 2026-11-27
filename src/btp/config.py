"""Central settings. Edit here, not in the scripts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW, INTERIM, PROCESSED, CACHE = (DATA / d for d in ("raw", "interim", "processed", "cache"))

# Seasons are labelled by start year: 2001 means 2001-02. Report: 2001-02 .. 2019-20.
FIRST_SEASON, LAST_SEASON = 2001, 2019

# Column names of the APY csv. EDIT to match the file you downloaded.
APY_COLS = dict(state="State_Name", district="District_Name", year="Crop_Year",
                season="Season", crop="Crop", area="Area", production="Production")

# Cleaning rules from Section 4.5 of the report
CROPS = {
    "potato": dict(apy_crop="Potato", seasons=None,       yield_range=(3, 50),   min_area=1000),
    "maize":  dict(apy_crop="Maize",  seasons=["Kharif"], yield_range=(0.3, 12), min_area=5000),
}
MIN_SEASONS = 12          # valid seasons needed for a district to enter the panel
MEDIAN_FACTOR = 5         # drop yields more than 5x away from the district median

# ASSUMPTION: the report says "twelve plains states" but does not list them. Edit to match.
POTATO_STATES = ["Uttar Pradesh", "West Bengal", "Bihar", "Punjab", "Haryana", "Gujarat",
                 "Madhya Pradesh", "Assam", "Jharkhand", "Chhattisgarh", "Odisha", "Rajasthan"]

# NASA POWER (MERRA-2) grid: 0.5 deg latitude x 0.625 deg longitude
CELL_LAT, CELL_LON = 0.5, 0.625
WEATHER_FIRST_YEAR, WEATHER_LAST_YEAR = 2001, 2020   # 2020 only needed for Jan-Feb

SOIL_PROPS = ["phh2o", "soc", "clay", "sand", "nitrogen", "cec"]
SOIL_DEPTHS = {"0-5cm": 5, "5-15cm": 10, "15-30cm": 15}   # thickness weights for 0-30 cm mean

BOOTSTRAPS = 2000
