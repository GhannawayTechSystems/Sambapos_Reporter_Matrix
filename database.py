import json
import pyodbc
import datetime


class Database:

    def __init__(self, config_file="config.json"):
        self.connection = None

        with open(config_file, "r", encoding="utf-8") as f:
            self.config = json.load(f)

    def connect(self):
        db = self.config["database"]
        if db["trusted_connection"]:
            conn = (
                f"DRIVER={{{db['driver']}}};"
                f"SERVER={db['server']};"
                f"DATABASE={db['database']};"
                "Trusted_Connection=yes;"
            )
        else:
            conn = (
                f"DRIVER={{{db['driver']}}};"
                f"SERVER={db['server']};"
                f"DATABASE={db['database']};"
                f"UID={db['username']};"
                f"PWD={db['password']};"
            )

        self.connection = pyodbc.connect(conn)
        return self.connection

    def close(self):
        if self.connection:
            self.connection.close()

    def query(self, sql, params=None):
        cursor = self.connection.cursor()
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)

        columns = [c[0] for c in cursor.description]
        rows = []
        for row in cursor.fetchall():
            rows.append(dict(zip(columns, row)))
        cursor.close()
        return rows

    def scalar(self, sql, params=None):
        cursor = self.connection.cursor()
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        row = cursor.fetchone()
        cursor.close()
        if row and row[0] is not None:
            return row[0]
        return 0

    # ====================================================
    # WORKPERIOD METADATA CONTROLS (NO RAW IDS)
    # ====================================================

    def get_work_periods(self):
        """Fetches work periods and generates a friendly display name text string."""
        sql = """
        SELECT 
            Id, 
            'Work Period #' + CAST(WorkPeriodNumber AS VARCHAR(10)) + ' (' + ISNULL(StartByName, 'System') + ')' AS DisplayName, 
            StartDate, 
            ISNULL(EndDate, GETDATE()) AS EndDate
        FROM WorkPeriods 
        ORDER BY StartDate DESC
        """
        return self.query(sql)

    def get_work_period_dates(self, work_period_id=None):
        """Resolves period bounds and returns context with clean display name text."""
        if work_period_id:
            sql = """
            SELECT StartDate, ISNULL(EndDate, GETDATE()), 
                   'Work Period #' + CAST(WorkPeriodNumber AS VARCHAR(10)) + ' (' + ISNULL(StartByName, 'System') + ')'
            FROM WorkPeriods WHERE Id = ?
            """
            cursor = self.connection.cursor()
            cursor.execute(sql, (work_period_id,))
            row = cursor.fetchone()
            cursor.close()
            if row:
                return row[0], row[1], row[2]
        
        sql = """
        SELECT TOP 1 StartDate, ISNULL(EndDate, GETDATE()), 
               'Work Period #' + CAST(WorkPeriodNumber AS VARCHAR(10)) + ' (' + ISNULL(StartByName, 'System') + ')'
        FROM WorkPeriods ORDER BY Id DESC
        """
        cursor = self.connection.cursor()
        cursor.execute(sql)
        row = cursor.fetchone()
        cursor.close()
        
        if row:
            return row[0], row[1], row[2]
        
        today = datetime.date.today()
        return datetime.datetime.combine(today, datetime.time.min), datetime.datetime.now(), "Default Shift Context"

    # ====================================================
    # TRANSACTIONAL CORE REPORTING
    # ====================================================

    def get_total_sales(self, start_date, end_date):
        sql = "SELECT ISNULL(SUM(TotalAmount),0) FROM Tickets WHERE Date BETWEEN ? AND ? "
        return self.scalar(sql, (start_date, end_date))

    def get_ticket_count(self, start_date, end_date):
        sql = "SELECT COUNT(*) FROM Tickets WHERE Date BETWEEN ? AND ?"
        return self.scalar(sql, (start_date, end_date))

    def get_payment_totals(self, start_date, end_date):
        sql = """
        SELECT p.Name, SUM(p.Amount) AS Amount
        FROM Payments p
        INNER JOIN Tickets t ON p.TicketId = t.Id
        WHERE t.Date BETWEEN ? AND ?
        GROUP BY p.Name
        ORDER BY p.Name
        """
        return self.query(sql, (start_date, end_date))

    def get_users_sales(self, start_date, end_date):
        sql = """
        SELECT LastModifiedUserName AS Cashier, SUM(TotalAmount) AS TotalSales
        FROM Tickets
        WHERE Date BETWEEN ? AND ?
        GROUP BY LastModifiedUserName
        ORDER BY TotalSales DESC
        """
        return self.query(sql, (start_date, end_date))

    def get_top_products(self, start_date, end_date):
        sql = """
        SELECT TOP 20 o.MenuItemName AS Product, SUM(o.Quantity) AS Qty, SUM(o.Price * o.Quantity) AS Total
        FROM Orders o
        INNER JOIN Tickets t ON o.TicketId = t.Id
        WHERE t.Date BETWEEN ? AND ?
        GROUP BY o.MenuItemName
        ORDER BY Qty DESC
        """
        return self.query(sql, (start_date, end_date))

    def get_hourly_sales(self, start_date, end_date):
        sql = """
        SELECT DATEPART(HOUR, Date) AS Hour, SUM(TotalAmount) AS Total
        FROM Tickets
        WHERE Date BETWEEN ? AND ?
        GROUP BY DATEPART(HOUR, Date)
        ORDER BY Hour
        """
        return self.query(sql, (start_date, end_date))

    def get_refunds(self, start_date, end_date):
        sql = """
        SELECT COUNT(*) AS RefundCount, ISNULL(SUM(TotalAmount), 0) AS RefundTotal
        FROM Tickets
        WHERE TotalAmount < 0 AND Date BETWEEN ? AND ?
        """
        rows = self.query(sql, (start_date, end_date))
        if rows:
            return rows[0]
        return {"RefundCount": 0, "RefundTotal": 0}

    def get_ticket_types(self, start_date, end_date):
        """Resolves descriptive ticket names by joining tables together."""
        sql = """
        SELECT 
            tt.Name AS TicketTypeName,
            COUNT(t.Id) AS TicketCount,
            SUM(t.TotalAmount) AS TotalSales
        FROM Tickets t
        INNER JOIN TicketTypes tt ON t.TicketTypeId = tt.Id
        WHERE t.Date BETWEEN ? AND ?
        GROUP BY tt.Name
        ORDER BY tt.Name
        """
        return self.query(sql, (start_date, end_date))