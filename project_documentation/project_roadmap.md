# Project Roadmap and Delivery Status

## Completed work

1. Reviewed the supplied technical assessment and extracted its requirements.
2. Profiled the four source workbooks and documented data quality, keys, dates, and analysis rules.
3. Prepared a relational schema, data import script, and validation queries.
4. Wrote six SQL assessment queries and prepared result exports.
5. Compared assessment outputs with independent calculations.
6. Built a local interactive dashboard with separate HTML, CSS, JavaScript, and data assets.
7. Produced an executed research-style notebook, figures, result tables, and a submission PDF.

```mermaid
flowchart LR
    A[Source workbooks] --> B[Quality checks]
    B --> C[SQL and independent validation]
    B --> D[Research notebook]
    C --> E[Assessment PDF]
    D --> F[Figures and tables]
    B --> G[Interactive local dashboard]
    F --> E
    G -. publish and add public URL .-> H[Hosted dashboard]
    C -. execute on target server .-> I[PostgreSQL evidence]
    G -. native report follow-up .-> J[Power BI PBIX]
```

## Remaining follow-up

- Build and validate a native Power BI `.pbix` report.
- Execute the PostgreSQL scripts against a configured PostgreSQL database and record the run.
- Publish the dashboard through an approved hosting or Power BI workflow and add the resulting public URL to the submission materials.

## Environment and delivery notes

- PostgreSQL was unavailable for local execution in this environment. SQLite was used for local validation; PostgreSQL schema and query files remain the intended database deliverables.
- The local HTML dashboard is a fallback deliverable. No native `.pbix` file or public dashboard URL is claimed.
- The dataset is a small, closed historical assessment sample. The analysis is descriptive and exploratory and requires external validation before operational use.

For detailed task status, see the [acceptance checklist](acceptance_checklist.md). For the assessment expectations, see [assessment requirements](assessment_requirements.md).
