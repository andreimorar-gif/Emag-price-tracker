# eMAG Price Tracker
A Python app that tracks eMAG product prices twice a day, saves every price it sees,
and emails you when a price goes up or down, or reaches a target price you set.

## Technologies

- **Python**
- **Microsoft SQL Server Express** (T-SQL), connected with **pyodbc** and **ODBC Driver 18 for SQL Server**
- **Amazon SES** (through **boto3**) for email alerts, with an **AWS IAM** user that only has SES access
- **requests** + **BeautifulSoup** to read the product data from eMAG's pages (JSON-LD)
- **APScheduler** to run the checks at fixed times
- **python-dotenv** for settings and keys
- **pytest** for the tests
## How it works

1. You add a product link with `add`. Only the link is saved at first.
2. At every check, the app downloads the product page and reads the price, name, seller
   and stock status from the page's JSON-LD block.
3. Every check is saved in `price_history`, even when the price didn't change.
4. Alerts:
   - **without a target price:** an email on every price change, up or down
     ("Price increase" / "Price decrease", with the old price, the new price and the % change)
   - **with `--target`:** an email only when the price reaches the target or goes below it
5. If SES isn't set up, alerts are printed in the terminal instead of emailed.

## Setup

### 1. Python

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. SQL Server

1. Install **SQL Server Express**, **ODBC Driver 18 for SQL Server** and **SSMS**.
2. In SSMS, create the two databases:
   ```sql
   CREATE DATABASE EmagTracker;
   CREATE DATABASE EmagTrackerTest;
   ```
   The tables are created automatically the first time the app runs.

### 3. Settings

Copy `.env.example` to `.env` (in the project root, next to `main.py`) and fill it in.
`.env` holds your keys and is in `.gitignore`, so it's never committed.

```
DB_CONNECTION_STRING=DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost\SQLEXPRESS;DATABASE=EmagTracker;Trusted_Connection=yes;TrustServerCertificate=yes;
TEST_DB_CONNECTION_STRING=DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost\SQLEXPRESS;DATABASE=EmagTrackerTest;Trusted_Connection=yes;TrustServerCertificate=yes;

SES_SENDER=
AWS_REGION=eu-north-1
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
```

Leave `SES_SENDER` empty to get alerts in the terminal instead of by email.

### 4. Email alerts (Amazon SES)

1. In the AWS console, select the same region as `AWS_REGION` (here `eu-north-1`, Stockholm).
2. **SES → Identities → Create identity → Email address**, then click the link in the verification email.
   New accounts are in sandbox mode: SES only sends to and from verified addresses.
3. **IAM → IAM users → Create user**, with **Attach policies directly → AmazonSESFullAccess**.
4. Open the user, then **Security credentials → Create access key → Local code**.
   Copy both keys into `.env`.
5. Put your verified address in `SES_SENDER`.

Note: The emails may land in spam.

## Usage

To see every command and what it does:
 ```bash
 python main.py --help
 ```

## Tests

```bash
python -m pytest
```
The database tests use the `EmagTrackerTest` database and are skipped if `TEST_DB_CONNECTION_STRING` isn't set.

## TODO

- [ ] **Web page with browser notifications**
  - a small website where you can add and remove tracked products, without the command line
  - a page that shows each product's price history
  - browser push notifications as a second alert channel, next to email
- [ ] Run on a server so checks happen even when the computer is off