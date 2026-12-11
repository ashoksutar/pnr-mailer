# pnr-mailer

Get your train **PNR status by email every day**, automatically. Runs on GitHub Actions, so there is no server to maintain.

- Fetches PNR status from the IRCTC API on RapidAPI
- Sends the result to your inbox via Gmail SMTP
- Runs daily at **9:00 AM IST** (`30 3 * * *` UTC), or on demand from the Actions tab

## How it works

```
GitHub Actions (cron) -> Python script -> RapidAPI IRCTC -> Gmail SMTP -> your inbox
```

## Requirements

- A GitHub account
- A [RapidAPI](https://rapidapi.com) account subscribed to an IRCTC PNR status API (the free tier is enough)
- A Gmail account with **2-Step Verification** enabled, to create an App Password
- Python 3.10+ (only needed for local testing)

## Setup

### 1. Get the code

```bash
git clone https://github.com/ashoksutar/pnr-mailer.git
cd pnr-mailer
```

Or fork the repo and work from your fork.

### 2. Create a Gmail App Password

1. Go to your Google Account > **Security** > **2-Step Verification** (turn it on).
2. Open **App passwords**, create one named `pnr-mailer`.
3. Copy the 16-character password. Do not use your normal Gmail password.

### 3. Get your RapidAPI key

1. Subscribe to the IRCTC PNR status API on RapidAPI.
2. Copy your key from the API playground (`X-RapidAPI-Key`).

### 4. Add GitHub Secrets

In your repo go to **Settings > Secrets and variables > Actions > New repository secret** and add:

| Secret | Description |
|---|---|
| `RAPIDAPI_KEY` | Your RapidAPI key |
| `PNR_NUMBER` | The 10-digit PNR to track |
| `GMAIL_USER` | Gmail address used to send |
| `GMAIL_APP_PASSWORD` | The 16-character App Password |
| `RECIPIENT_EMAIL` | Where the status email is delivered |

> Secret names must match what your script and workflow read. Adjust the table if yours differ.

### 5. Enable the workflow

The workflow lives at `.github/workflows/pnr-mailer.yml`:

```yaml
name: PNR Mailer

on:
  schedule:
    - cron: "30 3 * * *"   # 9:00 AM IST
  workflow_dispatch:        # manual run button

jobs:
  send-status:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install -r requirements.txt
      - run: python main.py
        env:
          RAPIDAPI_KEY: ${{ secrets.RAPIDAPI_KEY }}
          PNR_NUMBER: ${{ secrets.PNR_NUMBER }}
          GMAIL_USER: ${{ secrets.GMAIL_USER }}
          GMAIL_APP_PASSWORD: ${{ secrets.GMAIL_APP_PASSWORD }}
          RECIPIENT_EMAIL: ${{ secrets.RECIPIENT_EMAIL }}
```

### 6. Test it

1. Open the **Actions** tab > **PNR Mailer** > **Run workflow**.
2. Wait for the run to finish (green check).
3. Check your inbox (and spam folder) for the status email.

## Run locally (optional)

```bash
pip install -r requirements.txt

export RAPIDAPI_KEY="your_key"
export PNR_NUMBER="1234567890"
export GMAIL_USER="you@gmail.com"
export GMAIL_APP_PASSWORD="xxxxxxxxxxxxxxxx"
export RECIPIENT_EMAIL="you@gmail.com"

python main.py
```

## Changing the schedule

Edit the `cron` line in the workflow. GitHub cron uses **UTC**.

| Time (IST) | Cron (UTC) |
|---|---|
| 6:00 AM | `30 0 * * *` |
| 9:00 AM | `30 3 * * *` |
| 6:00 PM | `30 12 * * *` |

Scheduled runs can be delayed by a few minutes during busy periods on GitHub.

## Troubleshooting

- **No email arrives:** check spam, then open the failed run's logs in the Actions tab.
- **SMTP authentication error:** you are likely using your normal password. Use an App Password.
- **API 401/403:** the RapidAPI key is wrong or you are not subscribed to the API.
- **API 429:** you hit the free-tier rate limit.
- **Scheduled run never fires:** GitHub disables scheduled workflows after 60 days of repo inactivity. Push a commit or re-enable the workflow.

## Security

- Never commit API keys or passwords. Use GitHub Secrets only.
- Keep the repo private if the PNR or email addresses are sensitive.
- Revoke the Gmail App Password if it is ever exposed.

## License

MIT (add a `LICENSE` file if you want to open-source it).
