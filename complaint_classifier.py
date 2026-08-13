"""
Complaint Classifier Module
Uses Natural Language Processing (NLP) and Machine Learning to automatically
categorize student complaints into predefined categories using TF-IDF and
Support Vector Classification.
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
import pickle
import os


class ComplaintClassifier:
    """
    AI-powered complaint categorization using ML.
    
    Categories:
    - Academics: Complaints related to courses, faculty, labs, exams, library
    - Hostel: Complaints about food, facilities, room issues, hygiene
    - Examination: Complaints about exam schedules, results, evaluation
    - Transportation: Complaints about buses, routes, timing, vehicles
    - Infrastructure: Complaints about buildings, roads, WiFi, classrooms
    - Student Welfare: Complaints about scholarships, counseling, activities
    """

    CATEGORIES = [
        'Academics', 'Hostel', 'Examination',
        'Transportation', 'Infrastructure', 'Student Welfare'
    ]

    def __init__(self, model_path=None):
        self.model_path = model_path or 'models/classifier_model.pkl'
        self.label_encoder = LabelEncoder()
        self.pipeline = None
        self.is_trained = False
        
        # Training data
        self.training_texts = []
        self.training_labels = []
        self._prepare_training_data()
        
        self._train_model()

    def _prepare_training_data(self):
        """Prepare comprehensive training data for complaint classification"""
        
        # Academics category training samples
        academics_samples = [
            "The professor is not teaching the subject properly and students are not understanding",
            "Lab equipment in computer science department is outdated and not working",
            "Course syllabus has not been updated according to latest industry standards",
            "Faculty members are not available during office hours for doubt clearing",
            "The laboratory practical sessions are not conducted regularly as per schedule",
            "Reference books needed for the semester are not available in the library",
            "The grading system seems unfair and marks distribution is not transparent",
            "Online classes are not interactive and students find it difficult to engage",
            "The academic calendar has too many overlapping assignments and deadlines",
            "Practical marks are not being given properly in the lab examinations",
            "Scholarship application process is very complicated and time consuming",
            "The new curriculum changes were not communicated to students in advance",
            "Faculty members are taking leaves frequently affecting regular classes",
            "The research projects given to students are too advanced for their level",
            "Library is not open during evening hours when students need to study",
            "The Wi-Fi in the computer lab is very slow affecting online research work",
            "Course registration process is confusing and many students face issues",
            "The academic advisor is not providing proper guidance for course selection",
            "Internship opportunities are not being shared with students on time",
            "The tutorial classes are not helping students understand complex topics",
            "Marks obtained in the midterm exam do not reflect the actual performance",
            "The project submission deadline is too short for complex engineering projects",
            "Guest lectures are not being organized as promised in the academic plan",
            "The study material provided is outdated and does not cover recent developments",
            "Students are not getting proper feedback on their assignment submissions",
            "The number of credits assigned to elective courses seems unbalanced",
            "There is no proper mentorship program for first year students",
            "The academic portal shows incorrect attendance records for several students",
            "The department does not provide adequate resources for practical experiments",
            "Students are not informed about upcoming academic events and workshops",
        ]

        # Hostel category training samples
        hostel_samples = [
            "The mess food quality is very poor and not hygienic for consumption",
            "The hostel room is too small for two students and lacks proper ventilation",
            "Hot water is not available in the hostel bathrooms during morning hours",
            "The hostel warden is not responding to maintenance complaints promptly",
            "The common room facilities in the hostel are in a dilapidated condition",
            "Night security in the hostel is inadequate and students feel unsafe",
            "The mess timings are not convenient for students attending evening classes",
            "Laundry facilities in the hostel are insufficient for the number of residents",
            "The hostel WiFi speed is extremely slow compared to academic block WiFi",
            "Pests and insects are frequently found in the hostel rooms and corridors",
            "The hostel dining hall is overcrowded during peak meal hours",
            "Cleaners are not maintaining the hostel corridors and common areas properly",
            "The bed in the hostel room is broken and replacement request was ignored",
            "Power cuts in the hostel are frequent and backup generators are not working",
            "The mess menu is repetitive and lacks nutritional variety for students",
            "Roommate issues are not being addressed by the hostel administration",
            "The hostel fees increase was not justified and students were not informed",
            "Water supply in the hostel is irregular and tanks run dry frequently",
            "The hostel notice board is not updated with important announcements",
            "Visiting hours policy in the hostel is too restrictive for students",
            "The mess staff is not following proper hygiene protocols during food preparation",
            "Hostel students are not allowed to use the kitchen for basic cooking needs",
            "The hostel building needs painting and repair work urgently",
            "Canteen prices in the hostel complex have increased without quality improvement",
            "The hostel common TV and entertainment facilities are not functioning",
            "Students are not getting proper study tables and chairs in hostel rooms",
            "The hostel medical facility is not available during night hours",
            "Complaints about noisy neighbors in the hostel are not being addressed",
            "The hostel has no proper gymnasium or exercise facility for residents",
            "Garbage disposal system in the hostel area is poorly maintained",
        ]

        # Examination category training samples
        examination_samples = [
            "Two major examinations are scheduled on the same day creating conflict",
            "The exam results were declared late causing anxiety among students",
            "The question paper contained questions from chapters not yet covered",
            "Revaluation request process is too lengthy and complicated for students",
            "The examination hall seating arrangement is causing discomfort",
            "Supplementary examination dates were not communicated properly",
            "The practical examination was conducted without proper evaluation criteria",
            "Answer sheets are not being returned to students for review",
            "The examination schedule does not provide adequate gap between papers",
            "Online examination platform crashed during the test affecting many students",
            "The grading rubric was not shared before the examination",
            "Students with medical emergencies are not getting proper consideration",
            "The internal marks distribution is not transparent to students",
            "Final examination timetable was changed at the last minute",
            "The viva voce examination was conducted without prior preparation time",
            "Exam invigilators are not following proper protocols during tests",
            "The answer book evaluation seems biased for certain subjects",
            "Practical examination equipment was faulty during the test",
            "Students were not given proper instructions before the online exam",
            "The result publication date was delayed without any official communication",
            "Backlog examination fees are too high for students to afford",
            "The examination center is too far from the main campus for some students",
            "Students with disabilities are not getting adequate examination accommodations",
            "The question paper pattern was changed without prior notification",
            "Makeup examination requests are not being processed in timely manner",
            "The evaluation criteria for project examination is not clearly defined",
            "Students are not allowed to use scientific calculators in mathematics exams",
            "The examination hall does not have proper cooling or ventilation",
            "Result discrepancies between different subjects need proper investigation",
            "The exam schedule does not consider students with conflicting course loads",
        ]

        # Transportation category training samples
        transportation_samples = [
            "The college bus is frequently late causing students to miss morning classes",
            "New bus route needed for students living in the recently developed area",
            "The bus capacity is insufficient during peak hours causing overcrowding",
            "Bus breakdown on highway stranded students for several hours without backup",
            "The transportation fees have increased significantly without service improvement",
            "Bus schedule does not accommodate students attending evening extra classes",
            "The bus driver is not following the designated route properly",
            "AC bus service is not available for routes with long travel distances",
            "Students are not getting proper seats in the college bus during peak time",
            "The bus stop near campus is not safe especially during evening hours",
            "Bus timings do not match with the class schedule causing students to be late",
            "The transportation department does not respond to route change requests",
            "Students from remote areas are not covered by any bus route",
            "The bus maintenance is poor and vehicles frequently break down on route",
            "No facility for students to carry large books and project materials on bus",
            "The bus pass renewal process is lengthy and complicated for students",
            "Weekend transportation service is not available for day scholars",
            "The bus conductor is not collecting passes properly from students",
            "Bus route 3 covers too much distance making it the slowest route",
            "Students complain about the quality of buses being too old and uncomfortable",
            "No provision for emergency transportation during college events",
            "The bus service during monsoon season is unreliable and unsafe",
            "Students are not informed about route changes or schedule modifications",
            "The transportation department does not have a complaint resolution mechanism",
            "Bus service is cancelled frequently without prior notice to students",
            "The bus fare for day scholars is too expensive compared to other colleges",
            "No separate bus service for female students going to distant locations",
            "The bus loading point is too far from the main college building",
            "Students find it difficult to get back from college after late classes",
            "The bus service quality has deteriorated significantly over the past semester",
        ]

        # Infrastructure category training samples
        infrastructure_samples = [
            "The classroom projector is not working and affecting the quality of lectures",
            "The WiFi network in the campus is extremely slow and frequently disconnects",
            "The main road leading to campus has developed dangerous potholes after rain",
            "The computer lab has insufficient number of working computers for all students",
            "The campus building needs urgent repair work as cracks have appeared on walls",
            "The parking facility is inadequate for both staff and student vehicles",
            "The air conditioning in the seminar hall is not functioning properly",
            "The campus garden and green areas are not maintained and look neglected",
            "The washrooms in the academic block are not clean and lack basic amenities",
            "The campus network is down frequently affecting online classes and submissions",
            "The auditorium sound system is not working properly for college events",
            "The sports complex facilities are in poor condition and need renovation",
            "The campus has insufficient lighting in corridors and staircases",
            "The water cooler in the main building is not providing clean drinking water",
            "The campus security cameras are not functioning in several key areas",
            "The laboratory ventilation system is not adequate for chemistry experiments",
            "The campus entrance gate is too narrow causing traffic congestion",
            "The electrical wiring in the old building is outdated and needs replacement",
            "The campus does not have adequate fire safety equipment in all buildings",
            "The seminar room chairs are broken and uncomfortable for long lectures",
            "The campus WiFi password is changed frequently without notifying students",
            "The loading and unloading area is too congested during college hours",
            "The campus boundary wall has damaged sections that need immediate repair",
            "The computer network cables in the building are poorly managed and exposed",
            "The campus does not have proper signage for different departments and rooms",
            "The lecture halls are too small for the number of students enrolled",
            "The campus drainage system is not working properly during heavy rainfall",
            "The computer science lab software licenses have expired and need renewal",
            "The campus lift is frequently out of order affecting students with disabilities",
            "The rooftop water tanks are leaking and causing damage to lower floors",
        ]

        # Student Welfare category training samples
        student_welfare_samples = [
            "The scholarship amount has not been credited to my account this semester",
            "The student counseling services are not easily accessible on campus",
            "The college does not organize adequate extracurricular activities for students",
            "The anti-ragging committee needs to be more active and responsive",
            "The career guidance cell is not providing useful information about placements",
            "The student health center does not have adequate medical facilities",
            "The cultural festival organization needs more student participation opportunities",
            "The mental health support services are not properly promoted on campus",
            "The student representation in college committees is inadequate",
            "The campus does not have proper facilities for differently-abled students",
            "The student ID card renewal process is unnecessarily complicated",
            "The alumni network events are not being organized regularly for current students",
            "The student grievance redressal mechanism is too slow and ineffective",
            "The college does not provide adequate financial aid information to needy students",
            "The student council elections process is not transparent and fair",
            "The campus does not have a proper student club management system",
            "The sports scholarships are not being awarded based on proper criteria",
            "The student exchange program information is not shared with interested students",
            "The campus lacks proper recreation facilities for student relaxation",
            "The student feedback mechanism is not taken seriously by the administration",
            "The college does not support students participating in national competitions",
            "The student accommodation for exchange visitors is not properly arranged",
            "The campus does not have a student entrepreneurship cell for innovation",
            "The student magazine and publication opportunities are very limited",
            "The college does not provide adequate insurance coverage for student activities",
            "The student volunteer programs are not well organized and coordinated",
            "The campus does not have a proper student achievement recognition system",
            "The student community service programs are not being encouraged by college",
            "The student mentorship program between seniors and juniors is not active",
            "The college does not provide adequate support for student startup initiatives",
        ]

        self.training_texts.extend(academics_samples)
        self.training_labels.extend(['Academics'] * len(academics_samples))
        
        self.training_texts.extend(hostel_samples)
        self.training_labels.extend(['Hostel'] * len(hostel_samples))
        
        self.training_texts.extend(examination_samples)
        self.training_labels.extend(['Examination'] * len(examination_samples))
        
        self.training_texts.extend(transportation_samples)
        self.training_labels.extend(['Transportation'] * len(transportation_samples))
        
        self.training_texts.extend(infrastructure_samples)
        self.training_labels.extend(['Infrastructure'] * len(infrastructure_samples))
        
        self.training_texts.extend(student_welfare_samples)
        self.training_labels.extend(['Student Welfare'] * len(student_welfare_samples))

    def _train_model(self):
        """Train the classification pipeline"""
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=5000,
                ngram_range=(1, 2),
                min_df=1,
                max_df=0.95,
                sublinear_tf=True
            )),
            ('clf', LinearSVC(C=1.0, class_weight='balanced', max_iter=10000))
        ])
        
        self.pipeline.fit(self.training_texts, self.training_labels)
        self.is_trained = True

    def predict_category(self, text):
        """
        Predict the category of a complaint and return confidence score.
        
        Returns:
            tuple: (predicted_category, confidence_score)
        """
        if not self.is_trained:
            self._train_model()
        
        prediction = self.pipeline.predict([text])[0]
        
        # Calculate confidence using decision function
        decision_values = self.pipeline.decision_function([text])[0]
        confidence = self._normalize_confidence(decision_values)
        
        return prediction, confidence

    def _normalize_confidence(self, decision_values):
        """Normalize decision function values to a 0-1 confidence score"""
        max_val = max(abs(decision_values))
        if max_val > 0:
            return min(1.0, max(abs(d) for d in decision_values) / (max_val * 2))
        return 0.5

    def get_all_categories(self):
        """Return list of all supported categories"""
        return self.CATEGORIES

    def classify_batch(self, texts):
        """Classify multiple texts at once"""
        if not self.is_trained:
            self._train_model()
        
        predictions = self.pipeline.predict(texts)
        return list(predictions)

    def save_model(self):
        """Save the trained model to disk"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'pipeline': self.pipeline,
                'label_encoder': self.label_encoder,
                'categories': self.CATEGORIES
            }, f)

    def load_model(self):
        """Load a previously saved model"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)
                self.pipeline = data['pipeline']
                self.label_encoder = data['label_encoder']
                self.CATEGORIES = data['categories']
                self.is_trained = True
            return True
        return False
