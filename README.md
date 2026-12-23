# SambaPOS Reporter Matrix

SambaPOS Reporter Matrix is a SQL Server reporting application for SambaPOS data. It provides a responsive Flask dashboard, work-period and custom-date filtering, sales and payment summaries, cashier and product breakdowns, and printable or email-ready HTML reports.

## Features

- View an active or historical SambaPOS work period
- Filter reports by custom start and end date/time
- Review:
  - Total sales and ticket count
  - Refund totals and refund count
  - Average basket value
  - Hourly sales
  - Payment methods
  - Cashier sales
  - Top products
  - Ticket types
- Generate a standalone HTML report
- Send report HTML files by SMTP email
- Export the dashboard to PDF through the browser print dialog
- Run through Windows batch files for report automation

## Prerequisites

- Windows with SambaPOS and SQL Server/SQL Express
- Python 3.9 or newer
- Microsoft ODBC Driver 17 for SQL Server
- SambaPOS database tables, including `WorkPeriods`, `Tickets`, `Payments`, and `Orders`
- Network access from the reporting machine to the SambaPOS SQL Server

Install the Python dependencies:

```powershell
py -m pip install -r requirements.txt
```

## Configuration

Copy `config.example.json` to `config.json`, then update it for your environment:

```powershell
Copy-Item config.example.json config.json
```

`config.json` is excluded from Git, so credentials should not be committed.

```json
{
  "database": {
    "driver": "ODBC Driver 17 for SQL Server",
    "server": "SERVER_NAME\\INSTANCE",
    "database": "SAMBADATABASE",
    "username": "report_user",
    "password": "replace-with-a-database-password",
    "trusted_connection": false
  },
  "report": {
    "company_name": "Your Company",
    "currency": "KES",
    "output_folder": "reports",
    "template_folder": "templates",
    "logo": "static/logo.png",
    "timezone": "Africa/Nairobi"
  },
  "email": {
    "enabled": false,
    "smtp_server": "smtp.example.com",
    "smtp_port": 587,
    "use_tls": true,
    "sender_name": "SambaPOS Reports",
    "sender_email": "reports@example.com",
    "sender_password": "replace-with-an-app-password",
    "recipients": [
      "manager@example.com"
    ]
  },
  "dashboard": {
    "enabled": true,
    "host": "0.0.0.0",
    "port": 5000
  },
  "schedule": {
    "daily_report_time": "23:59",
    "auto_send_email": true,
    "auto_generate_pdf": true,
    "auto_generate_html": true
  },
  "logging": {
    "level": "INFO",
    "log_file": "logs/report.log"
  }
}
```

For Windows authentication, set `"trusted_connection": true` and remove or leave the `username` and `password` values empty.

For SMTP:

- Use an SMTP/app password rather than an account login password.
- Gmail and other providers may require an app password or application-specific SMTP credentials.
- Set `"enabled": false` while testing if email delivery is not required.

## Run the Dashboard

From the project directory:

```powershell
py server.py
```

Open:

```text
http://localhost:5000
```

To access the dashboard from another device on the network, use the server machine's IP address and port:

```text
http://SERVER_IP:5000
```

Allow port `5000` through the Windows Firewall if remote access is required. Do not expose the dashboard to the public internet without adding authentication and HTTPS.

### Dashboard Filters

- Select a work period to load that shift's sales data.
- Enter a start and end date/time, then select **Apply**, to run a custom range report.
- Select **Export to PDF** or use the browser print dialog to print or save the dashboard as PDF.

The dashboard API is available at:

```text
GET /api/dashboard
GET /api/dashboard?work_period_id=WORK_PERIOD_ID
```

## Generate and Email a Report

Run:

```powershell
py report.py
```

The HTML report is written to the configured `output_folder`, normally `reports/`, and attached to an email when email delivery is enabled.

On Windows, `Run_Ghannaway_Reports.bat`:

- Starts the Python reporting engine
- Redirects output to `logs/report.log`
- Reports success or failure in a console window

`WatchFolder.bat` monitors a configured SambaPOS database-backup folder for `.zip` files and can trigger `Run_Ghannaway_Reports.bat` for newly detected backups. Before using it, update `WATCH` and `SCRIPT` to paths that exist on the reporting machine.

## Project Structure

```text
server.py             Flask dashboard and dashboard API
database.py           SQL Server queries and report calculations
templates/report.html Jinja HTML dashboard template
htmlreport.py         Standalone HTML report builder
report.py             HTML report and email workflow
emailer.py            SMTP report attachment delivery
Run_Ghannaway_Reports.bat Windows report launcher
WatchFolder.bat       Optional backup-folder watcher
config.json           Local environment-specific configuration
requirements.txt      Python dependencies
reports/              Generated HTML reports
logs/                 Report logs
static/               Static browser assets
```

## Troubleshooting

### `pyodbc.InterfaceError` or SQL Server connection failure

- Confirm SQL Server is running and accepts remote connections.
- Verify the server name and instance syntax.
- Confirm that TCP/IP or Named Pipes is enabled as appropriate.
- Install Microsoft ODBC Driver 17 for SQL Server.
- Confirm that the database user has read access to the SambaPOS tables.

### `Could not open config.json`

Run commands from the project directory. The application reads `config.json` relative to the current working directory.

### Port 5000 is unavailable

Change `dashboard.port` in `config.json`, then restart `server.py`. If another process uses the port, choose an unused port.

### Email delivery fails

- Set `"enabled": true`.
- Verify SMTP host and port.
- Enable TLS when required.
- Use an app password for the SMTP account.
- Confirm the recipient addresses are valid.

## Security

- Do not commit `config.json`, database passwords, SMTP passwords, or generated reports containing business data.
- Rotate any credentials that have already been committed.
- Use a dedicated read-only SQL account for reporting.
- Restrict the dashboard and database network access to trusted hosts.
- The repository template does not provide HTTPS or production authentication.
