"""
Engineer Workload Evaluation Report Service
Generates comprehensive workload analysis for ITSM engineers
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import statistics


from app.models.ticket import Ticket, Status, Priority
from app import db
from sqlalchemy import func

class EngineerWorkloadService:
    """Service for generating engineer workload evaluation reports using local database"""
    
    def __init__(self):
        pass
    
    def generate_workload_report(self, engineer_name: str, days: int = 30) -> Tuple[Dict, Optional[str]]:
        """
        Generate comprehensive workload evaluation report for an engineer from local DB
        """
        # Fetch tickets from local DB
        since_date = datetime.now() - timedelta(days=days)
        tickets = Ticket.query.filter(
            Ticket.assigned_engineer.ilike(f"%{engineer_name}%"),
            Ticket.created_time >= since_date
        ).all()
        
        if not tickets:
            return {}, f"No tickets found for engineer: {engineer_name} in last {days} days"
            
        # Convert to dicts for existing logic
        engineer_tickets = [t.to_dict() for t in tickets]
        for t, m in zip(engineer_tickets, tickets):
            t['is_overdue'] = m.sla_state.value == 'breached_sla'
            t['category'] = m.service_name
            t['created_time_ms'] = int(m.created_time.timestamp() * 1000)

        # Get team stats for comparison from local DB
        team_stats = self._get_local_team_stats()
        
        # Generate report sections
        report = {
            'engineer_name': engineer_name,
            'report_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'analysis_period_days': days,
            'executive_summary': self._generate_executive_summary(engineer_tickets, team_stats, engineer_name),
            'ticket_volume': self._analyze_ticket_volume(engineer_tickets),
            'time_effort': self._analyze_time_effort(engineer_tickets),
            'workload_intensity': self._analyze_workload_intensity(engineer_tickets),
            'sla_quality': self._analyze_sla_quality(engineer_tickets),
            'comparative_analysis': self._analyze_comparative(engineer_tickets, team_stats, engineer_name),
            'recommendations': self._generate_recommendations(engineer_tickets, team_stats, engineer_name)
        }
        
        return report, None
    
    def _generate_executive_summary(self, tickets: List[Dict], team_stats: List[Dict], engineer_name: str) -> Dict:
        """Generate executive summary"""
        total_tickets = len(tickets)
        open_tickets = sum(1 for t in tickets if 'open' in t.get('status', '').lower() or 'new' in t.get('status', '').lower())
        closed_tickets = sum(1 for t in tickets if 'closed' in t.get('status', '').lower() or 'resolved' in t.get('status', '').lower())
        overdue_tickets = sum(1 for t in tickets if t.get('is_overdue'))
        
        # Calculate total hours
        total_hours = 0
        for ticket in tickets:
            created_ms = ticket.get('created_time_ms')
            if created_ms:
                try:
                    created_time = datetime.fromtimestamp(int(created_ms) / 1000)
                    current_time = datetime.now()
                    time_diff = current_time - created_time
                    total_hours += time_diff.total_seconds() / 3600
                except:
                    pass
        
        # Find engineer in team stats
        engineer_stat = next((s for s in team_stats if s['technician_name'].lower() == engineer_name.lower()), None)
        team_avg_tickets = statistics.mean([s['total_tickets'] for s in team_stats]) if team_stats else 0
        
        workload_status = "Balanced"
        if total_tickets > team_avg_tickets * 1.3:
            workload_status = "Over-utilized"
        elif total_tickets < team_avg_tickets * 0.7:
            workload_status = "Under-utilized"
        
        return {
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'closed_tickets': closed_tickets,
            'overdue_tickets': overdue_tickets,
            'total_hours': round(total_hours, 2),
            'avg_hours_per_ticket': round(total_hours / total_tickets, 2) if total_tickets > 0 else 0,
            'workload_status': workload_status,
            'resolution_rate': round((closed_tickets / total_tickets * 100), 2) if total_tickets > 0 else 0
        }
    
    def _analyze_ticket_volume(self, tickets: List[Dict]) -> Dict:
        """Analyze ticket volume and distribution"""
        total = len(tickets)
        
        # By status
        status_breakdown = defaultdict(int)
        for ticket in tickets:
            status = ticket.get('status', 'Unknown')
            status_breakdown[status] += 1
        
        # By priority
        priority_breakdown = defaultdict(int)
        for ticket in tickets:
            priority = ticket.get('priority', 'Unknown')
            priority_breakdown[priority] += 1
        
        # By category
        category_breakdown = defaultdict(int)
        for ticket in tickets:
            category = ticket.get('category', 'Uncategorized')
            category_breakdown[category] += 1
        
        return {
            'total_tickets': total,
            'by_status': dict(status_breakdown),
            'by_priority': dict(priority_breakdown),
            'by_category': dict(category_breakdown)
        }
    
    def _analyze_time_effort(self, tickets: List[Dict]) -> Dict:
        """Analyze time and effort metrics"""
        handling_times = []
        aging_0_8h = 0
        aging_8_24h = 0
        aging_24h_plus = 0
        
        for ticket in tickets:
            created_ms = ticket.get('created_time_ms')
            if created_ms:
                try:
                    created_time = datetime.fromtimestamp(int(created_ms) / 1000)
                    current_time = datetime.now()
                    hours_elapsed = (current_time - created_time).total_seconds() / 3600
                    
                    handling_times.append(hours_elapsed)
                    
                    # Aging distribution
                    if hours_elapsed <= 8:
                        aging_0_8h += 1
                    elif hours_elapsed <= 24:
                        aging_8_24h += 1
                    else:
                        aging_24h_plus += 1
                except:
                    pass
        
        avg_handling_time = statistics.mean(handling_times) if handling_times else 0
        median_handling_time = statistics.median(handling_times) if handling_times else 0
        
        # Count concurrent open tickets
        open_tickets = sum(1 for t in tickets if 'open' in t.get('status', '').lower() or 'new' in t.get('status', '').lower() or 'progress' in t.get('status', '').lower())
        
        return {
            'avg_handling_time_hours': round(avg_handling_time, 2),
            'median_handling_time_hours': round(median_handling_time, 2),
            'concurrent_open_tickets': open_tickets,
            'aging_distribution': {
                '0-8h': aging_0_8h,
                '8-24h': aging_8_24h,
                '>24h': aging_24h_plus
            }
        }
    
    def _analyze_workload_intensity(self, tickets: List[Dict]) -> Dict:
        """Analyze workload intensity and trends"""
        # Count by day of week
        daily_distribution = defaultdict(int)
        hourly_distribution = defaultdict(int)
        
        for ticket in tickets:
            created_ms = ticket.get('created_time_ms')
            if created_ms:
                try:
                    created_time = datetime.fromtimestamp(int(created_ms) / 1000)
                    day_name = created_time.strftime('%A')
                    hour = created_time.hour
                    
                    daily_distribution[day_name] += 1
                    hourly_distribution[f"{hour:02d}:00"] += 1
                except:
                    pass
        
        # Active vs resolved ratio
        active = sum(1 for t in tickets if 'open' in t.get('status', '').lower() or 'new' in t.get('status', '').lower() or 'progress' in t.get('status', '').lower())
        resolved = sum(1 for t in tickets if 'closed' in t.get('status', '').lower() or 'resolved' in t.get('status', '').lower())
        
        return {
            'daily_distribution': dict(daily_distribution),
            'peak_day': max(daily_distribution.items(), key=lambda x: x[1])[0] if daily_distribution else 'N/A',
            'active_tickets': active,
            'resolved_tickets': resolved,
            'active_vs_resolved_ratio': round(active / resolved, 2) if resolved > 0 else 0
        }
    
    def _analyze_sla_quality(self, tickets: List[Dict]) -> Dict:
        """Analyze SLA compliance and quality indicators"""
        total = len(tickets)
        overdue = sum(1 for t in tickets if t.get('is_overdue'))
        
        # SLA compliance rate (inverse of overdue rate)
        sla_compliance_rate = round(((total - overdue) / total * 100), 2) if total > 0 else 100
        
        # Note: Reopen rate requires historical data not available in current API
        # This would need additional API endpoints or database queries
        
        return {
            'total_tickets': total,
            'sla_breaches': overdue,
            'sla_compliance_rate': sla_compliance_rate,
            'on_time_tickets': total - overdue,
            'reopen_rate': 0  # Placeholder - requires additional data
        }
    
    def _analyze_comparative(self, tickets: List[Dict], team_stats: List[Dict], engineer_name: str) -> Dict:
        """Compare engineer performance with team average"""
        engineer_total = len(tickets)
        
        if not team_stats:
            return {
                'engineer_tickets': engineer_total,
                'team_avg_tickets': 0,
                'variance_from_avg': 0,
                'percentile_rank': 0
            }
        
        team_avg = statistics.mean([s['total_tickets'] for s in team_stats])
        team_median = statistics.median([s['total_tickets'] for s in team_stats])
        
        # Calculate percentile rank
        sorted_counts = sorted([s['total_tickets'] for s in team_stats])
        percentile = (sorted_counts.index(engineer_total) / len(sorted_counts) * 100) if engineer_total in sorted_counts else 50
        
        variance = round(((engineer_total - team_avg) / team_avg * 100), 2) if team_avg > 0 else 0
        
        utilization_status = "Balanced"
        if variance > 30:
            utilization_status = "Over-utilized"
        elif variance < -30:
            utilization_status = "Under-utilized"
        
        return {
            'engineer_tickets': engineer_total,
            'team_avg_tickets': round(team_avg, 2),
            'team_median_tickets': team_median,
            'variance_from_avg_percent': variance,
            'percentile_rank': round(percentile, 2),
            'utilization_status': utilization_status
        }
    
    def _generate_recommendations(self, tickets: List[Dict], team_stats: List[Dict], engineer_name: str) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        total = len(tickets)
        open_tickets = sum(1 for t in tickets if 'open' in t.get('status', '').lower() or 'new' in t.get('status', '').lower())
        overdue = sum(1 for t in tickets if t.get('is_overdue'))
        
        team_avg = statistics.mean([s['total_tickets'] for s in team_stats]) if team_stats else 0
        
        # Workload recommendations
        if total > team_avg * 1.3:
            recommendations.append("⚠️ CRITICAL: Engineer is over-utilized. Consider redistributing tickets to balance workload.")
        elif total < team_avg * 0.7:
            recommendations.append("📊 Engineer has capacity for additional tickets.")
        
        # Open tickets recommendations
        if open_tickets > total * 0.5:
            recommendations.append("🔴 HIGH: Large number of open tickets. Prioritize ticket resolution and closure.")
        
        # SLA recommendations
        if overdue > 0:
            recommendations.append(f"⏰ URGENT: {overdue} overdue tickets detected. Immediate attention required to meet SLA.")
        
        # Efficiency recommendations
        if total > 0:
            closed = sum(1 for t in tickets if 'closed' in t.get('status', '').lower())
            resolution_rate = (closed / total * 100)
            
            if resolution_rate < 70:
                recommendations.append("📈 Focus on improving ticket resolution rate. Current rate below optimal threshold.")
            elif resolution_rate > 90:
                recommendations.append("✅ EXCELLENT: High resolution rate. Maintain current performance.")
        
        # General recommendations
        if not recommendations:
            recommendations.append("✅ Workload is balanced. Continue current performance level.")
        
        return recommendations


    def _get_local_team_stats(self) -> List[Dict]:
        """Fetch team statistics from local database"""
        stats = db.session.query(
            Ticket.assigned_engineer.label('technician_name'),
            func.count(Ticket.id).label('total_tickets')
        ).filter(Ticket.assigned_engineer.isnot(None), Ticket.assigned_engineer != '').group_by(Ticket.assigned_engineer).all()
        
        return [dict(s._asdict()) for s in stats]

# Singleton instance
engineer_workload_service = EngineerWorkloadService()

def get_engineer_workload_service():
    """Get or create engineer workload service instance"""
    return engineer_workload_service
