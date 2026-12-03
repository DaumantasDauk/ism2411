"""
ISM2411 Capstone — Finance Analysis
Author: Daumantas Dauksevicius

Business Questions:
Why is the mean profit negative? Should we implement higher selectivity?
Most profitable industries?
Least profitable loan amounts?
Are the interest rates high enough?

AI Disclosure (data cleaning): I used Claude (Anthropic) as a tutor to explain pandas
functions, help identify data issues, and provide example code for some cleaning steps,
which I adapted, tested, and documented myself. I wrote other parts on my own,
and all final decisions are mine.

AI Disclosure (analysis): I used Claude (Anthropic) as a tutor while answering my business
questions. It explained pandas and matplotlib functions (groupby, pivot_table,
pd.cut/qcut, cumsum, idxmax), suggested ways to structure the analysis, and
provided example code for some steps, such as the cumulative profit cutoff
function and the grouped bar chart. I adapted that code, ran it, and checked
the results myself. I also used the AI assistant built into VS Code to explain
error messages and fix individual lines while debugging. The business questions,
the idea to look for break-even points in interest rate, credit score, and loan
amount, the interpretation of the results, and all final conclusions are my own.
Claude also helped organize this repository and combine my cleaning and analysis
scripts into this single file.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt

#---Paths---
BASE_DIR = Path(__file__).resolve().parent
RAW_FILE = BASE_DIR / "data" / "capstone_finance.csv"
CLEAN_FILE = BASE_DIR / "data" / "clean_data.csv"
CHART_DIR = BASE_DIR / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================================
# PART 1 — DATA CLEANING
# =====================================================================

#---Load---
df = pd.read_csv(RAW_FILE)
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
df.to_csv(CLEAN_FILE, index=False)
print("Saved cleaned data:", df.shape)


# =====================================================================
# PART 2 — BUSINESS ANALYSIS
# =====================================================================

#---Load cleaned data---
df = pd.read_csv(CLEAN_FILE)

#checking why is profit negative
print(df["profit"].describe())
print(df.groupby("loan_status")["profit"].agg(["count", "sum", "mean"]))
#the losses are of way higher amount than gains, so the mean profit is negative, even though there are more profitable loans than unprofitable ones


by_credit_score = df.groupby("credit_score")["profit"].sum().reset_index()
by_credit_score = by_credit_score.sort_values(by="profit", ascending=False)
print(by_credit_score)

#plotting - credit score vs profit
plt.figure(figsize=(10, 5))
plt.bar(by_credit_score['credit_score'], by_credit_score['profit'], color=['#f59e0b', '#fbbf24', '#fcd34d', '#fde68a'])
plt.title('Total Profit by Credit Score')
plt.xlabel('Credit Score')
plt.ylabel('Profit ($)')
plt.tight_layout()

plt.savefig(CHART_DIR / "q1_profit_by_credit_score.png", dpi=300)
plt.show()
#no real correlation between credit score and profit seen
#plotting - interest rate vs profit
by_interest_rate = df.groupby("interest_rate")["profit"].sum().reset_index()
by_interest_rate = by_interest_rate.sort_values(by="profit", ascending=False)
print(by_interest_rate)

plt.figure(figsize=(10, 5))
plt.bar(by_interest_rate['interest_rate'], by_interest_rate['profit'], color=['#f59e0b', '#fbbf24', '#fcd34d', '#fde68a'])
plt.title('Total Profit by Interest Rate')
plt.xlabel('Interest Rate (%)')
plt.ylabel('Profit ($)')
plt.tight_layout()

plt.savefig(CHART_DIR / "q2_profit_by_interest_rate.png", dpi=300)
plt.show()
#high interest rate - higher losses, low interest rate - more stable gains
#are interest rates impacted by credit score
print("calculating correlation...")
print(df[["interest_rate", "credit_score"]].corr())
#Once the credit score increases, the interest rate decreases

#plotting loan amount vs profit
by_loan_amount = df.groupby("loan_amount")["profit"].sum().reset_index()
by_loan_amount = by_loan_amount.sort_values(by="profit", ascending=False)
print(by_loan_amount)

plt.figure(figsize=(10, 5))
plt.scatter(
    by_loan_amount['loan_amount'],
    by_loan_amount['profit'],
    color='#f59e0b',
    alpha=0.65,
    s=24,
)
plt.axhline(0, color='black', linewidth=0.8)
plt.title('Total Profit by Loan Amount')
plt.xlabel('Loan Amount ($)')
plt.ylabel('Profit ($)')
plt.tight_layout()
plt.savefig(CHART_DIR / "q3_profit_by_loan_amount.png", dpi=300)
plt.show()
# clear correlation is hard to see  

#checking the break even point for loan amount/interest rate/credit score
def find_cutoff(data, column, ascending):
    table = data.groupby(column)["profit"].agg(["count", "sum"])
    table = table.sort_index(ascending=ascending)
    table["cum_profit"] = table["sum"].cumsum()
    table["cum_loans"] = table["count"].cumsum()
    best = table["cum_profit"].idxmax()

    print(f"--- {column} ---")
    print("Best cutoff:", best)
    print("Profit at cutoff:", round(table.loc[best, "cum_profit"], 2))
    print("Loans kept:", table.loc[best, "cum_loans"], "of", len(data))
    print("Current total profit:", round(table["sum"].sum(), 2))

    plt.figure(figsize=(10, 5))
    plt.plot(table.index, table["cum_profit"])
    plt.axvline(best, color="red", linestyle="--")
    plt.axhline(0, color="gray")
    plt.title(f"Cumulative profit by {column}")
    plt.xlabel(column)
    plt.ylabel("Cumulative profit ($)")
    plt.tight_layout()
    plt.savefig(CHART_DIR / f"q4_cumulative_profit_by_{column}.png", dpi=300)
    plt.show()

#defining the cutoff line 
find_cutoff(df, "credit_score", ascending=False)
find_cutoff(df, "interest_rate", ascending=True)
find_cutoff(df, "loan_amount", ascending=True)
#red line - most profitable cutoff point, gray line - break even point

#sorting by industries  
by_industry = df.groupby("industry")["profit"].sum().reset_index()
by_industry = by_industry.sort_values(by="profit", ascending=False)
print(by_industry)

plt.figure(figsize=(10, 5))
plt.bar(by_industry['industry'], by_industry['profit'], color=['#f59e0b', '#fbbf24', '#fcd34d', '#fde68a'])
plt.title('Total Profit by Industry')
plt.xlabel('Industry')
plt.ylabel('Profit ($)')
plt.tight_layout()

plt.savefig(CHART_DIR / "q2_profit_by_industry.png", dpi=300)
plt.show()
#technology is the most profitable industry, while restaurants is the least profitable

#combining credit score and loan ammount 
#defining credit score bands
df["score_band"] = pd.cut(df["credit_score"],
                          bins=[300, 580, 670, 740, 800, 850],
                          labels=["Poor", "Fair", "Good", "Very Good", "Exceptional"])
#defining loan amount bands
df["amount_band"] = pd.qcut(df["loan_amount"], 4,
                            labels=["Small", "Medium", "Large", "Very Large"])

#plotting  
table = pd.pivot_table(df, index="score_band", columns="amount_band",
                       values="profit", aggfunc="mean", observed=True)
print(table)

table.plot(kind="bar")
plt.axhline(0, color="gray")
plt.title("Average profit by credit score and loan size")
plt.xlabel("Credit score (FICO)")
plt.ylabel("Average profit ($)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(CHART_DIR / "q5_profit_by_credit_score_and_loan_size.png", dpi=300)
plt.show()
