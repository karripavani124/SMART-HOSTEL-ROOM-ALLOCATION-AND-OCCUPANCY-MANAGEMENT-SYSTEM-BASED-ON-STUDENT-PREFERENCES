"""
Run all tests and generate analytical charts for the report.
"""

import sys
import os
import unittest
import matplotlib
matplotlib.use('Agg')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from complaint_classifier import ComplaintClassifier
from priority_manager import PriorityManager
from notification_service import NotificationService
from analytics_service import AnalyticsService

def run_tests():
    """Run all unit tests"""
    print("=" * 60)
    print("RUNNING UNIT TESTS")
    print("=" * 60)
    
    loader = unittest.TestLoader()
    suite = loader.discover(os.path.dirname(os.path.abspath(__file__)), pattern='test_*.py')
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print(f"\nTests Run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    return result.wasSuccessful()

def generate_all_charts():
    """Generate all analytical charts for the report"""
    print("\n" + "=" * 60)
    print("GENERATING ANALYTICAL CHARTS")
    print("=" * 60)
    
    analytics = AnalyticsService(output_dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reports'))
    charts = analytics.generate_all_charts()
    
    for name, path in charts.items():
        print(f"  ✓ Generated: {os.path.basename(path)}")
    
    return charts

def demo_classification():
    """Demonstrate the AI classification system"""
    print("\n" + "=" * 60)
    print("AI CLASSIFICATION DEMO")
    print("=" * 60)
    
    classifier = ComplaintClassifier()
    priority_mgr = PriorityManager()
    
    test_complaints = [
        "The WiFi connection in Hostel Block A has been completely down for the past three days. Students are unable to access online study materials.",
        "Two major examinations are scheduled on the same day. Both are core subjects and I have not had enough time to prepare.",
        "The mess food quality is very poor and not hygienic. Several students are experiencing stomach issues.",
        "The college bus broke down near the highway junction leaving 40 students stranded for over 2 hours.",
        "The classroom projector is not working properly. The image is blurry and colors are distorted.",
        "The scholarship amount for this semester has not been credited to my account."
    ]
    
    results = []
    for complaint in test_complaints:
        category, confidence = classifier.predict_category(complaint)
        priority = priority_mgr.assign_priority(complaint, category)
        dept = priority_mgr.get_assigned_department(category)
        results.append({
            'complaint': complaint[:60] + '...',
            'category': category,
            'confidence': round(confidence, 2),
            'priority': priority,
            'department': dept
        })
        print(f"  Category: {category:>20} | Priority: {priority:>8} | Dept: {dept}")
        print(f"  Text: {complaint[:80]}...")
        print(f"  Confidence: {confidence:.2%}")
        print()
    
    return results

def demo_priority_system():
    """Demonstrate the priority assignment system"""
    print("=" * 60)
    print("PRIORITY ASSIGNMENT DEMO")
    print("=" * 60)
    
    priority_mgr = PriorityManager()
    
    test_cases = [
        ("Emergency! Electrical fire in building, students trapped", None),
        ("WiFi is down in hostel for 3 days, no internet for studies", "Infrastructure"),
        ("Mess food is not good today, need better quality", "Hostel"),
        ("Bus route should be extended to new area", "Transportation"),
        ("Two exams on same day, need schedule change", "Examination"),
        ("Library books are not available on shelves", "Academics"),
    ]
    
    for text, category in test_cases:
        priority = priority_mgr.assign_priority(text, category)
        print(f"  Priority: {priority:>8} | Text: {text[:50]}...")
    
    print()

if __name__ == '__main__':
    print("\nAI-Enabled Student Complaint Redressal Portal")
    print("Test Suite and Chart Generation\n")
    
    # Run tests
    success = run_tests()
    
    # Generate charts
    charts = generate_all_charts()
    
    # Demo classification
    demo_classification()
    
    # Demo priority
    demo_priority_system()
    
    print("\n" + "=" * 60)
    if success:
        print("ALL TESTS PASSED SUCCESSFULLY!")
    else:
        print("SOME TESTS FAILED - Please review above")
    print("=" * 60)
