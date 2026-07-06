import sqlite3
import datetime
from mcp.server.fastmcp import FastMCP

# Create a FastMCP server instance
mcp = FastMCP("VendorPerformanceServer")

DB_PATH = "performance.db"

def parse_iso(ts):
    # Parse standard ISO timestamp like "2026-06-10T14:00:00Z"
    ts = ts.replace("Z", "")
    return datetime.datetime.fromisoformat(ts)

@mcp.tool()
def get_vendor_info(vendor_id: str) -> dict:
    """
    Retrieves vendor configuration and metadata from the vendor registry.
    Args:
        vendor_id: Unique string identifier of the vendor (e.g. 'vendor-101')
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vendor_registry WHERE vendor_id = ?", (vendor_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return {"error": f"Vendor ID '{vendor_id}' not found."}
    
    return dict(row)

@mcp.tool()
def query_uptime_logs(service_name: str, month: str) -> dict:
    """
    Queries raw service status transitions, calculates outage intervals, 
    and computes monthly availability metrics for a given service.
    Args:
        service_name: Name of the IT service to audit (e.g. 'cloudvibe_api_gateway')
        month: Target month to query in YYYY-MM format (e.g. '2026-06')
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Query logs sorted by timestamp
    cursor.execute("""
        SELECT timestamp, status, details 
        FROM service_uptime 
        WHERE service_name = ? AND timestamp LIKE ? 
        ORDER BY timestamp ASC
    """, (service_name, f"{month}%"))
    
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    
    if not rows:
        return {"error": f"No logs found for service '{service_name}' in month '{month}'."}
        
    outages = []
    total_downtime_seconds = 0
    last_down_time = None
    last_down_details = None
    
    for row in rows:
        ts = parse_iso(row["timestamp"])
        status = row["status"]
        details = row["details"]
        
        if status == "DOWN":
            last_down_time = ts
            last_down_details = details
        elif status == "UP" and last_down_time is not None:
            # We found the end of an outage
            duration = (ts - last_down_time).total_seconds()
            total_downtime_seconds += duration
            outages.append({
                "start": last_down_time.isoformat() + "Z",
                "end": row["timestamp"],
                "duration_minutes": round(duration / 60.0, 2),
                "details": last_down_details
            })
            last_down_time = None
            last_down_details = None

    # Calculate total hours in the target month
    # Assumes standard 30-day month for simplicity, or determines based on month
    year_val, month_val = map(int, month.split("-"))
    if month_val in [1, 3, 5, 7, 8, 10, 12]:
        days_in_month = 31
    elif month_val == 2:
        # Check leap year for 2026 (not leap, so 28)
        days_in_month = 29 if year_val % 4 == 0 and (year_val % 100 != 0 or year_val % 400 == 0) else 28
    else:
        days_in_month = 30
        
    total_month_hours = days_in_month * 24
    total_downtime_hours = round(total_downtime_seconds / 3600.0, 2)
    uptime_percentage = round(((total_month_hours - total_downtime_hours) / total_month_hours) * 100, 4)
    
    return {
        "service_name": service_name,
        "audit_month": month,
        "total_month_hours": total_month_hours,
        "total_downtime_hours": total_downtime_hours,
        "net_uptime_percentage": uptime_percentage,
        "outages_detected": outages,
        "raw_logs_processed": len(rows)
    }

if __name__ == "__main__":
    mcp.run(transport="stdio")
