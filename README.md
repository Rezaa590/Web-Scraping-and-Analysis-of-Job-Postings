# Job Market Analysis — RemoteOK

Fetches remote job listings from RemoteOK's public API, cleans the data,
and produces exploratory analysis and charts.

## Features

- Fetches listings via RemoteOK's public JSON API
- Cleans real-world messiness: HTML entities, inconsistent formatting,
  fake listings, salary outliers, list-type tags
- Analyzes top titles, skills, companies, salary, and posting trends
- Saves 5 charts as PNGs, plus a cleaned CSV and Excel summary

## Installation

```bash
git clone <your-repo-url>
cd job-market-analysis
pip install -r requirements.txt
```

## Usage

```bash
python test.py
```

Runs the full pipeline: fetch → clean → analyze → visualize → save.

## Key Findings

 **Note:** these findings aren't fixed — the underlying data changes with
every run, since it reflects RemoteOK's current live listings.

Based on 83 cleaned listings from a single API snapshot:

- **Roles:** No dominant title — most appear only once ("Estimator" led with 3)
- **Skills:** Top tags were broad categories (`exec`, `education`, `marketing`)
  rather than specific technical skills
- **Companies:** Hiring is fragmented — no employer posted more than 3 jobs
- **Tech/data roles:** Only a small fraction of listings are tech/data-
  related (roughly 5-10% in observed runs)
- **Salary disclosure:** Very few listings include salary information
  (0-2 out of ~90 in observed runs) — too small a sample for reliable
  salary analysis.



## Limitations

This is a single snapshot — RemoteOK's free API has no pagination or
history, so results reflect one moment, not a trend.

## Note:
because this reflects live data, exact numbers will differ each
time you run the script. Re-run it and check your own
`job_market_analysis_summary.xlsx` for current figures.

**Feel free to run it yourself to see the current day's data.**

## Author 
Reda Allah Hasan Zayed 

This project was completed as part of a Elevvo 
data analysis learning Intrinship task 6
## License

MIT — see [LICENSE](LICENSE).
