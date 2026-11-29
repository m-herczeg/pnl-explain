# P&L Explain

Python tool that explains the daily P&L of a mixed book of futures and options
(E-mini S&P 500 and Nordic power), as a middle office does every morning.

> **Note:** positions, Greeks and market data are fictitious, built for the exercise.

## What it does

- Joins positions with market data (prices and implied volatility, D-1 and D)
- Splits the P&L into delta, gamma, vega and theta effects, new trades and fees
- Compares the explained P&L with the actual P&L and reports the unexplained residual, line by line

## Result

![P&L explain waterfall](cascade.png)

| Effect | P&L ($) |
|---|---|
| Delta | 7,550 |
| Gamma | 533 |
| Vega | -4,200 |
| Theta | -710 |
| New trades | 1,000 |
| Fees | -5 |
| Residual | -23 |
| **Total** | **4,145** |

The book made 4,145 USD, driven by its long delta on ES. Volatility cost 4,200 USD:
the book is long vega on ES, where implied vol fell, and short vega on power,
where it rose. The total residual is only -23 USD, but each option shows a
residual of about 100 USD that offsets the other: residuals must be checked line
by line, not only in total.

## How to run

```
pip install -r requirements.txt
python book.py
```

## About

Former CME futures and options trader (2 years) and MSc Finance student at Université des Antilles, available from February 2027 for roles in trading, risk control or middle office in the Nordics.