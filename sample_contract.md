# SERVICE LEVEL AGREEMENT (SLA)
## Vendor Contract: CloudVibe Core
## Effective Date: January 1, 2026

This Service Level Agreement ("SLA") is entered into between Enterprise Client Corp ("Client") and CloudVibe Core ("Provider") and governs the performance metrics for the API gateway services.

### 1. Monitored Services
The Provider agrees to maintain the performance and availability of the following designated primary service:
*   **Monitored Service ID:** `cloudvibe_api_gateway`

### 2. Service Level Targets
*   **Monthly Availability SLA:** The Provider guarantees that the `cloudvibe_api_gateway` service will achieve a Monthly Uptime Percentage of at least **99.9%** in any calendar month.
*   **Measurement:** Availability is calculated as:
    $$\text{Monthly Uptime Percentage} = \frac{\text{Total Hours in Month} - \text{Total Downtime Hours}}{\text{Total Hours in Month}} \times 100$$
    Where downtime is defined as any period exceeding 5 consecutive minutes during which the service is unable to receive or process inbound API requests.

### 3. Financial Penalties & Credits
*   **Service Uptime Credit:** If the Monthly Uptime Percentage falls below the **99.9%** threshold during any calendar month, the Client is entitled to receive a financial service credit.
*   **Credit Calculation:** The credit will be calculated at a penalty rate of **$500.00** per hour of downtime detected (rounded to the nearest quarter hour) during that month.
*   **Maximum Credit Cap:** The total service credit applied under this agreement for any single calendar month shall not exceed the monthly contract service fee of **$20,000.00**.

### 4. Claims Procedure
To claim a service credit, the Client must submit a formal dispute audit report indicating the detected downtime timestamps and details within thirty (30) days of the end of the affected calendar month (e.g. for **June 2026**, the audit must be processed and sent by July 30, 2026).
