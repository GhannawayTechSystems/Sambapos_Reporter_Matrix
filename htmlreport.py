from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from datetime import datetime
import json
import os


class HtmlReport:

    def __init__(self):
        with open("config.json", "r", encoding="utf-8") as f:
            self.config = json.load(f)

        self.company = self.config["report"]["company_name"]
        self.currency = self.config["report"]["currency"]
        self.output = self.config["report"]["output_folder"]
        self.template = self.config["report"]["template_folder"]

        Path(self.output).mkdir(exist_ok=True)

        env = Environment(loader=FileSystemLoader(self.template))
        self.template_file = env.get_template("report.html")

    def money(self, value):
        if value is None:
            value = 0
        return f"{self.currency} {value:,.2f}"

    def build(self, data, work_periods_list=None):
        """
        Renders the cross-device template file with contextual 
        WorkPeriod properties and historical switch elements.
        """
        # Isolate the work period identifier for the generated file naming strategy
        wp_ctx = data.get("work_period_context", {})
        wp_id_clean = str(wp_ctx.get("id", "active")).replace(" ", "_")
        
        filename = f"report_WP_{wp_id_clean}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        output_file = os.path.join(self.output, filename)

        # Pre-format the high-level KPI fields utilizing your currency function
        formatted_sales = self.money(data["total_sales"])
        formatted_refunds = self.money(data["refund_total"])

        html = self.template_file.render(
            company=self.company,
            currency_symbol=self.currency,
            generated_at=data["generated_at"],
            work_period_context=wp_ctx,
            work_periods=work_periods_list or [],

            # KPI Data
            total_sales=formatted_sales,
            ticket_count=data["ticket_count"],
            refund_total=formatted_refunds,
            refund_count=data.get("refund_count", 0),

            # Visual Arrays mapped to Chart engines & Tables
            payments=data["payments"],
            users=data["users"],
            products=data["products"],
            hourly=data["hourly"],
            ticket_types=data.get("ticket_types", [])
        )

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(html)

        return output_file