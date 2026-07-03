from flask import Flask, render_template, jsonify, request
from datetime import datetime
from database import Database

app = Flask(__name__)

db = Database()
db.connect()


def get_dashboard_data(work_period_id=None):
    # Unpack the display name context along with timestamps
    start_date, end_date, display_name = db.get_work_period_dates(work_period_id)
    refunds = db.get_refunds(start_date, end_date)
    
    return {
        "company": "Ghannaway Tech Systems",
        "generated_at": datetime.now().strftime("%d %b %Y %H:%M:%S"),
        
        "work_period_context": {
            "id": work_period_id or "Active",
            "display_name": display_name,
            "start": start_date.strftime("%Y-%m-%d %H:%M:%S") if hasattr(start_date, "strftime") else str(start_date),
            "end": end_date.strftime("%Y-%m-%d %H:%M:%S") if hasattr(end_date, "strftime") else str(end_date)
        },
        
        "total_sales": db.get_total_sales(start_date, end_date),
        "ticket_count": db.get_ticket_count(start_date, end_date),
        "refund_total": refunds.get("RefundTotal", 0),
        "refund_count": refunds.get("RefundCount", 0),
        
        "payments": db.get_payment_totals(start_date, end_date),
        "users": db.get_users_sales(start_date, end_date),
        "products": db.get_top_products(start_date, end_date),
        "hourly": db.get_hourly_sales(start_date, end_date),
        "ticket_types": db.get_ticket_types(start_date, end_date)
    }


@app.route("/")
def dashboard():
    wp_id = request.args.get("work_period_id")
    custom_start = request.args.get("start_date")
    custom_end = request.args.get("end_date")
    
    if custom_start and custom_end:
        # Override lookups if a explicit custom datetime range filter is requested
        # Format from HTML datetime-local is: 'YYYY-MM-DDTHH:MM' -> replace T with space
        start_date = datetime.strptime(custom_start.replace("T", " "), "%Y-%m-%d %H:%M")
        end_date = datetime.strptime(custom_end.replace("T", " "), "%Y-%m-%d %H:%M")
        
        refunds = db.get_refunds(start_date, end_date)
        data = {
            "company": "Ghannaway Tech Systems",
            "generated_at": datetime.now().strftime("%d %b %Y %H:%M:%S"),
            "work_period_context": {
                "id": "Custom Range",
                "display_name": "Custom Range Filter Mode",
                "start": start_date.strftime("%Y-%m-%d %H:%M:%S"),
                "end": end_date.strftime("%Y-%m-%d %H:%M:%S")
            },
            "total_sales": db.get_total_sales(start_date, end_date),
            "ticket_count": db.get_ticket_count(start_date, end_date),
            "refund_total": refunds.get("RefundTotal", 0),
            "refund_count": refunds.get("RefundCount", 0),
            "payments": db.get_payment_totals(start_date, end_date),
            "users": db.get_users_sales(start_date, end_date),
            "products": db.get_top_products(start_date, end_date),
            "hourly": db.get_hourly_sales(start_date, end_date),
            "ticket_types": db.get_ticket_types(start_date, end_date)
        }
    else:
        # Fallback to standard WorkPeriod mode
        data = get_dashboard_data(work_period_id=wp_id)
        
    work_periods_list = db.get_work_periods()
    return render_template("report.html", work_periods=work_periods_list, **data)


@app.route("/api/dashboard")
def dashboard_api():
    wp_id = request.args.get("work_period_id")
    return jsonify(get_dashboard_data(work_period_id=wp_id))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)