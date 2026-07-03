import os
import traceback
from datetime import datetime

from database import Database
from htmlreport import HtmlReport
from emailer import Emailer


class ReportEngine:

    def __init__(self):

        self.db = Database()
        self.html = HtmlReport()
        self.email = Emailer()

    def create_report_data(self):

        print("Loading data from SQL Server...")

        total_sales = self.db.get_total_sales_today()
        ticket_count = self.db.get_ticket_count_today()

        refunds = self.db.get_refunds()

        refund_total = 0

        if refunds:
            refund_total = refunds.get("RefundTotal", 0)

        data = {

            "date": datetime.now(),

            "total_sales": total_sales,

            "ticket_count": ticket_count,

            "refund_total": refund_total,

            "payments": self.db.get_payment_totals(),

            "users": self.db.get_users_sales(),

            "products": self.db.get_top_products(),

            "hourly": self.db.get_hourly_sales()

        }

        return data

    def run(self):

        try:

            print("=====================================")
            print("Ghannaway Reporting Engine")
            print("=====================================")

            self.db.connect()

            report_data = self.create_report_data()

            html_file = self.html.build(report_data)

            print()

            print("HTML Report")

            print(html_file)

            self.email.send_report(html_file)

            self.db.close()

            print()

            print("Completed Successfully.")

        except Exception as ex:

            print()

            print("ERROR")

            print(ex)

            print()

            traceback.print_exc()

            try:
                self.db.close()
            except:
                pass


if __name__ == "__main__":

    ReportEngine().run()