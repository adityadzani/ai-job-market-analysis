# The AI Shift in the Indonesian Job Market

A data-driven analysis of **1,727 active job postings** exploring how AI is reshaping Indonesia's tech job market — built by extracting live data directly from the [Dealls](https://dealls.com/) job platform API.

![Slide Preview](report/chart_timeline.png)

## Key Question

> "AI lagi booming dimana-mana. Tapi apakah benar market kerja sudah berubah, atau ini cuma hype?"

## What I Found

| Metric | Traditional Data | AI/ML Engineering |
|--------|-----------------|-------------------|
| Active Roles | 12 | 13 |
| Median Applicants / Job | **428** | **142** |
| Median Salary | Rp 5.8 Jt | Rp 7.5 Jt |
| Remote/Hybrid | 27% | 27% |

**Traditional Data roles are 3x more oversaturated than AI/ML roles.** The AI revolution in Indonesian hiring is real, but still in its early phase — and the few companies that need AI talent are paying a significant premium.

## Project Structure

```
ai-job-market-analysis/
├── data/
│   └── jobs_raw.csv              # 1,727 extracted job postings
├── scripts/
│   ├── data_extraction.py        # API extraction pipeline
│   └── run_analysis.py           # EDA + chart generation
├── charts/
│   ├── chart_timeline.png        # Hiring momentum
│   ├── chart_categories.png      # Role category distribution
│   ├── chart_salary.png          # Salary by category
│   ├── chart_ai_scarcity.png     # AI talent gap (3-panel)
│   ├── chart_demand_competition.png  # Applicants per job
│   ├── chart_demand_scatter.png  # Views vs Applicants scatter
│   ├── chart_demand_conversion.png   # Application conversion rate
│   ├── chart_skills.png          # Top 20 skills
│   ├── chart_sectors.png         # Industry sectors
│   ├── chart_work_arrangement.png    # On-site vs Remote
│   └── chart_funding.png         # Funding stage analysis
├── report/
│   ├── portfolio_report.html     # Interactive slide deck (open in browser)
│   └── The AI Shift - Indonesian Tech Job Market Analysis.pdf
└── README.md
```

## Data Source

Data was extracted from the **Dealls (SejutaCita) undocumented REST API**:

```
GET https://api.sejutacita.id/v1/explore-job/job
    ?page=1
    &limit=50
    &status=active
    &published=true
```

Each job record includes: title, company, sector, salary range, required skills, workplace type, funding stage, view count, and applicant count.

## Tech Stack

- **Python** — Data extraction & analysis
- **Pandas** — Data cleaning & manipulation
- **Matplotlib / Seaborn** — Publication-quality visualizations
- **Scikit-Learn** — K-Means clustering
- **Requests** — API data extraction

## How to Reproduce

```bash
# 1. Install dependencies
pip install pandas matplotlib seaborn scikit-learn requests

# 2. Extract fresh data from the API
python scripts/data_extraction.py

# 3. Generate all charts
python scripts/run_analysis.py
```

## License

This project is for portfolio and educational purposes. Data is sourced from publicly accessible API endpoints.
