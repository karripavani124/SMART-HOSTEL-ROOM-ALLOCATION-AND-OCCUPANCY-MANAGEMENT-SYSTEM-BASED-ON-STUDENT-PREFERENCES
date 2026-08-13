"""
Priority Manager Module
Determines the priority level of a complaint based on:
1. Category-specific urgency rules
2. Keyword-based analysis using NLP techniques
3. Historical resolution time data
"""

import re
from datetime import datetime, timedelta


class PriorityManager:
    """
    Manages complaint priority assignment using rule-based and
    keyword-driven analysis combined with category heuristics.
    
    Priority Levels:
    - Critical: Immediate attention required (24-hour resolution)
    - High: Urgent but can wait up to 48 hours
    - Medium: Standard priority (5 working days)
    - Low: Can be addressed in regular workflow (7 working days)
    """

    # Department mapping for categories
    CATEGORY_DEPARTMENT_MAP = {
        'Academics': 'Academic Affairs',
        'Hostel': 'Hostel Administration',
        'Examination': 'Examination Cell',
        'Transportation': 'Transport Division',
        'Infrastructure': 'Infrastructure & Maintenance',
        'Student Welfare': 'Student Welfare'
    }

    # SLA (Service Level Agreement) for each priority
    SLA_TIMES = {
        'Critical': 24,   # hours
        'High': 48,       # hours
        'Medium': 120,    # hours (5 working days)
        'Low': 168        # hours (7 working days)
    }

    # Critical keywords indicating urgency
    CRITICAL_KEYWORDS = [
        'emergency', 'urgent', 'critical', 'life threatening', 'danger',
        'injury', 'accident', 'fire', 'electrical hazard', 'structural damage',
        'food poisoning', 'health hazard', 'unsafe', 'risk', 'collapse',
        'stranded', 'abandoned', 'not functioning', 'completely down',
        'immediate attention', 'right away', 'as soon as possible',
        'cannot attend', 'missing exam', 'medical emergency'
    ]

    # High priority keywords
    HIGH_PRIORITY_KEYWORDS = [
        'not working', 'broken', 'damaged', 'leaking', 'poor quality',
        'unacceptable', 'complaint', 'delayed', 'not responding',
        'stale', 'cold', 'overpriced', 'insufficient', 'inadequate',
        'frequently', 'repeatedly', 'still pending', 'no action',
        'affecting studies', 'affecting classes', 'health issues',
        'safety concern', 'harassment', 'discrimination'
    ]

    # Medium priority keywords
    MEDIUM_PRIORITY_KEYWORDS = [
        'slow', 'inconvenient', 'not available', 'need improvement',
        'request', 'suggestion', 'recommendation', 'could be better',
        'difficult', 'challenge', 'problem', 'issue', 'concern',
        'not comfortable', 'outdated', 'needs update', 'missing'
    ]

    def __init__(self):
        self.category_weights = {
            'Academics': 1.0,
            'Hostel': 1.2,
            'Examination': 1.3,
            'Transportation': 1.1,
            'Infrastructure': 1.2,
            'Student Welfare': 1.0
        }

    def assign_priority(self, description, category=None):
        """
        Assign priority level based on multi-factor analysis.
        
        Args:
            description: The complaint description text
            category: The predicted category (optional)
        
        Returns:
            str: Priority level ('Critical', 'High', 'Medium', 'Low')
        """
        text_lower = description.lower()
        
        # Calculate keyword scores
        critical_score = self._count_keyword_matches(text_lower, self.CRITICAL_KEYWORDS)
        high_score = self._count_keyword_matches(text_lower, self.HIGH_PRIORITY_KEYWORDS)
        medium_score = self._count_keyword_matches(text_lower, self.MEDIUM_PRIORITY_KEYWORDS)
        
        # Apply category weight
        category_weight = self.category_weights.get(category, 1.0)
        
        # Calculate weighted scores
        weighted_critical = critical_score * category_weight
        weighted_high = high_score * category_weight * 0.7
        weighted_medium = medium_score * category_weight * 0.4
        
        # Determine priority based on scoring thresholds
        if weighted_critical >= 2:
            return 'Critical'
        elif weighted_critical >= 1 or weighted_high >= 3:
            return 'High'
        elif weighted_high >= 1 or weighted_medium >= 2:
            return 'Medium'
        else:
            return 'Low'

    def _count_keyword_matches(self, text, keywords):
        """Count how many keywords match in the text"""
        count = 0
        for keyword in keywords:
            if keyword in text:
                count += 1
        return count

    def get_assigned_department(self, category):
        """Get the department responsible for a category"""
        return self.CATEGORY_DEPARTMENT_MAP.get(category, 'General Administration')

    def get_sla_deadline(self, priority, created_at=None):
        """
        Calculate the deadline for resolution based on priority.
        
        Args:
            priority: The priority level
            created_at: When the complaint was created
        
        Returns:
            datetime: The deadline for resolution
        """
        if created_at is None:
            created_at = datetime.utcnow()
        
        hours = self.SLA_TIMES.get(priority, 168)
        return created_at + timedelta(hours=hours)

    def is_overdue(self, complaint):
        """Check if a complaint has exceeded its SLA deadline"""
        if complaint.status == 'Resolved':
            return False
        
        deadline = self.get_sla_deadline(complaint.priority, complaint.created_at)
        return datetime.utcnow() > deadline

    def get_priority_distribution(self, complaints):
        """Get distribution of priorities across complaints"""
        distribution = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
        for c in complaints:
            priority = c.get('priority', 'Medium')
            if priority in distribution:
                distribution[priority] += 1
        return distribution

    def escalate_priority(self, current_priority, days_pending):
        """
        Automatically escalate priority if complaint is pending too long.
        
        Args:
            current_priority: Current priority level
            days_pending: Number of days the complaint has been pending
        
        Returns:
            str: New priority level (may be escalated)
        """
        priority_order = ['Low', 'Medium', 'High', 'Critical']
        current_idx = priority_order.index(current_priority) if current_priority in priority_order else 0
        
        if days_pending > 7 and current_idx < 3:
            return 'Critical'
        elif days_pending > 5 and current_idx < 2:
            return 'High'
        elif days_pending > 3 and current_idx < 1:
            return 'Medium'
        
        return current_priority
