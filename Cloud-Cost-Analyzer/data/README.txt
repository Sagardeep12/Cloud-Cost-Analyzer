Cloud Usage and Cost Analyzer - Sample Dataset Pack

All records in this pack are synthetic and created for academic/demo use.
They are not actual customer bills and are not connected to AWS, Azure, or GCP accounts.

Files:
- billing_accounts.csv: cloud billing accounts (primary key: account_id)
- services.csv: service catalog (primary key: service_id)
- resources.csv: resources; links to billing_accounts and services
- daily_charges.csv: daily usage, utilization and cost records; links to resources
- team_budgets.csv: monthly budgets by team

Suggested relationships:
resources.account_id -> billing_accounts.account_id
resources.service_id -> services.service_id
daily_charges.resource_id -> resources.resource_id

Currency: USD. Dates: 2026-11-01 through 2026-11-30.
