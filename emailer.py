import os
import json
import smtplib
import mimetypes

from email.message import EmailMessage


class Emailer:

    def __init__(self):

        with open("config.json", "r", encoding="utf-8") as f:
            config = json.load(f)

        email = config["email"]

        self.enabled = email["enabled"]
        self.server = email["smtp_server"]
        self.port = email["smtp_port"]
        self.use_tls = email["use_tls"]

        self.sender_name = email["sender_name"]
        self.sender_email = email["sender_email"]
        self.password = email["sender_password"]

        self.recipients = email["recipients"]

    def send_report(self, report_file):

        if not self.enabled:
            print("Email sending is disabled.")
            return False

        message = EmailMessage()

        message["From"] = f"{self.sender_name} <{self.sender_email}>"
        message["To"] = ", ".join(self.recipients)
        message["Subject"] = "Samba POS Daily Sales Report"

        message.set_content("""
Hello,

Attached is today's Samba POS Sales Report.

This email was generated automatically.

Regards,
Ghannaway Tech Systems Reporting Engine
+254757041431
""")

        # Attach HTML report
        if os.path.exists(report_file):

            mime_type, _ = mimetypes.guess_type(report_file)

            if mime_type is None:
                mime_type = "application/octet-stream"

            maintype, subtype = mime_type.split("/", 1)

            with open(report_file, "rb") as f:

                message.add_attachment(
                    f.read(),
                    maintype=maintype,
                    subtype=subtype,
                    filename=os.path.basename(report_file)
                )

        try:

            smtp = smtplib.SMTP(self.server, self.port)

            if self.use_tls:
                smtp.starttls()

            smtp.login(self.sender_email, self.password)

            smtp.send_message(message)

            smtp.quit()

            print("===================================")
            print("Email sent successfully.")
            print("===================================")

            return True

        except Exception as e:

            print("===================================")
            print("Email sending failed.")
            print(e)
            print("===================================")

            return False


if __name__ == "__main__":

    report = "reports/report.html"

    email = Emailer()

    email.send_report(report)