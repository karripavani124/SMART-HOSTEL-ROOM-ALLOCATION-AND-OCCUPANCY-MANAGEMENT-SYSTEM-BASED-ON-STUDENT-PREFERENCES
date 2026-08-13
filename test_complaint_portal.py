"""
Test Suite for AI-Enabled Student Complaint Redressal Portal
Comprehensive testing module covering all major functionalities.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from complaint_classifier import ComplaintClassifier
from priority_manager import PriorityManager
from notification_service import NotificationService
from analytics_service import AnalyticsService


class TestComplaintClassifier(unittest.TestCase):
    """Test cases for the NLP-based complaint classifier"""

    def setUp(self):
        self.classifier = ComplaintClassifier()

    def test_predict_academics(self):
        """Test classification of academic complaints"""
        text = "The professor is not teaching the subject properly and lab equipment is outdated"
        category, confidence = self.classifier.predict_category(text)
        self.assertEqual(category, 'Academics')
        self.assertGreaterEqual(confidence, 0.3)

    def test_predict_hostel(self):
        """Test classification of hostel complaints"""
        text = "The mess food quality is very poor and not hygienic for consumption"
        category, confidence = self.classifier.predict_category(text)
        self.assertEqual(category, 'Hostel')
        self.assertGreaterEqual(confidence, 0.3)

    def test_predict_examination(self):
        """Test classification of examination complaints"""
        text = "Two major examinations are scheduled on the same day creating conflict"
        category, confidence = self.classifier.predict_category(text)
        self.assertEqual(category, 'Examination')
        self.assertGreaterEqual(confidence, 0.3)

    def test_predict_transportation(self):
        """Test classification of transportation complaints"""
        text = "The college bus is frequently late causing students to miss morning classes"
        category, confidence = self.classifier.predict_category(text)
        self.assertEqual(category, 'Transportation')
        self.assertGreaterEqual(confidence, 0.3)

    def test_predict_infrastructure(self):
        """Test classification of infrastructure complaints"""
        text = "The classroom projector is not working and the WiFi network is extremely slow"
        category, confidence = self.classifier.predict_category(text)
        self.assertEqual(category, 'Infrastructure')
        self.assertGreaterEqual(confidence, 0.3)

    def test_predict_student_welfare(self):
        """Test classification of student welfare complaints"""
        text = "The scholarship amount has not been credited to my account this semester"
        category, confidence = self.classifier.predict_category(text)
        self.assertEqual(category, 'Student Welfare')
        self.assertGreaterEqual(confidence, 0.3)

    def test_get_all_categories(self):
        """Test that all categories are returned"""
        categories = self.classifier.get_all_categories()
        self.assertEqual(len(categories), 6)
        self.assertIn('Academics', categories)
        self.assertIn('Hostel', categories)

    def test_classify_batch(self):
        """Test batch classification"""
        texts = [
            "The WiFi in hostel block is down",
            "Exam schedule conflict between two subjects",
            "Bus broke down on the highway"
        ]
        results = self.classifier.classify_batch(texts)
        self.assertEqual(len(results), 3)


class TestPriorityManager(unittest.TestCase):
    """Test cases for the priority management system"""

    def setUp(self):
        self.manager = PriorityManager()

    def test_critical_priority(self):
        """Test critical priority assignment"""
        description = "Emergency! Electrical hazard in the building, students are in danger"
        priority = self.manager.assign_priority(description)
        self.assertEqual(priority, 'Critical')

    def test_high_priority(self):
        """Test high priority assignment"""
        description = "The WiFi connection is completely down for three days, students cannot access study materials"
        priority = self.manager.assign_priority(description)
        self.assertEqual(priority, 'High')

    def test_medium_priority(self):
        """Test medium priority assignment"""
        description = "The bus route does not cover the new residential area near campus"
        priority = self.manager.assign_priority(description)
        self.assertIn(priority, ['Low', 'Medium', 'High'])

    def test_low_priority(self):
        """Test low priority assignment"""
        description = "The canteen prices have increased slightly"
        priority = self.manager.assign_priority(description)
        self.assertIn(priority, ['Low', 'Medium'])

    def test_get_department(self):
        """Test department assignment"""
        dept = self.manager.get_assigned_department('Academics')
        self.assertEqual(dept, 'Academic Affairs')

    def test_get_sla_deadline(self):
        """Test SLA deadline calculation"""
        from datetime import datetime
        deadline = self.manager.get_sla_deadline('Critical')
        self.assertIsNotNone(deadline)

    def test_escalation(self):
        """Test priority escalation"""
        new_priority = self.manager.escalate_priority('Low', 8)
        self.assertEqual(new_priority, 'Critical')


class TestNotificationService(unittest.TestCase):
    """Test cases for the notification service"""

    def setUp(self):
        self.service = NotificationService()

    def test_send_status_notification(self):
        """Test sending status notification"""
        result = self.service.send_status_notification(1)
        self.assertTrue(result)

    def test_send_acknowledgment(self):
        """Test sending acknowledgment"""
        result = self.service.send_acknowledgment(1)
        self.assertTrue(result)

    def test_send_resolution_notification(self):
        """Test sending resolution notification"""
        result = self.service.send_resolution_notification(1)
        self.assertTrue(result)

    def test_notification_history(self):
        """Test notification history retrieval"""
        self.service.send_status_notification(1)
        self.service.send_acknowledgment(1)
        history = self.service.get_notification_history(1)
        self.assertEqual(len(history), 2)

    def test_notification_statistics(self):
        """Test notification statistics"""
        self.service.send_status_notification(1)
        self.service.send_acknowledgment(1)
        self.service.send_status_notification(2)
        stats = self.service.get_notification_statistics()
        self.assertIn('status_update', stats)
        self.assertIn('acknowledgment', stats)

    def test_generate_notification_text(self):
        """Test notification text generation"""
        complaint_data = {
            'complaint_id': 1,
            'student_name': 'Test Student',
            'title': 'Test Complaint',
            'department': 'Academic Affairs',
            'priority': 'High',
            'category': 'Academics',
            'status': 'In Progress',
            'resolution_notes': 'Working on it',
            'resolved_date': '2025-06-15',
            'days_pending': 3,
            'previous_priority': 'Medium'
        }
        notification = self.service.generate_notification_text('status_update', complaint_data)
        self.assertIn('subject', notification)
        self.assertIn('body', notification)


class TestAnalyticsService(unittest.TestCase):
    """Test cases for the analytics service"""

    def setUp(self):
        self.service = AnalyticsService(output_dir='/tmp/test_reports')

    def test_get_overall_statistics(self):
        """Test overall statistics generation"""
        stats = self.service.get_overall_statistics()
        self.assertIn('total_complaints', stats)
        self.assertIn('resolution_rate', stats)

    def test_get_priority_distribution(self):
        """Test priority distribution"""
        dist = self.service.get_priority_distribution()
        self.assertEqual(len(dist), 4)

    def test_get_category_statistics(self):
        """Test category statistics"""
        stats = self.service.get_category_statistics()
        self.assertIn('Academics', stats)

    def test_get_department_performance(self):
        """Test department performance"""
        perf = self.service.get_department_performance()
        self.assertIn('Academic Affairs', perf)

    def test_generate_priority_chart(self):
        """Test priority chart generation"""
        path = self.service.generate_priority_pie_chart('/tmp/test_reports/priority.png')
        self.assertTrue(os.path.exists(path))

    def test_generate_category_chart(self):
        """Test category chart generation"""
        path = self.service.generate_category_bar_chart('/tmp/test_reports/category.png')
        self.assertTrue(os.path.exists(path))

    def test_generate_resolution_timeline(self):
        """Test resolution timeline chart"""
        path = self.service.generate_resolution_timeline_chart('/tmp/test_reports/timeline.png')
        self.assertTrue(os.path.exists(path))

    def test_generate_department_chart(self):
        """Test department performance chart"""
        path = self.service.generate_department_performance_chart('/tmp/test_reports/dept.png')
        self.assertTrue(os.path.exists(path))

    def test_generate_all_charts(self):
        """Test generating all charts"""
        charts = self.service.generate_all_charts()
        self.assertEqual(len(charts), 7)

    def test_export_data(self):
        """Test data export"""
        data = self.service.export_data()
        self.assertIn('statistics', data)

    def test_generate_csv_report(self):
        """Test CSV report generation"""
        path = self.service.generate_csv_report('/tmp/test_reports/report.csv')
        self.assertTrue(os.path.exists(path))


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""

    def test_end_to_end_classification_and_priority(self):
        """Test end-to-end complaint processing"""
        classifier = ComplaintClassifier()
        priority_mgr = PriorityManager()

        description = "The WiFi connection in Hostel Block A has been completely down for three days"
        
        # Classify
        category, confidence = classifier.predict_category(description)
        self.assertIsNotNone(category)
        
        # Assign priority
        priority = priority_mgr.assign_priority(description, category)
        self.assertIsNotNone(priority)
        
        # Get department
        department = priority_mgr.get_assigned_department(category)
        self.assertIsNotNone(department)

    def test_notification_flow(self):
        """Test complete notification flow"""
        notification_svc = NotificationService()
        
        # Simulate complaint lifecycle
        notification_svc.send_acknowledgment(1)
        notification_svc.send_status_notification(1)
        notification_svc.send_resolution_notification(1)
        
        history = notification_svc.get_notification_history(1)
        self.assertEqual(len(history), 3)

    def test_analytics_pipeline(self):
        """Test complete analytics pipeline"""
        analytics = AnalyticsService(output_dir='/tmp/test_reports_full')
        
        # Get all data
        stats = analytics.get_overall_statistics()
        priority_dist = analytics.get_priority_distribution()
        category_stats = analytics.get_category_statistics()
        dept_perf = analytics.get_department_performance()
        
        # Generate all charts
        charts = analytics.generate_all_charts()
        
        # Verify all charts were created
        for name, path in charts.items():
            self.assertTrue(os.path.exists(path), f"Chart {name} not created at {path}")


if __name__ == '__main__':
    unittest.main(verbosity=2)
