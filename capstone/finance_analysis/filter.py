"""
ISM2411 Capstone — finance Analysis
Author: Daumantas Dauksevicius

Business Questions:
Why is the mean profit negative? Should we implement higher selectivity?
Most profitable industries?
Least profitable loan amounts?
Are the interest rates high enough?

AI Disclosure: I used Claude (Anthropic) as a tutor while answering my business
questions. It explained pandas and matplotlib functions (groupby, pivot_table,
pd.cut/qcut, cumsum, idxmax), suggested ways to structure the analysis, and
provided example code for some steps, such as the cumulative profit cutoff
function and the grouped bar chart. I adapted that code, ran it, and checked
the results myself. I also used the AI assistant built into VS Code to explain
error messages and fix individual lines while debugging. The business questions,
the idea to look for break-even points in interest rate, credit score, and loan
amount, the interpretation of the results, and all final conclusions are my own.
"""


import pandas as pd
import numpy as np
from pathlib import Path
import os
import matplotlib.pyplot as plt
import seaborn as sns
#---Load---
DATA_FILE = Path(__file__).resolve().parent / "data" / "clean_data.csv"
CHART_DIR = Path(__file__).resolve().parent / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(DATA_FILE)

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
