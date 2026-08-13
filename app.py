"""
AI-Enabled Student Complaint Redressal and Resolution Tracking Portal
Main Flask Application
"""

from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from complaint_classifier import ComplaintClassifier
from priority_manager import PriorityManager
from notification_service import NotificationService
from analytics_service import AnalyticsService
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'complaint-portal-secret-key-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///complaints.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Initialize AI services
classifier = ComplaintClassifier()
priority_mgr = PriorityManager()
notification_svc = NotificationService()
analytics_svc = AnalyticsService()


# ============ Database Models ============

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(15))
    department = db.Column(db.String(50))
    year = db.Column(db.String(10))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'roll_number': self.roll_number,
            'email': self.email,
            'phone': self.phone,
            'department': self.department,
            'year': self.year,
            'created_at': self.created_at.isoformat()
        }


class Complaint(db.Model):
    __tablename__ = 'complaints'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50))
    sub_category = db.Column(db.String(50))
    priority = db.Column(db.String(20))
    status = db.Column(db.String(20), default='Submitted')
    assigned_dept = db.Column(db.String(50))
    assigned_to = db.Column(db.String(100))
    resolution_notes = db.Column(db.Text)
    document_path = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)

    student = db.relationship('Student', backref=db.backref('complaints', lazy=True))

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_name': self.student.name if self.student else 'Unknown',
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'sub_category': self.sub_category,
            'priority': self.priority,
            'status': self.status,
            'assigned_dept': self.assigned_dept,
            'assigned_to': self.assigned_to,
            'resolution_notes': self.resolution_notes,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }


class Department(db.Model):
    __tablename__ = 'departments'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    head = db.Column(db.String(100))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(15))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'head': self.head,
            'email': self.email,
            'phone': self.phone
        }


class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id'), nullable=False)
    recipient_type = db.Column(db.String(20))  # 'student' or 'admin'
    recipient_id = db.Column(db.Integer)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(20))  # 'status_update', 'reminder', 'resolution'
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    complaint = db.relationship('Complaint', backref=db.backref('notifications', lazy=True))


# ============ Routes ============

@app.route('/')
def home():
    """Home page with portal statistics"""
    total_complaints = Complaint.query.count()
    pending = Complaint.query.filter_by(status='Submitted').count()
    in_progress = Complaint.query.filter_by(status='In Progress').count()
    resolved = Complaint.query.filter_by(status='Resolved').count()
    return render_template('home.html',
                           total=total_complaints,
                           pending=pending,
                           in_progress=in_progress,
                           resolved=resolved)


@app.route('/submit_complaint', methods=['GET', 'POST'])
def submit_complaint():
    """Submit a new complaint with AI classification"""
    if request.method == 'POST':
        student_id = request.form.get('student_id')
        title = request.form.get('title')
        description = request.form.get('description')

        # AI Classification
        predicted_category, confidence = classifier.predict_category(description)
        predicted_priority = priority_mgr.assign_priority(description, predicted_category)

        # Determine assignment department
        dept = priority_mgr.get_assigned_department(predicted_category)

        complaint = Complaint(
            student_id=student_id,
            title=title,
            description=description,
            category=predicted_category,
            priority=predicted_priority,
            assigned_dept=dept,
            status='Submitted'
        )
        db.session.add(complaint)
        db.session.commit()

        # Send notification
        notification_svc.send_status_notification(complaint.id)

        return redirect(url_for('complaint_details', complaint_id=complaint.id))

    students = Student.query.all()
    return render_template('submit_complaint.html', students=students)


@app.route('/complaint/<int:complaint_id>')
def complaint_details(complaint_id):
    """View complaint details"""
    complaint = Complaint.query.get_or_404(complaint_id)
    notifications = Notification.query.filter_by(complaint_id=complaint_id).all()
    return render_template('complaint_details.html',
                           complaint=complaint,
                           notifications=notifications)


@app.route('/api/classify', methods=['POST'])
def classify_complaint():
    """API endpoint for AI classification"""
    data = request.get_json()
    description = data.get('description', '')
    category, confidence = classifier.predict_category(description)
    priority = priority_mgr.assign_priority(description, category)
    return jsonify({
        'category': category,
        'confidence': round(confidence, 2),
        'priority': priority,
        'assigned_department': priority_mgr.get_assigned_department(category)
    })


@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard with analytics"""
    stats = analytics_svc.get_overall_statistics()
    priority_distribution = analytics_svc.get_priority_distribution()
    category_stats = analytics_svc.get_category_statistics()
    resolution_timeline = analytics_svc.get_resolution_timeline()
    dept_performance = analytics_svc.get_department_performance()

    return render_template('admin_dashboard.html',
                           stats=stats,
                           priority_dist=priority_distribution,
                           category_stats=category_stats,
                           resolution_timeline=resolution_timeline,
                           dept_performance=dept_performance)


@app.route('/admin/update_status/<int:complaint_id>', methods=['POST'])
def update_status(complaint_id):
    """Update complaint status"""
    complaint = Complaint.query.get_or_404(complaint_id)
    new_status = request.form.get('status')
    resolution_notes = request.form.get('resolution_notes', '')
    assigned_to = request.form.get('assigned_to', '')

    complaint.status = new_status
    complaint.resolution_notes = resolution_notes
    complaint.assigned_to = assigned_to

    if new_status == 'Resolved':
        complaint.resolved_at = datetime.utcnow()

    db.session.commit()

    # Send notification
    notification_svc.send_status_notification(complaint_id)

    return redirect(url_for('complaint_details', complaint_id=complaint_id))


@app.route('/api/analytics/export')
def export_analytics():
    """Export analytics data"""
    data = analytics_svc.export_data()
    return jsonify(data)


# ============ Database Initialization ============

def init_db():
    """Initialize database with sample data"""
    with app.app_context():
        db.create_all()

        if Student.query.count() == 0:
            # Sample students
            students_data = [
                {'name': 'Rahul Sharma', 'roll_number': 'CS2021001', 'email': 'rahul@university.edu', 'phone': '9876543210', 'department': 'Computer Science', 'year': '3rd'},
                {'name': 'Priya Patel', 'roll_number': 'EE2021045', 'email': 'priya@university.edu', 'phone': '9876543211', 'department': 'Electronics', 'year': '2nd'},
                {'name': 'Amit Kumar', 'roll_number': 'ME2022012', 'email': 'amit@university.edu', 'phone': '9876543212', 'department': 'Mechanical', 'year': '4th'},
                {'name': 'Sneha Gupta', 'roll_number': 'CS2022033', 'email': 'sneha@university.edu', 'phone': '9876543213', 'department': 'Computer Science', 'year': '2nd'},
                {'name': 'Vikram Singh', 'roll_number': 'CE2021078', 'email': 'vikram@university.edu', 'phone': '9876543214', 'department': 'Civil Engineering', 'year': '3rd'},
                {'name': 'Anjali Verma', 'roll_number': 'EE2022019', 'email': 'anjali@university.edu', 'phone': '9876543215', 'department': 'Electronics', 'year': '2nd'},
                {'name': 'Rohit Malhotra', 'roll_number': 'CS2023005', 'email': 'rohit@university.edu', 'phone': '9876543216', 'department': 'Computer Science', 'year': '1st'},
                {'name': 'Divya Nair', 'roll_number': 'ME2021067', 'email': 'divya@university.edu', 'phone': '9876543217', 'department': 'Mechanical', 'year': '3rd'},
            ]
            for s in students_data:
                db.session.add(Student(**s))

            # Sample departments
            departments_data = [
                {'name': 'Academic Affairs', 'head': 'Dr. S. Kumar', 'email': 'academic@university.edu', 'phone': '011-2345-6789'},
                {'name': 'Hostel Administration', 'head': 'Mr. R. Gupta', 'email': 'hostel@university.edu', 'phone': '011-2345-6790'},
                {'name': 'Examination Cell', 'head': 'Dr. M. Sharma', 'email': 'exams@university.edu', 'phone': '011-2345-6791'},
                {'name': 'Transport Division', 'head': 'Mr. P. Yadav', 'email': 'transport@university.edu', 'phone': '011-2345-6792'},
                {'name': 'Infrastructure & Maintenance', 'head': 'Mr. K. Singh', 'email': 'infra@university.edu', 'phone': '011-2345-6793'},
                {'name': 'Student Welfare', 'head': 'Dr. A. Joshi', 'email': 'welfare@university.edu', 'phone': '011-2345-6794'},
            ]
            for d in departments_data:
                db.session.add(Department(**d))

            db.session.commit()

            # Generate sample complaints
            generate_sample_complaints()


def generate_sample_complaints():
    """Generate sample complaints for demonstration"""
    sample_complaints = [
        {'student_id': 1, 'title': 'WiFi Not Working in Hostel Block A', 'description': 'The WiFi connection in Hostel Block A has been completely down for the past three days. Students are unable to access online study materials and submit assignments. Multiple complaints have been raised but no action taken.', 'category': 'Infrastructure', 'sub_category': 'WiFi/Internet', 'priority': 'High', 'status': 'In Progress', 'assigned_dept': 'Infrastructure & Maintenance'},
        {'student_id': 2, 'title': 'Mess Food Quality Complaint', 'description': 'The quality of food served in the mess has deteriorated significantly. Today breakfast consisted of stale bread and cold tea. Several students are experiencing stomach issues due to the poor hygiene standards.', 'category': 'Hostel', 'sub_category': 'Mess/Food', 'priority': 'High', 'status': 'Submitted', 'assigned_dept': 'Hostel Administration'},
        {'student_id': 3, 'title': 'Examination Schedule Conflict', 'description': 'Two major examinations are scheduled on the same day - Computer Networks and Digital Signal Processing. Both are core subjects and I have not had enough time to prepare. Request rescheduling.', 'category': 'Examination', 'sub_category': 'Schedule Conflict', 'priority': 'Critical', 'status': 'Submitted', 'assigned_dept': 'Examination Cell'},
        {'student_id': 4, 'title': 'Bus Route Missing for New Area', 'description': 'A new residential area has come up near the college but the college bus does not cover this route. Many students living in that area are facing difficulty in daily commute.', 'category': 'Transportation', 'sub_category': 'Route Issue', 'priority': 'Medium', 'status': 'Submitted', 'assigned_dept': 'Transport Division'},
        {'student_id': 5, 'title': 'Lab Equipment Not Working', 'description': 'The oscilloscopes in the Electronics Lab are not functioning properly. The display shows erratic readings and some units do not power on at all. This is affecting our practical experiments.', 'category': 'Academics', 'sub_category': 'Lab Equipment', 'priority': 'High', 'status': 'Resolved', 'assigned_dept': 'Academic Affairs', 'resolved_at': datetime.utcnow()},
        {'student_id': 6, 'title': 'Library Books Not Available', 'description': 'Required reference books for Data Structures course are not available in the library. The catalog shows they are available but when checked, they are missing from the shelves.', 'category': 'Academics', 'sub_category': 'Library', 'priority': 'Medium', 'status': 'In Progress', 'assigned_dept': 'Academic Affairs'},
        {'student_id': 7, 'title': 'Hot Water Not Available in Hostel', 'description': 'Geysers in Hostel Block B are not providing hot water since last week. Students are facing health issues due to cold showers, especially during this winter season.', 'category': 'Hostel', 'sub_category': 'Facilities', 'priority': 'Critical', 'status': 'Submitted', 'assigned_dept': 'Hostel Administration'},
        {'student_id': 8, 'title': 'Road Damage Near Campus Gate', 'description': 'The main road leading to the campus gate has developed large potholes after recent rainfall. This is causing inconvenience and safety hazard for vehicles entering and exiting the campus.', 'category': 'Infrastructure', 'sub_category': 'Road Maintenance', 'priority': 'Medium', 'status': 'In Progress', 'assigned_dept': 'Infrastructure & Maintenance'},
        {'student_id': 1, 'title': 'Scholarship Amount Not Credited', 'description': 'My merit scholarship amount for this semester has not been credited to my account. It was supposed to be credited by last month but still pending. Request urgent action.', 'category': 'Academics', 'sub_category': 'Scholarship', 'priority': 'High', 'status': 'Submitted', 'assigned_dept': 'Academic Affairs'},
        {'student_id': 3, 'title': 'Canteen Overpricing Complaint', 'description': 'The canteen has increased prices significantly without prior notice. A meal that cost Rs. 50 last semester now costs Rs. 80. The quality has not improved proportionally.', 'category': 'Hostel', 'sub_category': 'Canteen', 'priority': 'Low', 'status': 'Submitted', 'assigned_dept': 'Student Welfare'},
        {'student_id': 5, 'title': 'Projector Not Working in Classroom', 'description': 'The projector in Room 301 is not working properly. The image is blurry and colors are distorted. This is affecting the quality of lectures and presentations.', 'category': 'Infrastructure', 'sub_category': 'Classroom Equipment', 'priority': 'Medium', 'status': 'Resolved', 'assigned_dept': 'Infrastructure & Maintenance', 'resolved_at': datetime.utcnow()},
        {'student_id': 2, 'title': 'Bus Breakdown During College Hours', 'description': 'The college bus Route 5 broke down near the highway junction today morning, leaving 40 students stranded for over 2 hours. No backup arrangement was provided.', 'category': 'Transportation', 'sub_category': 'Vehicle Issue', 'priority': 'Critical', 'status': 'Submitted', 'assigned_dept': 'Transport Division'},
    ]

    import random
    for c in sample_complaints:
        created = datetime.utcnow()
        if c.get('resolved_at'):
            resolved = c['resolved_at']
        else:
            resolved = None

        complaint = Complaint(
            student_id=c['student_id'],
            title=c['title'],
            description=c['description'],
            category=c['category'],
            sub_category=c['sub_category'],
            priority=c['priority'],
            status=c['status'],
            assigned_dept=c['assigned_dept'],
            created_at=created,
            resolved_at=resolved
        )
        db.session.add(complaint)

    db.session.commit()


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
