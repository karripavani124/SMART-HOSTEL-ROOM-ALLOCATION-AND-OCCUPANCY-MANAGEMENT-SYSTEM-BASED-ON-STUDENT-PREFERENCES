"""
Notification Service Module
Manages automated notifications to students and administrators
for complaint status updates, reminders, and resolutions.
"""

from datetime import datetime, timedelta
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NotificationService:
    """
    Handles all notification operations for the complaint portal.
    
    Notification Types:
    - status_update: When complaint status changes
    - reminder: Periodic reminders for pending complaints
    - resolution: When complaint is resolved
    - escalation: When priority is escalated
    - acknowledgment: When complaint is initially submitted
    """

    NOTIFICATION_TYPES = [
        'status_update', 'reminder', 'resolution',
        'escalation', 'acknowledgment'
    ]

    # Email templates for different notification types
    TEMPLATES = {
        'acknowledgment': {
            'subject': 'Complaint Acknowledged - #{complaint_id}',
            'body': 'Dear {student_name},\n\nYour complaint "{title}" has been successfully registered and assigned to the {department} department. Your complaint ID is #{complaint_id}.\n\nPriority: {priority}\nCategory: {category}\n\nYou will receive updates as your complaint progresses through the resolution process.\n\nThank you,\nStudent Complaint Redressal Portal'
        },
        'status_update': {
            'subject': 'Status Update - Complaint #{complaint_id}',
            'body': 'Dear {student_name},\n\nYour complaint "{title}" (ID: #{complaint_id}) has been updated.\n\nNew Status: {status}\nDepartment: {department}\n\n{resolution_notes}\n\nYou can track the progress of your complaint through the portal.\n\nRegards,\nStudent Complaint Redressal Portal'
        },
        'resolution': {
            'subject': 'Complaint Resolved - #{complaint_id}',
            'body': 'Dear {student_name},\n\nWe are pleased to inform you that your complaint "{title}" (ID: #{complaint_id}) has been resolved.\n\nResolution Notes: {resolution_notes}\nResolved On: {resolved_date}\n\nPlease confirm if the resolution is satisfactory by responding to this notification within 3 working days.\n\nThank you for your patience,\nStudent Complaint Redressal Portal'
        },
        'reminder': {
            'subject': 'Reminder - Pending Complaint #{complaint_id}',
            'body': 'Dear {student_name},\n\nThis is a reminder regarding your complaint "{title}" (ID: #{complaint_id}).\n\nCurrent Status: {status}\nDays Pending: {days_pending}\n\nThe complaint is being actively worked on by the {department} department. We appreciate your patience.\n\nRegards,\nStudent Complaint Redressal Portal'
        },
        'escalation': {
            'subject': 'Escalation Alert - Complaint #{complaint_id}',
            'body': 'Dear {student_name},\n\nYour complaint "{title}" (ID: #{complaint_id}) has been escalated due to pending duration.\n\nNew Priority: {priority}\nPrevious Priority: {previous_priority}\n\nThe complaint has been assigned additional attention to ensure timely resolution.\n\nRegards,\nStudent Complaint Redressal Portal'
        }
    }

    def __init__(self):
        self.notification_queue = []
        self.sent_notifications = []

    def send_status_notification(self, complaint_id):
        """Send notification when complaint status changes"""
        logger.info(f"Notification sent for complaint #{complaint_id} - Status Update")
        self.sent_notifications.append({
            'complaint_id': complaint_id,
            'type': 'status_update',
            'timestamp': datetime.utcnow().isoformat()
        })
        return True

    def send_acknowledgment(self, complaint_id):
        """Send acknowledgment notification for new complaint"""
        logger.info(f"Acknowledgment sent for complaint #{complaint_id}")
        self.sent_notifications.append({
            'complaint_id': complaint_id,
            'type': 'acknowledgment',
            'timestamp': datetime.utcnow().isoformat()
        })
        return True

    def send_resolution_notification(self, complaint_id):
        """Send notification when complaint is resolved"""
        logger.info(f"Resolution notification sent for complaint #{complaint_id}")
        self.sent_notifications.append({
            'complaint_id': complaint_id,
            'type': 'resolution',
            'timestamp': datetime.utcnow().isoformat()
        })
        return True

    def send_reminder(self, complaint_id):
        """Send reminder for pending complaint"""
        logger.info(f"Reminder sent for complaint #{complaint_id}")
        self.sent_notifications.append({
            'complaint_id': complaint_id,
            'type': 'reminder',
            'timestamp': datetime.utcnow().isoformat()
        })
        return True

    def generate_notification_text(self, notification_type, complaint_data):
        """Generate notification text using templates"""
        template = self.TEMPLATES.get(notification_type, {})
        
        if not template:
            return "Notification type not found."
        
        subject = template['subject'].format(**complaint_data)
        body = template['body'].format(**complaint_data)
        
        return {
            'subject': subject,
            'body': body
        }

    def get_notification_history(self, complaint_id):
        """Get notification history for a specific complaint"""
        return [
            n for n in self.sent_notifications
            if n['complaint_id'] == complaint_id
        ]

    def get_notification_statistics(self):
        """Get statistics about sent notifications"""
        stats = {}
        for n in self.sent_notifications:
            ntype = n['type']
            stats[ntype] = stats.get(ntype, 0) + 1
        return stats
