# ISM2411 Capstone — Finance Analysis

**Video walkthrough:** https://youtu.be/pdG3Xw0CPzI

**Name:** Daumantas Dauksevicius

## How to Run

1. Install the required packages:
   ```
   pip install pandas numpy matplotlib seaborn
   ```
2. From the `capstone` folder, run:
   ```
   python finance_analysis/capstone.py
   ```

`capstone.py` cleans the raw dataset (`data/capstone_finance.csv`), saves the cleaned version to `data/clean_data.csv`, then answers the business questions and saves every chart to `charts/`. Close each chart window to continue to the next one.

## Project Structure

```
capstone/
├── finance_analysis/
│   ├── charts/                      ← one PNG per chart
│   ├── data/
│   │   ├── capstone_finance.csv     ← raw dataset
│   │   └── clean_data.csv           ← cleaned dataset
│   ├── capstone.py                  ← data cleaning, analysis and charts
│   └── Business questions.pdf       ← report
├── .gitignore
└── README.md
```

## Business Questions

- Why is the mean profit negative? Should we implement higher selectivity?
- Most profitable industries?
- Least profitable loan amounts?
- Are the interest rates high enough?
