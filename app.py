from flask import Flask, render_template, url_for, flash, redirect, request, Blueprint
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import datetime

# --- Application Setup ---
app = Flask(__name__)
app.config['SECRET_KEY'] = 'a-super-secret-key-that-you-should-change'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# --- Database & Login Manager ---
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Database Models ---
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    user_type = db.Column(db.String(20), nullable=False, default='learner')
    assignments = db.relationship('Assignment', backref='user_assigned', lazy=True)
    # Added relationship to the new Assessment model
    assessments = db.relationship('Assessment', backref='user_assessed', lazy=True)

class Assignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    due_date = db.Column(db.DateTime, nullable=False)
    priority = db.Column(db.String(20), nullable=False, default='Low')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    completed = db.Column(db.Boolean, default=False)

# Added the Assessment model
class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # e.g., 'Exam', 'Quiz', 'Project'
    due_date = db.Column(db.DateTime, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    completed = db.Column(db.Boolean, default=False)

class TimetableEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    day_of_week = db.Column(db.String(10), nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    course = db.Column(db.String(100), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# --- Static Data for Career Coaching ---
STUDY_FIELDS_NAMIBIA = {
    "Science, Technology, Engineering & Mathematics (STEM)": [
        "Computer Science & Cyber Security", "Information Technology",
        "Data Science & Artificial Intelligence", "Engineering (Civil, Mechanical, Electrical, Mining, Chemical, etc.)",
        "Architecture & Construction Studies", "Environmental Science & Natural Resources",
        "Agriculture & Fisheries Science", "Mathematics, Physics, Chemistry, and Biology"
    ],
    "Health & Medical Sciences": [
        "Medicine & Surgery (MBChB)", "Nursing & Midwifery", "Pharmacy", "Dentistry",
        "Public Health", "Biomedical Sciences", "Medical Laboratory Sciences",
        "Nutrition & Dietetics", "Clinical Psychology & Mental Health"
    ],
    "Education & Training": [
        "Primary Education", "Secondary Education (various subjects: Math, Science, History, etc.)",
        "Early Childhood Development", "Adult Education & Lifelong Learning",
        "Educational Management & Leadership", "Technical & Vocational Education Training (TVET)"
    ],
    "Business, Management & Economics": [
        "Business Administration (BBA)", "Accounting & Finance", "Marketing & Branding",
        "Entrepreneurship & Innovation", "Human Resources Management", "Supply Chain & Logistics",
        "Economics & Development Studies", "Banking & Risk Management",
        "Tourism, Hospitality & Event Management"
    ],
    "Law, Politics & Governance": [
        "Law (LLB)", "Public Administration", "Political Science & Governance",
        "International Relations & Diplomacy", "Criminology & Security Studies",
        "Peace & Conflict Resolution"
    ],
    "Social Sciences & Humanities": [
        "Sociology", "Psychology", "Social Work", "History, Archaeology & Heritage Studies",
        "Philosophy", "Languages & Linguistics (English, Oshiwambo, Afrikaans, etc.)",
        "Journalism, Media & Communication", "Geography & Development Studies"
    ],
    "Arts, Culture & Creative Industries": [
        "Fine Arts & Graphic Design", "Performing Arts (Music, Theatre, Dance)",
        "Fashion Design", "Film, Photography & Multimedia Production",
        "Literature & Creative Writing"
    ],
    "Vocational & Technical Training": [
        "Electrical Installation", "Plumbing & Pipefitting", "Welding & Metal Fabrication",
        "Carpentry & Joinery", "Motor Mechanics & Automotive Engineering",
        "Hospitality & Catering", "Beauty Therapy & Hairdressing", "Tailoring & Textile Technology"
    ],
    "Environmental, Natural Resources & Agriculture": [
        "Wildlife Management", "Forestry & Rangeland Studies",
        "Agriculture (Crop & Animal Science)", "Fisheries & Marine Science",
        "Water & Sanitation Engineering", "Renewable Energy Studies"
    ],
    "Specialized & Emerging Fields": [
        "Aviation (Pilot Training, Aeronautical Engineering)", "Maritime Studies",
        "Cybersecurity & Forensics", "Renewable Energy & Green Technology",
        "Artificial Intelligence & Robotics", "Space Science (Astronomy, Satellite Tech – growing interest in Namibia)"
    ]
}

NAMIBIAN_INSTITUTIONS = [
    "University of Namibia (UNAM)",
    "Namibia University of Science and Technology (NUST)",
    "International University of Management (IUM)",
    "Vocational Training Centres (VTCs) like Valombola, Rundu, Eenhana, Nakayale, etc.",
    "Specialized colleges (nursing, police, arts, etc.)"
]

# --- Helper Functions for JSON Serialization ---
def assignment_to_dict(assignment):
    """
    Converts an Assignment object to a dictionary for JSON serialization.
    """
    return {
        'id': assignment.id,
        'title': assignment.title,
        'description': assignment.description,
        'due_date': assignment.due_date.isoformat(),
        'priority': assignment.priority,
        'completed': assignment.completed
    }

def assessment_to_dict(assessment):
    """
    Converts an Assessment object to a dictionary for JSON serialization.
    """
    return {
        'id': assessment.id,
        'title': assessment.title,
        'type': assessment.type,
        'due_date': assessment.due_date.isoformat(),
        'completed': assessment.completed
    }

# --- Routes (URLs) ---
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Check your username and password.', 'danger')
    return render_template('index.html', now=datetime.datetime.now())

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user:
            flash('Username already exists.', 'danger')
            return redirect(url_for('register'))
            
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password, user_type='learner')
        db.session.add(new_user)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('login'))
    return render_template('index.html', now=datetime.datetime.now())

@app.route('/dashboard')
@login_required
def dashboard():
    all_assignments = Assignment.query.filter_by(user_id=current_user.id).order_by(Assignment.due_date).all()
    upcoming_assignments = [a for a in all_assignments if not a.completed and (a.due_date - datetime.datetime.now()).days <= 7]
    
    # Convert lists to dictionaries before passing them to the template
    upcoming_assignments_json = [assignment_to_dict(a) for a in upcoming_assignments]
    all_assignments_json = [assignment_to_dict(a) for a in all_assignments]
    
    # Fetch and convert assessments to JSON
    all_assessments = Assessment.query.filter_by(user_id=current_user.id).order_by(Assessment.due_date).all()
    upcoming_assessments = [a for a in all_assessments if not a.completed and (a.due_date - datetime.datetime.now()).days <= 7]
    upcoming_assessments_json = [assessment_to_dict(a) for a in upcoming_assessments]

    return render_template('dashboard.html', 
        upcoming_assignments=upcoming_assignments_json, 
        all_assignments=all_assignments_json,
        upcoming_assessments=upcoming_assessments_json,
        now=datetime.datetime.now())

@app.route('/assignments', methods=['GET'])
@login_required
def assignments():
    all_assignments = Assignment.query.filter_by(user_id=current_user.id).order_by(Assignment.due_date).all()
    # Convert to dictionaries for use in the template
    all_assignments_json = [assignment_to_dict(a) for a in all_assignments]

    return render_template('assignments.html', assignments=all_assignments_json, now=datetime.datetime.now())

@app.route('/assignments/add', methods=['POST'])
@login_required
def add_assignment():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        due_date_str = request.form.get('due_date')
        priority = request.form.get('priority')
        
        try:
            due_date = datetime.datetime.strptime(due_date_str, '%Y-%m-%d')
            new_assignment = Assignment(title=title, description=description, due_date=due_date, priority=priority, user_id=current_user.id)
            db.session.add(new_assignment)
            db.session.commit()
            flash('Assignment added successfully!', 'success')
        except Exception as e:
            flash(f'An error occurred: {e}', 'danger')
        
        return redirect(url_for('assignments'))

@app.route('/assignments/complete/<int:assignment_id>', methods=['POST'])
@login_required
def mark_assignment_complete(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)
    if assignment.user_id != current_user.id:
        flash('You do not have permission to do that.', 'danger')
        return redirect(url_for('assignments'))
    
    assignment.completed = True
    db.session.commit()
    flash('Assignment marked as complete!', 'success')
    return redirect(url_for('assignments'))

# --- New Route for Career Coaching ---
@app.route('/career_coach')
@login_required
def career_coach():
    return render_template('career_coach.html', fields=STUDY_FIELDS_NAMIBIA, institutions=NAMIBIAN_INSTITUTIONS, now=datetime.datetime.now())

# --- Routes for Timetable functionality ---
@app.route('/timetable')
@login_required
def timetable():
    timetable_entries = TimetableEntry.query.filter_by(user_id=current_user.id).all()
    # Create a dictionary to group entries by day of the week
    days_of_week = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    grouped_entries = {day: [] for day in days_of_week}
    for entry in timetable_entries:
        if entry.day_of_week in grouped_entries:
            grouped_entries[entry.day_of_week].append(entry)
    
    # Sort entries within each day by start time
    for day in grouped_entries:
        grouped_entries[day].sort(key=lambda x: x.start_time)
        
    return render_template('timetable.html', grouped_entries=grouped_entries, now=datetime.datetime.now())

@app.route('/add_timetable_entry', methods=['POST'])
@login_required
def add_timetable_entry():
    if request.method == 'POST':
        # The form fields in timetable.html are 'event', 'day', 'start_time', 'end_time'
        title = request.form.get('event')
        day_of_week = request.form.get('day')
        start_time_str = request.form.get('start_time')
        end_time_str = request.form.get('end_time')
        
        # The 'course' field is not in the form, so we can set it to None.
        course = request.form.get('course') 

        try:
            start_time = datetime.datetime.strptime(start_time_str, '%H:%M').time()
            end_time = datetime.datetime.strptime(end_time_str, '%H:%M').time()
            
            new_entry = TimetableEntry(
                title=title,
                day_of_week=day_of_week,
                start_time=start_time,
                end_time=end_time,
                course=course,
                user_id=current_user.id
            )
            db.session.add(new_entry)
            db.session.commit()
            flash('Timetable entry added successfully!', 'success')
        except Exception as e:
            flash(f'An error occurred: {e}', 'danger')

        return redirect(url_for('timetable'))

@app.route('/courses')
@login_required
def courses():
    sample_courses = [
        {'title': 'Mathematics', 'description': 'Calculus and Algebra'},
        {'title': 'Computer Science', 'description': 'Programming Fundamentals'},
        {'title': 'Namibian History', 'description': 'A study of Namibia\'s past'}
    ]
    return render_template('courses.html', courses=sample_courses, now=datetime.datetime.now())

@app.route('/tracking')
@login_required
def tracking():
    return render_template('tracking.html', now=datetime.datetime.now())

@app.route('/assessments', methods=['GET'])
@login_required
def assessments():
    all_assessments = Assessment.query.filter_by(user_id=current_user.id).order_by(Assessment.due_date).all()
    # Convert to dictionaries for use in the template
    all_assessments_json = [assessment_to_dict(a) for a in all_assessments]

    return render_template('assessments.html', assessments=all_assessments_json, now=datetime.datetime.now())

@app.route('/assessments/add', methods=['POST'])
@login_required
def add_assessment():
    if request.method == 'POST':
        title = request.form.get('title')
        assessment_type = request.form.get('assessment_type')
        due_date_str = request.form.get('due_date')
        
        try:
            due_date = datetime.datetime.strptime(due_date_str, '%Y-%m-%d')
            new_assessment = Assessment(
                title=title,
                type=assessment_type,
                due_date=due_date,
                user_id=current_user.id
            )
            db.session.add(new_assessment)
            db.session.commit()
            flash('Assessment added successfully!', 'success')
        except Exception as e:
            flash(f'An error occurred: {e}', 'danger')
        
        return redirect(url_for('assessments'))

@app.route('/communications')
@login_required
def communications():
    return render_template('communications.html', now=datetime.datetime.now())

@app.route('/admin')
@login_required
def admin_tools():
    if current_user.user_type != 'admin':
        flash('You do not have permission to view this page.', 'danger')
        return redirect(url_for('dashboard'))
    return render_template('admin.html', now=datetime.datetime.now())

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- Main Application Execution ---
with app.app_context():
    # To fix 'no such column' errors, you must delete your site.db file
    # before running the application. This will create a fresh database.
    # Note: This will delete all existing data.
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
