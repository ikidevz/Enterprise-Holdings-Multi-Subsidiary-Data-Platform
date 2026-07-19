# Enterprise Holdings — Multi-Subsidiary Data Platform

![Snowflake](https://img.shields.io/badge/Warehouse-Snowflake-29B5E8?logo=snowflake&logoColor=white)
![dbt](https://img.shields.io/badge/Transformation-dbt-FF694B?logo=dbt&logoColor=white)
![Airflow](https://img.shields.io/badge/Orchestration-Airflow-017CEE?logo=apacheairflow&logoColor=white)
![Python](https://img.shields.io/badge/Language-Python-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Dashboards-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-informational)

**A fully idempotent, end-to-end enterprise data platform for a 10-subsidiary Philippine-style conglomerate — from synthetic source data to executive dashboards.**

> Retail · Logistics · Financial Services · Industrials · Real Estate · Energy & Power · Water Utilities · Telecommunications · Hospitality · Insurance — one consolidated Snowflake warehouse, one dbt project, one Airflow DAG, one Streamlit app.

![Banner](assets/image.png)

## At a Glance

|                             |                                                                                                                               |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| **Subsidiaries**            | 10, across 10 distinct industries                                                                                             |
| **Bronze tables**           | 20 (master + transactional entity per subsidiary)                                                                             |
| **dbt models**              | 20 staging + 11 integration (Data Vault) + 15 marts (7 dims, 8 facts)                                                         |
| **Orchestration**           | 1 Airflow DAG, 12 tasks, generate → seed → load → transform → test                                                            |
| **Data Science**            | 13 notebooks — segmentation, churn, risk, forecasting (2 subsidiaries), association rules, recommendations, anomaly detection |
| **Dashboards**              | 12 Streamlit pages — group exec view + 10 subsidiary views + DS insights (6 tabs)                                             |
| **Tests**                   | `unique` / `not_null` / `accepted_values` / `relationships` across every layer                                                |
| **Real bugs found & fixed** | 8 (see [below](#engineering-decisions-worth-reading-bugs-found--fixed-along-the-way))                                         |

## Skills Demonstrated

`Data Modeling (Kimball + Data Vault 2.0)` · `Idempotent Pipeline Design` · `dbt (incremental models, snapshots, tests, packages)` · `Airflow (TaskFlow API)` · `Snowflake (COPY INTO, MERGE, RBAC, freshness)` · `Data Quality Engineering (Great Expectations + dbt tests)` · `Machine Learning (classification, clustering, association rules, forecasting)` · `BI/Dashboarding (Streamlit + Plotly)` · `Debugging Silent Data Bugs` (the section every recruiter should actually read)

---

## Table of Contents

- [Why This Project](#why-this-project)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Repo Structure](#repo-structure)
- [The Group: Enterprise Holdings](#the-group-solano-consolidated-holdings)
- [Data Model](#data-model)
- [Idempotency, End to End](#idempotency-end-to-end)
- [Design Tradeoffs & Scale](#design-tradeoffs--scale)
- [Data Science Layer](#data-science-layer)
- [Dashboards](#dashboards)
- [Data Quality & Testing](#data-quality--testing)
- [Getting Started](#getting-started)
- [Engineering Decisions Worth Reading](#engineering-decisions-worth-reading-bugs-found--fixed-along-the-way)
- [Documentation Index](#documentation-index)
- [Roadmap](#roadmap)

---

## Why This Project

Most portfolio data platforms are a single retailer with a `fct_sales` table and a Kimball star schema copy-pasted from a tutorial. This one is different on purpose:

- **10 subsidiaries across 10 different industries** under one holding company — retail, logistics, banking, manufacturing, real estate, power, water, telecom, hospitality, and insurance — each with a genuinely different data shape (recurring billing vs. one-off transactions vs. long-lived contracts).
- **Idempotency is the design constraint, not an afterthought.** Every layer — ingestion, staging, Data Vault integration, marts — is built so reruns, retries, and backfills converge to the same state instead of duplicating or corrupting data.
- **A real conformed dimension, not a fake one.** `dim_customer` genuinely resolves across 7 of the 10 subsidiaries via a Data Vault hub, not just the one subsidiary that happened to have a customer table.
- **It's been debugged, not just built.** Several non-obvious bugs were found and fixed during development — see [Engineering Decisions Worth Reading](#engineering-decisions-worth-reading-bugs-found--fixed-along-the-way) below. That's the part worth talking about in an interview.

---

## Architecture

```mermaid
flowchart TD
    A["Subsidiary Source Systems<br/>10 subsidiaries, 20 CSV feeds"] -->|"generate_sub_a.py ... generate_sub_j.py<br/>(synthetic data, pandas-based)"| B["Bronze<br/>Snowflake, raw + immutable, append-only"]
    B -->|"load_bronze.py — control-table-driven COPY INTO<br/>(FULL vs INCREMENTAL from control.ingestion_config)"| C["Staging<br/>dbt incremental + merge, 20 models"]
    C -->|"dedup on (subsidiary_code, natural_key)<br/>row_number() window"| D["Integration<br/>Data Vault 2.0 — hubs, links, hash-diff satellites"]
    D -->|"hub_customer conforms 7 subsidiaries<br/>hub_billing_account conforms 3"| E["Marts<br/>Kimball star schema — 7 dims, 8 facts"]
    E -->|"every fact carries a real, resolvable<br/>customer_key or billing_account_key"| F["Streamlit<br/>12 pages: group + per-subsidiary"]
    E --> G["Data Science<br/>13 notebooks: segmentation, churn,<br/>risk, forecasting, recommendations,<br/>anomaly detection"]
    E --> H["Great Expectations<br/>+ control.pipeline_runs<br/>(freshness signal)"]

    style A fill:#eef2ff,stroke:#4f46e5
    style B fill:#fef3c7,stroke:#d97706
    style C fill:#dcfce7,stroke:#16a34a
    style D fill:#dbeafe,stroke:#2563eb
    style E fill:#fce7f3,stroke:#db2777
    style F fill:#f3e8ff,stroke:#9333ea
    style G fill:#f3e8ff,stroke:#9333ea
    style H fill:#f3e8ff,stroke:#9333ea
```

Orchestrated end to end by one Airflow DAG (`multi_subsidiary_enterprise_holdings_dw`): generate → seed → init Snowflake → load Bronze → metadata ingestion → `dbt deps` → `dbt seed` → `dbt run --select staging` → `dbt snapshot` → `dbt run --select integration` → `dbt run --select marts` → `dbt test`.

---

## Tech Stack

| Layer            | Tools                                                                                     |
| ---------------- | ----------------------------------------------------------------------------------------- |
| Warehouse        | Snowflake                                                                                 |
| Orchestration    | Apache Airflow (TaskFlow API)                                                             |
| Transformation   | dbt Core (`dbt_utils`, `dbt_expectations`)                                                |
| Data Quality     | Great Expectations + dbt tests (`unique`, `not_null`, `relationships`, `accepted_values`) |
| Synthetic Data   | Python + pandas + Faker                                                                   |
| Data Science     | scikit-learn, MLxtend, Statsmodels, MLflow                                                |
| Dashboards       | Streamlit + Plotly                                                                        |
| Modeling Pattern | Medallion (Bronze/Staging/Marts) + Data Vault 2.0 (Integration) + Kimball (Marts)         |

---

## Repo Structure

```
schi-enterprise-data-platform/
├── scripts/                  # Python: generators, loaders, init, metadata ingestion
├── dags/                     # Airflow DAG
├── dbt/
│   ├── dbt_project.yml
│   ├── packages.yml
│   ├── profiles.yml
│   ├── macros/generate_schema_name.sql
│   ├── seeds/                # subsidiary reference + FX rates
│   ├── models/
│   │   ├── staging/          # 20 models + sources.yml + schema.yml
│   │   ├── integration/      # hubs, satellites, links + schema.yml
│   │   └── marts/            # 7 dims, 8 facts, features + schema.yml
│   └── snapshots/
├── great_expectations/
│   └── expectations/         # bronze_checkpoint.py, gold_checkpoint.py
├── data_science/
│   ├── notebooks/            # 13 notebooks
│   └── src/                  # features, models, scoring
└── streamlit_app/
    ├── Home.py
    └── pages/                # 12 pages
```

---

## The Group: Enterprise Holdings

| Subsidiary | Sector              | Master Entity | Transactional Entity |
| ---------- | ------------------- | ------------- | -------------------- |
| SUB_A      | Retail              | Customers     | Sales transactions   |
| SUB_B      | Logistics & Freight | Clients       | Shipments            |
| SUB_C      | Financial Services  | Borrowers     | Loan accounts        |
| SUB_D      | Industrials         | Customers     | Sales orders         |
| SUB_E      | Real Estate         | Tenants       | Lease contracts      |
| SUB_F      | Energy & Power      | Accounts      | Energy billing       |
| SUB_G      | Water Utilities     | Accounts      | Water billing        |
| SUB_H      | Telecommunications  | Subscribers   | Usage/billing        |
| SUB_I      | Hospitality         | Guests        | Hotel bookings       |
| SUB_J      | Insurance           | Policyholders | Policies             |

Every subsidiary follows the same **master + transaction** pattern — 20 Bronze tables total, all provisioned and seeded idempotently via a single control table (`control.ingestion_config`).

---

## Data Model

- **Conformed `dim_customer`**: a Data Vault hub (`hub_customer`) unions the natural keys of all 7 customer-bearing subsidiaries (shopper, client, borrower, SAP customer, tenant, guest, policyholder). A hash-diff satellite tracks attribute history as SCD2, exposed as one dimension with subsidiary-specific attributes (credit score, loyalty tier, occupation, etc.) carried as nullable "junk dimension" columns.
- **`dim_billing_account`**: a parallel conformed dimension for the three recurring-billing subsidiaries (Energy/Water/Telco), deliberately kept separate from `dim_customer` since a utility account isn't the same kind of entity as a retail shopper.
- **`fct_recurring_billing`**: one shared fact grain across SUB_F/G/H — a real example of a Kimball "merged fact" pattern for structurally similar businesses in different industries.
- **`fct_group_consolidated`**: the cross-subsidiary rollup every executive dashboard and every cross-sell data science notebook depends on — and the fact table that exposed the platform's most instructive bug (see below).

---

## Idempotency, End to End

| Layer         | Mechanism                                                                                                                                                         |
| ------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Bronze        | `COPY INTO` with stable, deterministic file names (native Snowflake load-history dedup); `FULL` sources truncate-and-reload, `INCREMENTAL` sources never truncate |
| Staging       | dbt `incremental` + `merge`, deduped via `row_number()` over `(subsidiary_code, natural_key)`                                                                     |
| Integration   | Hubs/links insert-only-on-new-key (`not exists` guard); satellites use hash-diff comparison — a rerun with no changes is a true no-op                             |
| Marts         | Every fact merges on its natural grain (e.g. `(subsidiary_code, billing_account_key, billing_period)`), never plain-appends                                       |
| Orchestration | Every Airflow task is a pure function of its logical date — safe to retry, safe to backfill, no special-cased "backfill mode"                                     |

---

## Design Tradeoffs & Scale

Honest answers to the questions a senior engineer asks first:

**Scale.** This is portfolio-scale, not production-scale, by design — synthetic data volumes run roughly 500–4,000 rows per Bronze table (~40K rows total across 20 tables). That's intentionally small enough to iterate on quickly and cheap enough to run on Snowflake's free tier, but every pattern used (control-table-driven loads, `MERGE`-based incrementals, Data Vault hubs/satellites) is the same pattern used at real scale — the row counts change, the architecture doesn't. Scaling this to millions of rows per table would mean revisiting warehouse sizing and clustering keys, not the pipeline design.

**Warehouse sizing & cost.** `portfolio_wh` is provisioned `X-SMALL` with `AUTO_SUSPEND=60`/`AUTO_RESUME=TRUE` (Data Engineering Blueprint §2) — it suspends within a minute of idling, so cost stays near-zero between DAG runs. At this data volume there's no case for a bigger warehouse; the honest note is that `X-SMALL` was chosen for cost, not benchmarked against alternatives.

**Why Data Vault for Integration, not straight-to-Kimball.** Ten subsidiaries means ten different notions of "customer" (shopper, borrower, tenant, guest, policyholder...). A hub/satellite/link model lets each subsidiary's natural key get conformed into one `dim_customer` independently and auditable — you can always trace a conformed customer back to which subsidiary's record it came from. Straight-to-Kimball would have been faster to build for a single-subsidiary project, but doesn't hold up once "what does 'customer' even mean here" stops having one answer — which is exactly the situation this platform's earlier `hub_customer` bug (see below) came from getting that judgment wrong the first time.

**Why `MERGE`-based batch idempotency, not CDC/streaming.** Every subsidiary source in this platform is naturally batch (daily billing cycles, nightly order exports) — there's no sub-hour freshness requirement anywhere in the business case, so a Kafka/CDC layer would add real operational complexity (a broker to run, offsets to manage, schema evolution across a stream) for a freshness improvement nothing here actually needs. The Media/Publishing/Entertainment conglomerate concept (see Documentation Index) is where that tradeoff flips — clickstream-scale event data is the case where streaming ingestion earns its complexity.

**Why dbt over stored procedures / raw Python transforms.** Version-controlled SQL, built-in lineage (`dbt docs`), and tests-as-config (`schema.yml`) are worth the learning curve for a project with 20+ models and 3 layers — the `relationships` tests specifically (§Engineering Decisions below) are what caught real bugs a hand-rolled Python transform layer would have hidden.

---

## Data Science Layer

13 notebooks, all reading from Gold marts only, all writing back through one idempotent `MERGE`-based scoring function:

1. Customer segmentation (group-wide + per-subsidiary clustering)
2. Cross-sector association rules (bancassurance-style cross-sell signals)
3. A/B testing framework
4. Loan risk scoring (SUB_C) — enriched with real borrower credit score / employment type
5. Shipment delay prediction (SUB_B)
6. Utility churn scoring (SUB_F/G/H) — one shared model, three sectors
7. Hotel demand forecasting (SUB_I) — with loyalty-tier segmentation
8. Insurance lapse risk & claims ratio (SUB_J) — enriched with policyholder occupation
9. Retail demand forecasting (SUB_A)
10. Industrial order-fulfillment risk (SUB_D) — enriched with customer industry / credit limit
11. Lease renewal likelihood (SUB_E) — label derived from a real repeat-lease signal, not a fabricated column
12. Cross-sector next-best-offer recommendations (item-based collaborative filtering)
13. Utility billing anomaly detection (SUB_F/G/H) — one shared IsolationForest model, three sectors

---

## Dashboards

12 Streamlit pages: a group executive Home (KPIs, sector rollup, YoY trend), a Group Overview (treemap, cross-sector customer overlap), 10 subsidiary-specific pages (5 KPIs, 2–3 charts, drill-down + CSV export each — several now chart their own ML model output: demand forecasts, fulfillment risk, renewal likelihood, billing anomalies), and a Data Science Insights page (6 tabs: segmentation, bundles, risk/forecast scores, model coverage, next-best-offer, anomaly detection). Access is scoped by role, backed by Snowflake row-access policies as the real security boundary.

---

## Data Quality & Testing

- **`dbt test`**: `unique`/`not_null` on every business key across staging, integration, and marts; `relationships` tests on every foreign key in every fact table (not just the primary key — this is what actually catches a broken join, not just a missing value).
- **`dbt source freshness`**: warns/errors if Bronze goes stale, independent of row-level quality checks.
- **Great Expectations**: `bronze_checkpoint.py` (row count, PK uniqueness, required columns) and `gold_checkpoint.py` (fact/dimension reconciliation), wired as blocking Airflow tasks.
- **`control.pipeline_runs`**: the single freshness signal every downstream consumer (Streamlit, dashboards) actually reads.

---

## Getting Started

```bash
# 1. Provision Snowflake (warehouse, database, 14 schemas, 20 Bronze tables, control tables)
python scripts/load_init_snowflake.py

# 2. Generate synthetic source data for all 10 subsidiaries
for sub in a b c d e f g h i j; do python scripts/generate_sub_${sub}.py; done
python scripts/generate_seeds.py --fallback

# 3. Load Bronze (control-table-driven)
python scripts/load_bronze.py

# 4. Run the dbt project
cd dbt && dbt deps && dbt seed --full-refresh && dbt run --select staging \
  && dbt snapshot && dbt run --select integration && dbt run --select marts && dbt test

# 5. Launch the dashboard
streamlit run streamlit_app/Home.py
```

Or run the whole thing as one Airflow DAG: `multi_subsidiary_enterprise_holdings_dw`.

---

## Engineering Decisions Worth Reading (bugs found & fixed along the way)

This is the part of the project actually worth discussing in an interview — not "I built a pipeline," but "I found and fixed these":

1. **`hub_customer` silently only conformed one subsidiary.** Its own code comment claimed it unioned 5 subsidiaries; the actual `SELECT` only ever read from `stg_sub_a_customers`. Every downstream cross-subsidiary link was silently matching nothing outside SUB_A. Fixed by actually unioning all 7 customer-bearing subsidiaries — and adding `relationships` dbt tests specifically so this class of bug fails loudly next time, not silently.
2. **Every fact table except `fct_sales` hard-coded `null as customer_key`.** This meant the cross-sector association-rules notebook and the customer-overlap dashboard section had been mining nothing, for months of "development," without a single error. Fixed by joining every fact to `dim_customer` via its real natural key.
3. **A missing `write_pandas` import** in the batch-scoring script — present in the call site, absent from the import list. Would have failed at runtime the first time it actually ran.
4. **Snowflake's uppercase-by-default column naming** would have broken every single query in the Streamlit app (`kpis['revenue']` vs. the actual `REVENUE` column returned) — fixed once, centrally, instead of per-page.
5. **A fabricated `_gold_refreshed_at` column** referenced in three places, never defined anywhere. Replaced with a proper `control.pipeline_runs` table populated by the DAG's final task.
6. **Column-count drift** between two subsidiaries' Bronze loader config and their actual schema (`FILE_META` said 11 columns, the table had 12) — would have broken `COPY INTO` silently on the next load.
7. **Two forecasting notebooks writing to the same shared table with a blind full-table overwrite.** Once a second subsidiary got its own demand-forecasting notebook, both notebooks wrote to `marts.demand_forecast` — and the naive "truncate and reload" writer used everywhere else would have let whichever notebook ran last silently erase the other subsidiary's forecast. Fixed by adding a scoped-refresh writer that deletes only its own subsidiary's rows before inserting.
8. **A model scored on a key that doesn't exist outside the staging layer.** The lease-renewal model was keyed on raw `tenant_id`, which is never exposed in `marts` — using its output from Streamlit would have meant breaking the "marts-only" rule all over again just to look up a tenant name. Rekeyed the whole model to `customer_key`, which the conformed dimension actually exposes.

None of these were caught by "looks right" — they were caught by tracing a value from the dashboard back to its source, which is the actual skill this project is meant to demonstrate.

---

## Snapshots

#### Airflow (Data Orcestration)

![Banner](assets/airflow.png)

#### Snowflake (Data Warehouse)

![Banner](assets/snowflake-1.png.png)

## Documentation Index

| Doc                                                                                               | Covers                                                                               |
| ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `Data_Engineering_BLUEPRINT.md`                                                                   | Snowflake provisioning, Bronze loader, full dbt project, Airflow DAG, GE checkpoints |
| `Data_Science_BLUEPRINT.md`                                                                       | Feature models, 13 notebooks, idempotent scoring                                     |
| `Streamlit_Dashboard_BLUEPRINT.md`                                                                | Full app code, all 12 pages                                                          |
| `Bronze_Source_Generators.md`                                                                     | Synthetic data generators for all 10 subsidiaries                                    |
| `SCHI_dbt_YAML_Configs.md`                                                                        | Consolidated sources.yml / schema.yml reference                                      |
| `_staging__sources.yml`, `_staging__schema.yml`, `_integration__schema.yml`, `_marts__schema.yml` | Standalone dbt YAML files                                                            |
| `dbt_project.yml`, `packages.yml`, `profiles.yml`, `generate_schema_name.sql`                     | dbt project configuration                                                            |

---

## License

MIT — use this as a portfolio reference, a starting point for your own multi-subsidiary platform, or a teaching example. Attribution appreciated, not required.

## Author's Note

Every number in this repo is synthetic (Faker-generated), and "Enterprise Holdings" is a fictional conglomerate — but the architecture, the idempotency contract, and the six bugs listed above are all real engineering decisions made and mistakes caught during a genuine build-then-audit process, not a one-shot generation. That process — build, then go back and check whether it actually works end to end — is the part of this repo worth being proud of.

---

_Built as an end-to-end portfolio project. Every layer — ingestion, transformation, orchestration, ML, and dashboards — was built with idempotency as a first-class requirement, not a nice-to-have._
