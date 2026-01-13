-- ManageEngine ServiceDesk Plus - SQL Query Examples
-- Các query mẫu để test và tham khảo

-- ============================================
-- 1. BASIC QUERIES
-- ============================================

-- Get all open tickets
SELECT 
    wo.WORKORDERID,
    wo.TITLE,
    std.STATUSNAME
FROM WorkOrder wo
LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
WHERE std.STATUSNAME = 'Open'
LIMIT 100;

-- Get ticket count by status
SELECT 
    std.STATUSNAME,
    COUNT(*) as count
FROM WorkOrder wo
LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
GROUP BY std.STATUSNAME;

-- Get ticket count by priority
SELECT 
    prd.PRIORITYNAME,
    COUNT(*) as count
FROM WorkOrder wo
LEFT JOIN PriorityDefinition prd ON wo.PRIORITYID = prd.PRIORITYID
GROUP BY prd.PRIORITYNAME;

-- ============================================
-- 2. TECHNICIAN QUERIES
-- ============================================

-- Get all technicians with ticket counts
SELECT 
    tech.FIRST_NAME || ' ' || tech.LAST_NAME as technician_name,
    COUNT(wo.WORKORDERID) as total_tickets
FROM WorkOrder wo
LEFT JOIN SDUser tech_sdu ON wo.TECHNICIANID = tech_sdu.USERID
LEFT JOIN AaaUser tech ON tech_sdu.USERID = tech.USER_ID
GROUP BY tech.FIRST_NAME, tech.LAST_NAME
ORDER BY total_tickets DESC;

-- Get technician workload with status breakdown
SELECT 
    tech.FIRST_NAME || ' ' || tech.LAST_NAME as technician_name,
    COUNT(wo.WORKORDERID) as total_tickets,
    COUNT(CASE WHEN std.STATUSNAME = 'Open' THEN 1 END) as open_tickets,
    COUNT(CASE WHEN std.STATUSNAME = 'Closed' THEN 1 END) as closed_tickets,
    COUNT(CASE WHEN wo.ISOVERDUE = 1 THEN 1 END) as overdue_tickets
FROM WorkOrder wo
LEFT JOIN SDUser tech_sdu ON wo.TECHNICIANID = tech_sdu.USERID
LEFT JOIN AaaUser tech ON tech_sdu.USERID = tech.USER_ID
LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
GROUP BY tech.FIRST_NAME, tech.LAST_NAME
ORDER BY total_tickets DESC;

-- ============================================
-- 3. CUSTOMER QUERIES
-- ============================================

-- Get all customers with ticket counts
SELECT 
    acc.NAME as customer_name,
    COUNT(wo.WORKORDERID) as total_tickets
FROM WorkOrder wo
LEFT JOIN AccountSiteMapping asm ON wo.SITEID = asm.SITEID
LEFT JOIN AccountDefinition acc ON asm.ACCOUNTID = acc.ORG_ID
GROUP BY acc.NAME
ORDER BY total_tickets DESC;

-- Get customer tickets with priority breakdown
SELECT 
    acc.NAME as customer_name,
    COUNT(wo.WORKORDERID) as total_tickets,
    COUNT(CASE WHEN prd.PRIORITYNAME = 'High' THEN 1 END) as high_priority,
    COUNT(CASE WHEN prd.PRIORITYNAME = 'Critical' THEN 1 END) as critical_priority
FROM WorkOrder wo
LEFT JOIN AccountSiteMapping asm ON wo.SITEID = asm.SITEID
LEFT JOIN AccountDefinition acc ON asm.ACCOUNTID = acc.ORG_ID
LEFT JOIN PriorityDefinition prd ON wo.PRIORITYID = prd.PRIORITYID
GROUP BY acc.NAME
ORDER BY total_tickets DESC;

-- ============================================
-- 4. SLA QUERIES
-- ============================================

-- Get SLA compliance statistics
SELECT 
    sla.SLANAME,
    COUNT(wo.WORKORDERID) as total_tickets,
    COUNT(CASE WHEN wo.ISOVERDUE = 1 THEN 1 END) as overdue_tickets,
    COUNT(CASE WHEN wo.ISOVERDUE = 0 THEN 1 END) as met_sla,
    ROUND(
        (COUNT(CASE WHEN wo.ISOVERDUE = 0 THEN 1 END)::NUMERIC / 
         NULLIF(COUNT(wo.WORKORDERID), 0) * 100), 2
    ) as compliance_percentage
FROM WorkOrder wo
LEFT JOIN WorkOrderToSLA wos ON wo.WORKORDERID = wos.WORKORDERID
LEFT JOIN SLADefinition sla ON wos.SLAID = sla.SLAID
GROUP BY sla.SLANAME
ORDER BY total_tickets DESC;

-- Get overdue tickets
SELECT 
    wo.WORKORDERID,
    wo.TITLE,
    tech.FIRST_NAME || ' ' || tech.LAST_NAME as technician,
    wo.DUEBYTIME,
    std.STATUSNAME
FROM WorkOrder wo
LEFT JOIN SDUser tech_sdu ON wo.TECHNICIANID = tech_sdu.USERID
LEFT JOIN AaaUser tech ON tech_sdu.USERID = tech.USER_ID
LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
WHERE wo.ISOVERDUE = 1
ORDER BY wo.DUEBYTIME;

-- ============================================
-- 5. TIME-BASED QUERIES
-- ============================================

-- Get tickets created today
SELECT 
    wo.WORKORDERID,
    wo.TITLE,
    wo.CREATEDTIME
FROM WorkOrder wo
WHERE wo.CREATEDTIME >= EXTRACT(EPOCH FROM CURRENT_DATE) * 1000
ORDER BY wo.CREATEDTIME DESC;

-- Get tickets created this week
SELECT 
    wo.WORKORDERID,
    wo.TITLE,
    wo.CREATEDTIME
FROM WorkOrder wo
WHERE wo.CREATEDTIME >= EXTRACT(EPOCH FROM (CURRENT_DATE - INTERVAL '7 days')) * 1000
ORDER BY wo.CREATEDTIME DESC;

-- Get tickets created this month
SELECT 
    wo.WORKORDERID,
    wo.TITLE,
    wo.CREATEDTIME
FROM WorkOrder wo
WHERE wo.CREATEDTIME >= EXTRACT(EPOCH FROM DATE_TRUNC('month', CURRENT_DATE)) * 1000
ORDER BY wo.CREATEDTIME DESC;

-- ============================================
-- 6. CATEGORY QUERIES
-- ============================================

-- Get ticket count by category
SELECT 
    cd.CATEGORYNAME,
    COUNT(wo.WORKORDERID) as count
FROM WorkOrder wo
LEFT JOIN CategoryDefinition cd ON wo.CATEGORYID = cd.CATEGORYID
GROUP BY cd.CATEGORYNAME
ORDER BY count DESC
LIMIT 10;

-- Get category with status breakdown
SELECT 
    cd.CATEGORYNAME,
    COUNT(wo.WORKORDERID) as total,
    COUNT(CASE WHEN std.STATUSNAME = 'Open' THEN 1 END) as open,
    COUNT(CASE WHEN std.STATUSNAME = 'Closed' THEN 1 END) as closed
FROM WorkOrder wo
LEFT JOIN CategoryDefinition cd ON wo.CATEGORYID = cd.CATEGORYID
LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
GROUP BY cd.CATEGORYNAME
ORDER BY total DESC;

-- ============================================
-- 7. DETAILED TICKET INFORMATION
-- ============================================

-- Get full ticket details
SELECT 
    wo.WORKORDERID as request_id,
    wo.TITLE as subject,
    aau.FIRST_NAME || ' ' || aau.LAST_NAME as requester,
    std.STATUSNAME as status,
    prd.PRIORITYNAME as priority,
    wo.CREATEDTIME as created_time,
    wo.RESPONDEDTIME as responded_time,
    wo.COMPLETEDTIME as completed_time,
    wo.DUEBYTIME as due_time,
    cd.CATEGORYNAME as category,
    tech.FIRST_NAME || ' ' || tech.LAST_NAME as technician,
    acc.NAME as customer_name,
    wo.DESCRIPTION as description
FROM WorkOrder wo
LEFT JOIN SDUser sdu ON wo.REQUESTERID = sdu.USERID
LEFT JOIN AaaUser aau ON sdu.USERID = aau.USER_ID
LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
LEFT JOIN PriorityDefinition prd ON wo.PRIORITYID = prd.PRIORITYID
LEFT JOIN CategoryDefinition cd ON wo.CATEGORYID = cd.CATEGORYID
LEFT JOIN SDUser tech_sdu ON wo.TECHNICIANID = tech_sdu.USERID
LEFT JOIN AaaUser tech ON tech_sdu.USERID = tech.USER_ID
LEFT JOIN AccountSiteMapping asm ON wo.SITEID = asm.SITEID
LEFT JOIN AccountDefinition acc ON asm.ACCOUNTID = acc.ORG_ID
ORDER BY wo.CREATEDTIME DESC
LIMIT 100;

-- ============================================
-- 8. DASHBOARD SUMMARY
-- ============================================

-- Get overall statistics
SELECT 
    COUNT(*) as total_tickets,
    COUNT(CASE WHEN std.STATUSNAME = 'Open' THEN 1 END) as open_tickets,
    COUNT(CASE WHEN std.STATUSNAME = 'Closed' THEN 1 END) as closed_tickets,
    COUNT(CASE WHEN std.STATUSNAME IN ('In Progress', 'Pending') THEN 1 END) as in_progress_tickets,
    COUNT(CASE WHEN wo.ISOVERDUE = 1 THEN 1 END) as overdue_tickets,
    COUNT(DISTINCT wo.TECHNICIANID) as total_technicians,
    COUNT(DISTINCT asm.ACCOUNTID) as total_customers
FROM WorkOrder wo
LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
LEFT JOIN AccountSiteMapping asm ON wo.SITEID = asm.SITEID;

-- ============================================
-- 9. USEFUL REFERENCE QUERIES
-- ============================================

-- List all status definitions
SELECT * FROM StatusDefinition;

-- List all priority definitions
SELECT * FROM PriorityDefinition;

-- List all categories
SELECT * FROM CategoryDefinition;

-- List all SLAs
SELECT * FROM SLADefinition;

-- List all technicians
SELECT 
    tech.USER_ID,
    tech.FIRST_NAME || ' ' || tech.LAST_NAME as name,
    tech.EMAIL_ID
FROM AaaUser tech
WHERE tech.USER_ID IN (SELECT DISTINCT USERID FROM SDUser);

-- List all customers/accounts
SELECT 
    acc.ORG_ID,
    acc.NAME,
    acc.DESCRIPTION
FROM AccountDefinition acc
ORDER BY acc.NAME;

-- ============================================
-- 10. ADVANCED ANALYTICS
-- ============================================

-- Average resolution time by technician
SELECT 
    tech.FIRST_NAME || ' ' || tech.LAST_NAME as technician_name,
    COUNT(wo.WORKORDERID) as closed_tickets,
    AVG(wo.COMPLETEDTIME - wo.CREATEDTIME) / 3600000 as avg_resolution_hours
FROM WorkOrder wo
LEFT JOIN SDUser tech_sdu ON wo.TECHNICIANID = tech_sdu.USERID
LEFT JOIN AaaUser tech ON tech_sdu.USERID = tech.USER_ID
LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
WHERE std.STATUSNAME = 'Closed' AND wo.COMPLETEDTIME IS NOT NULL
GROUP BY tech.FIRST_NAME, tech.LAST_NAME
ORDER BY avg_resolution_hours;

-- Tickets created per day (last 30 days)
SELECT 
    TO_CHAR(TO_TIMESTAMP(wo.CREATEDTIME / 1000), 'YYYY-MM-DD') as date,
    COUNT(*) as tickets_created
FROM WorkOrder wo
WHERE wo.CREATEDTIME >= EXTRACT(EPOCH FROM (CURRENT_DATE - INTERVAL '30 days')) * 1000
GROUP BY TO_CHAR(TO_TIMESTAMP(wo.CREATEDTIME / 1000), 'YYYY-MM-DD')
ORDER BY date;

-- First response time compliance
SELECT 
    COUNT(*) as total_tickets,
    COUNT(CASE WHEN wo.RESPONDEDTIME IS NOT NULL THEN 1 END) as responded_tickets,
    ROUND(
        (COUNT(CASE WHEN wo.RESPONDEDTIME IS NOT NULL THEN 1 END)::NUMERIC / 
         NULLIF(COUNT(*), 0) * 100), 2
    ) as response_rate_percentage
FROM WorkOrder wo
WHERE wo.CREATEDTIME >= EXTRACT(EPOCH FROM (CURRENT_DATE - INTERVAL '30 days')) * 1000;
