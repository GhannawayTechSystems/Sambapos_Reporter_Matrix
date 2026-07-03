# pipeline_runner.py
from database import Database
from flask_app import get_dashboard_data
from html_report import HtmlReport

if __name__ == "__main__":
    db = Database()
    db.connect()
    
    # 1. Fetch data for a specific work period or the currently running shift
    dashboard_payload = get_dashboard_data(work_period_id=None)
    all_shifts = db.get_work_periods()
    
    # 2. Build the decoupled offline view report
    reporter = HtmlReport()
    saved_path = reporter.build(dashboard_payload, work_periods_list=all_shifts)
    print(f"Standalone canvas report compiled successfully at: {saved_path}")
    
    db.close()