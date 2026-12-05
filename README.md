# VELOOP Rewards Analytics Blueprint

A product analytics readiness assessment, engineering specification, reproducible review of supplied fictional workbooks, and responsive dashboard blueprint for VELOOP Rewards Internship Task 01.

**Data status.** All displayed counts come from supplied fictional data. Analytics contracts are proposed. The public package contains aggregate profiling outputs and specifications. Source workbooks are referenced in the source register and held outside this repository.

## Preview

Run `python -m http.server 3000 --directory public` and open `http://localhost:3000`. The site uses standard HTML, CSS and JavaScript without a frontend build step. It contains seven dashboard views and a searchable library for the 21 deliverables. Views that depend on unavailable transaction inputs show the required source data.

Vercel and Netlify configuration publish `public/` without a build command.

## Reproduce the reporting pack

Download the two linked workbooks listed in the source register. Keep the originals outside the repository. Install Python dependencies and Graphviz (the `dot` executable), then run from the repository root.

```sh
python -m pip install -r requirements.txt
python scripts/profile.py /path/to/VELoop_Rewards_Data_01.xlsx /path/to/VELOOP_Simulated_User_Behavior_1000.xlsx /tmp/veloop-profile.json
python scripts/generate.py /tmp/veloop-profile.json
python scripts/diagrams.py
python scripts/executive.py /tmp/veloop-profile.json
cp docs/*.md public/reports/
```

Profile outputs use the behavior workbook's own user and session reference tables. Original and audit variants overlap and are reviewed separately. Numeric, date and category summaries are worksheet-level. The feasibility worksheet records missing inputs for proposed reward, wallet, payout and referral metrics.

## Structure

- `public/` contains the deployable site and download pack.
- `docs/` contains source Markdown for the narrative reports.
- `scripts/model.py` and `scripts/kpis.psv` contain proposed contracts.
- `scripts/` includes profiling and artifact generation.
- [Consolidated report](docs/21-final-report.md) indexes the work.
