"""
ManageEngine Database Service
Direct database connection to ManageEngine ServiceDesk Plus database
"""
import psycopg2
from psycopg2.extras import RealDictCursor
import logging
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import os
from flask import current_app

logger = logging.getLogger(__name__)


class ManageEngineDBService:
    """Service for querying ManageEngine database directly"""
    
    def __init__(self):
        # Configuration is handled during connection phase to access current_app
        pass
    
    def _get_connection(self):
        """Create database connection using app config"""
        try:
            conn_params = {
                'host': current_app.config.get('ME_DB_HOST'),
                'port': current_app.config.get('ME_DB_PORT'),
                'database': current_app.config.get('ME_DB_NAME'),
                'user': current_app.config.get('ME_DB_USER'),
                'password': current_app.config.get('ME_DB_PASSWORD'),
            }
            conn = psycopg2.connect(**conn_params)
            return conn
        except Exception as e:
            logger.error(f"Failed to connect to ManageEngine database: {str(e)}")
            raise
    
    def execute_query(self, query: str, params: tuple = None) -> Tuple[List[Dict], Optional[str]]:
        """
        Execute a SELECT query and return results
        
        Args:
            query: SQL query string
            params: Query parameters (optional)
            
        Returns:
            Tuple of (results list, error message)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            results = cursor.fetchall()
            
            # Convert RealDictRow to regular dict
            results = [dict(row) for row in results]
            
            cursor.close()
            conn.close()
            
            return results, None
            
        except Exception as e:
            logger.error(f"Query execution failed: {str(e)}")
            return [], str(e)
    
    def get_all_requests(self, limit: int = 100, status: str = None, customer_names: List[str] = None) -> Tuple[List[Dict], Optional[str]]:
        """
        Get service requests from ManageEngine
        """
        query = """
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
                wo.ISOVERDUE as is_overdue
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
            WHERE 1=1
        """
        
        params = []
        if status:
            query += " AND std.STATUSNAME = %s"
            params.append(status)
            
        if customer_names:
            placeholders = ', '.join(['%s'] * len(customer_names))
            query += f" AND acc.NAME IN ({placeholders})"
            params.extend(customer_names)
        
        query += f" ORDER BY wo.CREATEDTIME DESC LIMIT {limit}"
        
        return self.execute_query(query, tuple(params) if params else None)
    
    def get_requests_by_technician(self, technician_name: str = None) -> Tuple[List[Dict], Optional[str]]:
        """
        Get requests grouped by technician
        
        Args:
            technician_name: Filter by specific technician (optional)
            
        Returns:
            Tuple of (statistics list, error message)
        """
        query = """
            SELECT 
                tech.FIRST_NAME || ' ' || tech.LAST_NAME as technician_name,
                COUNT(wo.WORKORDERID) as total_tickets,
                COUNT(CASE WHEN std.STATUSNAME = 'Open' THEN 1 END) as open_tickets,
                COUNT(CASE WHEN std.STATUSNAME = 'Closed' THEN 1 END) as closed_tickets,
                COUNT(CASE WHEN std.STATUSNAME IN ('In Progress', 'Pending') THEN 1 END) as in_progress_tickets,
                COUNT(CASE WHEN wo.DUEBYTIME < EXTRACT(EPOCH FROM NOW()) * 1000 
                      AND std.STATUSNAME != 'Closed' THEN 1 END) as overdue_tickets
            FROM WorkOrder wo
            LEFT JOIN SDUser tech_sdu ON wo.TECHNICIANID = tech_sdu.USERID
            LEFT JOIN AaaUser tech ON tech_sdu.USERID = tech.USER_ID
            LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
        """
        
        params = []
        if technician_name:
            query += " WHERE tech.FIRST_NAME || ' ' || tech.LAST_NAME ILIKE %s"
            params.append(f"%{technician_name}%")
        
        query += """
            GROUP BY tech.FIRST_NAME, tech.LAST_NAME
            ORDER BY total_tickets DESC
        """
        
        return self.execute_query(query, tuple(params) if params else None)
    
    def get_requests_by_customer(self, customer_name: str = None) -> Tuple[List[Dict], Optional[str]]:
        """
        Get requests grouped by customer/account
        
        Args:
            customer_name: Filter by specific customer (optional)
            
        Returns:
            Tuple of (statistics list, error message)
        """
        query = """
            SELECT 
                acc.NAME as customer_name,
                COUNT(wo.WORKORDERID) as total_tickets,
                COUNT(CASE WHEN std.STATUSNAME = 'Open' THEN 1 END) as open_tickets,
                COUNT(CASE WHEN std.STATUSNAME = 'Closed' THEN 1 END) as closed_tickets,
                COUNT(CASE WHEN prd.PRIORITYNAME = 'High' THEN 1 END) as high_priority,
                COUNT(CASE WHEN prd.PRIORITYNAME = 'Critical' THEN 1 END) as critical_priority
            FROM WorkOrder wo
            LEFT JOIN AccountSiteMapping asm ON wo.SITEID = asm.SITEID
            LEFT JOIN AccountDefinition acc ON asm.ACCOUNTID = acc.ORG_ID
            LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
            LEFT JOIN PriorityDefinition prd ON wo.PRIORITYID = prd.PRIORITYID
        """
        
        params = []
        if customer_name:
            query += " WHERE acc.NAME ILIKE %s"
            params.append(f"%{customer_name}%")
        
        query += """
            GROUP BY acc.NAME
            ORDER BY total_tickets DESC
        """
        
        return self.execute_query(query, tuple(params) if params else None)
    
    def get_sla_statistics(self) -> Tuple[List[Dict], Optional[str]]:
        """
        Get SLA compliance statistics
        
        Returns:
            Tuple of (SLA stats list, error message)
        """
        query = """
            SELECT 
                sla.SLANAME as sla_name,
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
            ORDER BY total_tickets DESC
        """
        
        return self.execute_query(query)
    
    def get_priority_distribution(self) -> Tuple[List[Dict], Optional[str]]:
        """
        Get ticket distribution by priority
        
        Returns:
            Tuple of (priority stats list, error message)
        """
        query = """
            SELECT 
                prd.PRIORITYNAME as priority,
                COUNT(wo.WORKORDERID) as count,
                ROUND(
                    (COUNT(wo.WORKORDERID)::NUMERIC / 
                     (SELECT COUNT(*) FROM WorkOrder) * 100), 2
                ) as percentage
            FROM WorkOrder wo
            LEFT JOIN PriorityDefinition prd ON wo.PRIORITYID = prd.PRIORITYID
            GROUP BY prd.PRIORITYNAME
            ORDER BY count DESC
        """
        
        return self.execute_query(query)
    
    def get_status_distribution(self) -> Tuple[List[Dict], Optional[str]]:
        """
        Get ticket distribution by status
        
        Returns:
            Tuple of (status stats list, error message)
        """
        query = """
            SELECT 
                std.STATUSNAME as status,
                COUNT(wo.WORKORDERID) as count,
                ROUND(
                    (COUNT(wo.WORKORDERID)::NUMERIC / 
                     (SELECT COUNT(*) FROM WorkOrder) * 100), 2
                ) as percentage
            FROM WorkOrder wo
            LEFT JOIN StatusDefinition std ON wo.STATUSID = std.STATUSID
            GROUP BY std.STATUSNAME
            ORDER BY count DESC
        """
        
        return self.execute_query(query)
    
    def get_category_distribution(self) -> Tuple[List[Dict], Optional[str]]:
        """
        Get ticket distribution by category
        
        Returns:
            Tuple of (category stats list, error message)
        """
        query = """
            SELECT 
                cd.CATEGORYNAME as category,
                COUNT(wo.WORKORDERID) as count
            FROM WorkOrder wo
            LEFT JOIN CategoryDefinition cd ON wo.CATEGORYID = cd.CATEGORYID
            GROUP BY cd.CATEGORYNAME
            ORDER BY count DESC
            LIMIT 10
        """
        
        return self.execute_query(query)
    
    def get_dashboard_summary(self) -> Tuple[Dict, Optional[str]]:
        """
        Get overall dashboard summary statistics
        
        Returns:
            Tuple of (summary dict, error message)
        """
        query = """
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
            LEFT JOIN AccountSiteMapping asm ON wo.SITEID = asm.SITEID
        """
        
        results, error = self.execute_query(query)
        
        if error:
            return {}, error
        
        return results[0] if results else {}, None
    
    def test_connection(self) -> Tuple[bool, Optional[str]]:
        """
        Test database connection
        
        Returns:
            Tuple of (success boolean, error message)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.close()
            conn.close()
            return True, None
        except Exception as e:
            return False, str(e)


# Singleton instance
manageengine_db_service = ManageEngineDBService()
