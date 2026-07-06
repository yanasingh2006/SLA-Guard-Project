import sqlite3
import os

DB_PATH = "performance.db"

def setup_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Removed existing database at {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create vendor_registry table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendor_registry (
            vendor_id TEXT PRIMARY KEY,
            vendor_name TEXT NOT NULL,
            contact_email TEXT NOT NULL,
            monthly_contract_value REAL NOT NULL,
            service_name TEXT NOT NULL
        )
    """)

    # Create service_uptime table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS service_uptime (
            service_name TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            status TEXT NOT NULL, -- 'UP' or 'DOWN'
            details TEXT
        )
    """)

    # Insert mock vendor data
    cursor.execute("""
        INSERT INTO vendor_registry (vendor_id, vendor_name, contact_email, monthly_contract_value, service_name)
        VALUES (?, ?, ?, ?, ?)
    """, ("vendor-101", "CloudVibe Core", "billing@cloudvibecore.com", 20000.0, "cloudvibe_api_gateway"))

    # Insert mock availability logs for June 2026
    # Total monthly hours: 30 * 24 = 720 hours
    # Outage 1: June 10, 14:00 to 16:30 (2.5 hours)
    # Outage 2: June 15, 03:15 to 05:00 (1.75 hours)
    # Outage 3: June 25, 11:00 to 11:15 (0.25 hours)
    # Total Outages: 2.5 + 1.75 + 0.25 = 4.5 hours.
    # Monthly availability: (720 - 4.5) / 720 = 99.375%
    logs = [
        ("cloudvibe_api_gateway", "2026-06-01T00:00:00Z", "UP", "Service initialized"),
        
        ("cloudvibe_api_gateway", "2026-06-10T14:00:00Z", "DOWN", "Database connection pool exhausted on node-01.internal.corp [IP: 10.0.4.15]"),
        ("cloudvibe_api_gateway", "2026-06-10T16:30:00Z", "UP", "Connection pool recycled and scaled up capacity"),
        
        ("cloudvibe_api_gateway", "2026-06-15T03:15:00Z", "DOWN", "Network packet loss peak on gateway-router.internal.corp [IP: 10.0.1.1]"),
        ("cloudvibe_api_gateway", "2026-06-15T05:00:00Z", "UP", "BGP routing tables re-converged successfully"),
        
        ("cloudvibe_api_gateway", "2026-06-25T11:00:00Z", "DOWN", "Primary cluster memory overflow [IP: 10.0.8.232]"),
        ("cloudvibe_api_gateway", "2026-06-25T11:15:00Z", "UP", "Auto-reboot triggered and service restored"),
        
        ("cloudvibe_api_gateway", "2026-06-30T23:59:59Z", "UP", "End of month state check")
    ]

    cursor.executemany("""
        INSERT INTO service_uptime (service_name, timestamp, status, details)
        VALUES (?, ?, ?, ?)
    """, logs)

    conn.commit()
    conn.close()
    print("Mock database performance.db setup completed with June 2026 logs.")

if __name__ == "__main__":
    setup_database()
