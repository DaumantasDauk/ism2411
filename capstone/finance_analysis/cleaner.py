

"""
ISM2411 Capstone — Finance Analysis
Author: Daumantas Dauksevicius

AI Disclosure: I used Claude (Anthropic) as a tutor to explain pandas functions,
help identify data issues, and provide example code for some cleaning steps,
which I adapted, tested, and documented myself. I wrote other parts on my own,
and all final decisions are mine.
"""

import pandas as pd
from pathlib import Path

#---Load---
DATA_FILE = Path(__file__).resolve().parent / "data" / "capstone_finance.csv"
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

#---Clean---

#cleaned column names (spaces, capitals, special characters)
df.columns = (
    df.columns                              
    .str.strip()                            
    .str.lower()                            
    .str.replace(r"\s+", "_", regex=True)   
)

#cleaning dates (converting different formats)
dates = df["application_date"].str.strip()

iso_dates = pd.to_datetime(dates, format="%Y-%m-%d", errors="coerce")
us_dates = pd.to_datetime(dates, format="%m/%d/%Y", errors="coerce")
text_dates = pd.to_datetime(dates, format="%B %d %Y", errors="coerce")

df["application_date"] = iso_dates.fillna(us_dates).fillna(text_dates)

missing_dates = dates.isna().sum()
invalid_dates = df["application_date"].isna().sum() - missing_dates
print("Missing dates:", missing_dates)
print("Invalid dates:", invalid_dates)
print("Unparseable dates:", df["application_date"].isna().sum())
print(df["application_date"].dtype)

#removing rows with no valid date
df = df.dropna(subset=["application_date"])
print("Shape after dropping bad dates:", df.shape)

#converting the loan_amount column to numeric
df.loan_amount = (
    df.loan_amount
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)

#converting the profit column to numeric
df.profit = (
    df.profit
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)

#checking for negative values 
df["is_loss"] = df["profit"] < 0
print("negative rows:", df["is_loss"].sum())
print("Loan status of losses:", df[df["is_loss"]]["loan_status"].unique())

#normalizing industry names
df["industry"]= (
    df["industry"]
    .str.strip()
    .str.title()

)

#checking for weird industry names
print(df["industry"].value_counts())

#replacing misspelled industry names
df["industry"] = df["industry"].replace({
    "Resturants": "Restaurants",
    "Constrction": "Construction"
})
#rechecking for weird industry names
print(df["industry"].value_counts())

# fixing blank values in the dataset
df["region"] = df["region"].fillna("Unknown")
df["credit_score"] = df["credit_score"].fillna(df["credit_score"].median())

print(df.isna().sum())

#checking for duplicates
print("Duplicates before:", df.duplicated().sum())

#removing duplicates
df = df.drop_duplicates()

print("Duplicates after:", df.duplicated().sum())
print("Shape:", df.shape)

#checking for additional issues
print(df.describe())

#cleaning up a false employee count (0 employees is acceptable, but 9999 is not)
print(df[df["employees"] == 9999])
df = df[df["employees"] != 9999]
print("Rows with 9999 left:", (df["employees"] == 9999).sum())

#saving cleaned data
df.to_csv(Path(__file__).resolve().parent / "data" / "clean_data.csv", index=False)
print("Saved cleaned data:", df.shape)