# ICP Discovery

Most ICPs are written in a workshop from memory: "mid-market SaaS, Series A+". This tool writes it from the CRM instead. It reads your won and lost deals and finds the segments where a sales hour turns into the most revenue.

```
deals.csv (firmographics + outcome + amount + cycle days)
   ─► per segment: win rate (shrunk toward average) × avg won deal ÷ avg sales cycle = revenue velocity
   ─► single attributes and two-attribute combinations, minimum deal count enforced
   ─► ICP brief: go after / best segments / deprioritise
```

## Why revenue velocity

A segment with a high win rate can still be a bad bet if its deals are small or take nine months. Enterprise logos look great until you divide by the cycle. Velocity (`win rate × deal size ÷ cycle days`) is revenue per day of selling, and it is the number that should decide where outbound effort goes.

Small segments are shrunk toward the overall win rate (a beta prior of 10 pseudo-deals), so three lucky wins in a niche can't top the list.

## Use

```bash
pip install -r requirements.txt
python -m icp sample samples/deals.csv          # 2,400 synthetic deals
python -m icp analyse samples/deals.csv --attributes industry company_size source region
python -m icp analyse my_crm_export.csv --min-deals 20 --out segments.csv
python -m pytest -q
```

Sample brief:

```
ICP brief from 2,400 deals (22% overall win rate)

Go after (best value of each attribute, velocity vs average):
  - industry: fintech  (1.5x, win 27%, deal 404,415, 42 days)
  - company_size: 51-200  (1.5x, win 30%, deal 296,498, 34 days)
  - source: referral  (1.6x, win 28%, deal 375,699, 37 days)

Best two-attribute segments:
  - industry=fintech & source=referral: 2.4x velocity, 63 deals, win 33%
  - industry=d2c & company_size=51-200: 2.2x velocity, 129 deals, win 40%

Deprioritise (velocity below half the average):
  - company_size: 1-10  (0.2x, win 12%)
```

The synthetic data has a planted ICP (51–200 employee fintech/D2C, warm sources), and the tests check the tool finds it. Values near 1.0x, like `region: south 1.1x` here, are within noise. Act on clear gaps, not small ones.

## Input columns

`outcome (won/lost), amount, cycle_days`, plus any attributes you want to test. `employees` is bucketed into `company_size` automatically. Export closed deals from HubSpot, Zoho or Salesforce, and add enrichment columns from Apollo if you have them.

## Limits

This is descriptive. It shows where you have won, not where you *could* win, so test new segments on purpose. The sample data is synthetic.
