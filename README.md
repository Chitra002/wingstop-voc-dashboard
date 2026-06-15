# Wingstop Voice-of-the-Guest — Review Analytics (NLP + Interactive Dashboard)

An end-to-end **Voice-of-the-Guest** analysis: scrape public restaurant reviews, decode them at scale with **NLP** (sentiment + theme classification), validate the model, and surface a ranked, location-level action list in an **interactive dashboard**.

> **Disclaimer:** This is an independent portfolio project for demonstration and educational purposes. It is **not affiliated with, endorsed by, or sponsored by Wingstop**. "Wingstop" and related marks are the property of their respective owner and are used here only to illustrate the analysis. Review data is public, scraped from Trustpilot, and **anonymized** (reviewer names/IDs removed).

---

## What it does

From **750 public reviews** across the US, UK, and 13 markets, the project:

1. **Classifies sentiment** with a transformer model (Cardiff `twitter-roberta-base-sentiment`).
2. **Classifies themes** with zero-shot topic classification (`BART-large-MNLI`) — no retraining needed to add a category.
3. **Validates the model** against the reviewers' own star ratings (exact, within-1, and binary agreement).
4. **Ranks pain points by damage**, not just volume, and shows **where each problem concentrates** by market.
5. Renders it all in a **fully offline, interactive HTML dashboard** (filters, rolling play-axis timeline, heatmap, hover tooltips).

## Key findings

- **Refunds / manager-escalation is the #1 most damaging theme** (avg **1.09★** across 150 mentions) — the breakdown is in the *service recovery*, not the original problem.
- It's overwhelmingly a **US** issue (**120 of 150** refund complaints), so the fix is geographically targeted.
- **0 of 750** reviews received a company response — a recoverable-guest gap.
- The NLP model agrees with reviewers' star ratings **~80% exactly / ~95% within one star / ~94% on binary sentiment** — well-calibrated (higher confidence when correct).

## Tech stack

- **Python** — pandas, spaCy (sentence segmentation, PII handling), scikit-learn (TF-IDF)
- **Hugging Face Transformers** — RoBERTa (sentiment), BART zero-shot (topic), GoEmotions (emotion)
- **Statistics** — chi-square, confusion matrix, agreement/calibration checks
- **Visualization** — Plotly + vanilla JS (single-file, offline interactive dashboard)

## Repository structure

```
wingstop-voc-dashboard/
├── wingstop_nlp.ipynb            # the NLP analysis (sentiment + theme + validation)
├── build_dashboard.py            # generates the interactive dashboard from the scored data
├── Wingstop_VoG_Dashboard.html   # the dashboard (open in any browser, works offline)
├── plotly.min.js                 # charting library (bundled so the dashboard runs offline)
├── data/
│   └── reviews_anonymized.csv    # 750 scored reviews, reviewer names/IDs removed
└── docs/
    └── dashboard.png             # screenshot (add your own)
```

## How to use

**View the dashboard** — just open `Wingstop_VoG_Dashboard.html` in any browser. No install, no internet required. Use the filters (country / sentiment / theme) and press **Play** on the rolling timeline.

**Explore the analysis** — open `wingstop_nlp.ipynb`. (Outputs were cleared for privacy; re-run the cells against `data/reviews_anonymized.csv` to regenerate the results.)

**Regenerate the dashboard** —
```bash
pip install pandas
python build_dashboard.py
```

## Methodology notes

- Reviews are reconciled and scored, then sentiment is taken at the **sentence level** so a mixed comment ("food was great but I waited 45 minutes") yields multiple signals.
- Pain points are ranked by **average rating (severity)**, because the most-*mentioned* issue is rarely the most *damaging*.
- Model trust is shown explicitly via a **predicted-vs-actual confusion matrix** — a tight diagonal means the scores can be acted on.

## Author

**Chitra Dubey** — Senior Guest / Customer Experience Analyst
[linkedin.com/in/chitradubey002](https://www.linkedin.com/in/chitradubey002)
