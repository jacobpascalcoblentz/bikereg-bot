# BikeReg B2C2 Registration Bot

A bot that monitors BikeReg daily for B2C2 team registrations in New England and posts notifications to Slack. Deployed via GitHub Actions.

## How It Works

1. **Daily via GitHub Actions**: Runs once per day at 10 AM ET
2. **Fetch events**: Query BikeReg for events in MA, CT, NH, VT, RI, ME in next 30 days
3. **Scrape registrations**: For each event, fetch the "Who's Registered" page
4. **Filter for B2C2**: Find registrations where Team contains "B2C2"
5. **Track seen**: Use a JSON file in the repo to avoid duplicate notifications
6. **Post to Slack**: Send webhook message for new registrations

## Setup

### 1. Create Slack Webhook

1. Go to https://api.slack.com/apps
2. Click "Create New App" → "From scratch"
3. Name it "BikeReg Bot", select your workspace
4. Go to "Incoming Webhooks" → Toggle "Activate"
5. Click "Add New Webhook to Workspace"
6. Select the channel to post to (e.g., #racing)
7. Copy the webhook URL

### 2. Configure GitHub Repository

1. Go to Settings → Secrets and variables → Actions
2. Click "New repository secret"
   - Name: `SLACK_WEBHOOK_URL`
   - Value: Your webhook URL from step 1

### 3. Deploy

1. Push this code to the repository
2. The workflow runs daily at 10 AM ET
3. Use "Actions" tab → "Run workflow" to test manually

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run with your webhook URL
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/... python -m src.main
```

## File Structure

```
bikereg-bot/
├── .github/workflows/
│   └── check-registrations.yml   # Daily scheduled workflow
├── src/
│   ├── __init__.py
│   ├── main.py                   # Entry point
│   ├── bikereg.py                # BikeReg scraping
│   ├── slack.py                  # Slack webhook
│   └── storage.py                # Track posted registrations
├── data/
│   └── seen_registrations.json   # Persisted state
├── requirements.txt
└── README.md
```
