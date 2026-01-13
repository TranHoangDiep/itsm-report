# Best Practices for MSP CMDB–ITSM Integration

Implementing a unified view of ITSM and CMDB is critical for Managed Service Providers (MSPs) to deliver proactive service governance. Below are the architectural and operational best practices.

## 1. Data Integrity & Normalization
*   **Source of Truth**: Define which system is the source of truth for CIs. In most MSP environments, the CMDB (or Discovery tool) should drive asset records, while the ITSM platform consumes them.
*   **Naming Conventions**: Enforce strict hostname/FQDN standards. Use `Serial Number` or `UUID` as the primary correlation key instead of `DisplayName` to avoid issues with duplicates after renames.
*   **Lifecycle Awareness**: Sync status between systems. If a CI is marked "Retired" in CMDB, it should be filtered out from active reporting in the ITSM dashboard.

## 2. Correlation Strategy
*   **Multi-tier Matching**: Implement a fallback mechanism for linking tickets to CIs:
    1.  **Exact CI Link**: (Highest accuracy) Use the unique ID selected by the user in the ticket form.
    2.  **Tag/Label Parsing**: Search ticket tags or subject lines for known hostnames.
    3.  **Owner/Customer Scope**: If no CI is linked, group by Customer and Category to provide "Best Guess" service impact.
*   **Service Mapping**: Don't just link tickets to hardware; link them to **Business Services**. A "Database Down" incident should automatically highlight the "E-commerce Site" as degraded.

## 3. High-Performance Reporting
*   **Read-Only Integration**: When integrating with production ITSM systems (like ManageEngine), always use restricted API keys or read-only database replicas to ensure zero impact on operations.
*   **Caching Layer**: CMDB data (Assets, Owners, Service Maps) changes less frequently than tickets. Cache CI data for 1-4 hours to improve dashboard responsiveness.
*   **Trend Analysis**: Don't just report "Open Tickets". Report **CI Instability Score** (Incidents per CI over time). A CI with frequent minor incidents is a candidate for hardware replacement.

## 4. MSP-Specific Multi-Tenancy
*   **Tenant Isolation**: Ensure that reporting queries always filter by `account_id` or `customer_name`. One customer should never see the CI names or service health of another.
*   **Unified View for NOC**: Provide a "Global Health" view for your internal Network Operations Center (NOC) that consolidates all high-criticality services across all sub-tenants.

## 5. Automation Strategy
*   **Proactive Reminders**: Use the correlation data to trigger alerts if a "Gold" (Business Critical) service has a ticket that hasn't been updated in 30 minutes, regardless of the SLA timer.
*   **Feedback Loop**: When an engineer resolves a ticket, provide a "CMDB Insight" prompt if the CI information was missing or inaccurate, helping keep the CMDB clean.
