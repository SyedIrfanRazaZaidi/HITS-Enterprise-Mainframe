from flask import Flask, render_template, request, redirect, url_for, flash, Response
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from datetime import datetime, date
import csv
import io

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = 'hits_prestige_vanguard_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hits_enterprise_v10.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'danger'

CURRICULUM = {
    "Computer Science": {
        1: ["Intro to Computing", "Programming Fundamentals", "Calculus", "Physics", "English"],
        2: ["OOP", "Digital Logic", "Discrete Structures", "Linear Algebra", "Islamic Studies"],
        3: ["Data Structures", "Computer Organization", "Differential Equations", "Communication", "Software Engineering"],
        4: ["Operating Systems", "Databases", "Automata", "Statistics", "Web Engineering"],
        5: ["Algorithms", "Networks", "Compiler Construction", "Technical Writing", "Elective I"],
        6: ["Artificial Intelligence", "Information Security", "Machine Learning", "Elective II", "Elective III"],
        7: ["Final Year Project I", "HCI", "Data Science", "Elective IV", "Elective V"],
        8: ["Final Year Project II", "Professional Practices", "Cloud Computing", "Elective VI", "Elective VII"]
    },
    "Cybersecurity": {
        1: ["Intro to InfoSec", "Programming Fundamentals", "Calculus", "Physics", "English"],
        2: ["OOP", "Digital Logic", "Discrete Structures", "Linear Algebra", "Islamic Studies"],
        3: ["Data Structures", "Computer Networks", "Cryptography", "Communication", "Databases"],
        4: ["Operating Systems", "Network Security", "Vulnerability Assessment", "Statistics", "Secure Coding"],
        5: ["Digital Forensics", "Ethical Hacking", "Info Assurance", "Technical Writing", "Elective I"],
        6: ["Incident Response", "Web App Security", "Malware Analysis", "Elective II", "Elective III"],
        7: ["Final Year Project I", "Risk Assessment & ISO 27001", "Cloud Security", "Elective IV", "Elective V"],
        8: ["Final Year Project II", "Cyber Law & Ethics", "Advanced Pentesting", "Elective VI", "Elective VII"]
    },
    "Software Engineering": {
        1: ["Intro to Computing", "Programming Fundamentals", "Calculus", "Physics", "English"],
        2: ["OOP", "Requirement Engineering", "Discrete Structures", "Linear Algebra", "Islamic Studies"],
        3: ["Data Structures", "Design & Architecture", "HCI", "Communication", "Databases"],
        4: ["Operating Systems", "Software Construction", "Web Engineering", "Statistics", "Economics"],
        5: ["Quality Assurance", "Networks", "Formal Methods", "Technical Writing", "Elective I"],
        6: ["Project Management", "Information Security", "Mobile App Dev", "Elective II", "Elective III"],
        7: ["Final Year Project I", "Machine Learning", "Big Data Analytics", "Elective IV", "Elective V"],
        8: ["Final Year Project II", "Professional Practices", "Cloud Computing", "Elective VI", "Elective VII"]
    },
    "Artificial Intelligence": {
        1: ["Intro to Computing", "Programming Fundamentals", "Calculus", "Physics", "English"],
        2: ["OOP", "Digital Logic", "Discrete Structures", "Linear Algebra", "Islamic Studies"],
        3: ["Data Structures", "Artificial Intelligence", "Advanced Statistics", "Communication", "Databases"],
        4: ["Operating Systems", "Machine Learning", "Knowledge Rep", "Optimization", "Data Mining"],
        5: ["Deep Learning", "Computer Vision", "NLP", "Technical Writing", "Elective I"],
        6: ["Reinforcement Learning", "Big Data Analytics", "Robotics", "Elective II", "Elective III"],
        7: ["Final Year Project I", "AI in Cyber Security", "Ethics in AI", "Elective IV", "Elective V"],
        8: ["Final Year Project II", "Professional Practices", "Edge AI & IoT", "Elective VI", "Elective VII"]
    }
}

class Account(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    username = db.Column(db.String(100), unique=True)
    password_hash = db.Column(db.String(200))
    role = db.Column(db.String(20)) 
    student_profile = db.relationship('Student', back_populates='account', uselist=False)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'))
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    email = db.Column(db.String(100), unique=True)
    phone = db.Column(db.String(20))
    dob = db.Column(db.String(20))
    major = db.Column(db.String(100))
    semester = db.Column(db.Integer)
    section = db.Column(db.String(10), default='A')
    cgpa = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='Active')
    housing = db.Column(db.String(50))
    finance = db.Column(db.String(20), default='Pending')
    
    account = db.relationship('Account', back_populates='student_profile')
    results = db.relationship('AcademicResult', back_populates='student', lazy=True)
    attendance_records = db.relationship('Attendance', back_populates='student', lazy=True)

class AcademicResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    subject = db.Column(db.String(100))
    marks_obtained = db.Column(db.Integer)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    student = db.relationship('Student', back_populates='results')

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    date_marked = db.Column(db.Date, default=date.today)
    status = db.Column(db.String(10)) 
    student = db.relationship('Student', back_populates='attendance_records')

@login_manager.user_loader
def load_user(user_id):
    return Account.query.get(int(user_id))

def calculate_updated_cgpa(results):
    if not results: return 0.0
    total_points = sum([4.0 if r.marks_obtained >= 85 else 3.7 if r.marks_obtained >= 80 else 3.3 if r.marks_obtained >= 75 else 3.0 if r.marks_obtained >= 70 else 2.7 if r.marks_obtained >= 65 else 2.3 if r.marks_obtained >= 60 else 2.0 if r.marks_obtained >= 50 else 0.0 for r in results])
    return round(total_points / len(results), 2)

@app.route('/')
def index():
    if current_user.is_authenticated: 
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = Account.query.filter_by(username=request.form.get('username')).first()
        if user and check_password_hash(user.password_hash, request.form.get('password')):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Authentication failed. Verify credentials.', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            role = request.form.get('role')
            username = request.form.get('username')
            password = request.form.get('password')
            first_name = request.form.get('first_name')
            last_name = request.form.get('last_name')
            
            hashed = generate_password_hash(password, method='pbkdf2:sha256')
            
            acc = Account(first_name=first_name, last_name=last_name, username=username, password_hash=hashed, role=role)
            db.session.add(acc)
            db.session.commit()
            
            if role == 'student':
                sem_val = request.form.get('semester')
                s = Student(
                    account_id=acc.id,
                    first_name=first_name, 
                    last_name=last_name,
                    email=username, 
                    phone=request.form.get('phone', 'N/A'),
                    dob='N/A', 
                    major=request.form.get('major', 'Computer Science'),
                    semester=int(sem_val) if sem_val and sem_val.isdigit() else 1, 
                    section=request.form.get('section', 'A'), 
                    cgpa=0.0, 
                    status='Active', 
                    housing='Day Scholar', 
                    finance='Pending'
                )
                db.session.add(s)
                db.session.commit()
                
            flash('Registration successful! You may now log in to your designated portal.', 'success')
            return redirect(url_for('login'))
            
        except IntegrityError: 
            db.session.rollback()
            flash('Error: ID/Email already exists in the system.', 'warning')
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'student':
        me = current_user.student_profile
        total_days = len(me.attendance_records) if me.attendance_records else 0
        present_days = len([a for a in me.attendance_records if a.status == 'Present']) if me.attendance_records else 0
        my_attendance = int((present_days / total_days) * 100) if total_days > 0 else 100
        return render_template('dashboard.html', role='student', me=me, my_attendance=my_attendance)
    
    students = Student.query.all()
    total = len(students)
    avg_cgpa = sum([s.cgpa for s in students if s.cgpa]) / total if total > 0 else 0.0
    fin_rate = (len([s for s in students if s.finance == 'Cleared']) / total * 100) if total > 0 else 0
    majors = ["Computer Science", "Cybersecurity", "Software Engineering", "Artificial Intelligence"]
    champions = {m: AcademicResult.query.join(Student).filter(Student.major == m).order_by(AcademicResult.marks_obtained.desc()).limit(3).all() for m in majors if AcademicResult.query.join(Student).filter(Student.major == m).first()}
            
    return render_template('dashboard.html', role=current_user.role, students=students, total=total, avg_cgpa=avg_cgpa, fin_rate=fin_rate, curriculum=CURRICULUM, champions=champions)

@app.route('/attendance', methods=['GET', 'POST'])
@login_required
def attendance():
    if current_user.role == 'student': return redirect(url_for('dashboard'))
    target_major = request.args.get('major', 'Computer Science')
    target_sem = request.args.get('semester', 1, type=int)
    target_sec = request.args.get('section', 'A')
    class_students = Student.query.filter_by(major=target_major, semester=target_sem, section=target_sec).all()
    
    att_data = {}
    for s in class_students:
        total_days = len(s.attendance_records)
        present_days = len([a for a in s.attendance_records if a.status == 'Present'])
        att_data[s.id] = int((present_days / total_days) * 100) if total_days > 0 else 100

    return render_template('attendance.html', students=class_students, major=target_major, sem=target_sem, sec=target_sec, att_data=att_data)

@app.route('/submit_attendance', methods=['POST'])
@login_required
def submit_attendance():
    if current_user.role == 'student': return redirect(url_for('dashboard'))
    date_val = datetime.strptime(request.form.get('attendance_date'), '%Y-%m-%d').date()
    student_ids = request.form.getlist('student_ids')
    for sid in student_ids:
        existing = Attendance.query.filter_by(student_id=sid, date_marked=date_val).first()
        status = request.form.get(f'status_{sid}')
        if existing: existing.status = status
        else: db.session.add(Attendance(student_id=sid, date_marked=date_val, status=status))
    db.session.commit(); flash('Daily attendance successfully logged.', 'success')
    return redirect(request.referrer or url_for('attendance'))

@app.route('/add_student', methods=['POST'])
@login_required
def add_student():
    if current_user.role != 'admin': return redirect(url_for('dashboard'))
    try:
        sem_val = request.form.get('semester')
        email = request.form.get('email')
        password = request.form.get('password') 
        
        acc = Account(username=email, password_hash=generate_password_hash(password), role='student', first_name=request.form.get('first_name'), last_name=request.form.get('last_name'))
        db.session.add(acc); db.session.commit() 
        
        s = Student(account_id=acc.id, first_name=request.form.get('first_name'), last_name=request.form.get('last_name'), email=email, phone=request.form.get('phone'), dob='N/A', major=request.form.get('major'), semester=int(sem_val) if sem_val and sem_val.isdigit() else 1, section=request.form.get('section', 'A'), cgpa=0.0, status='Active', housing=request.form.get('housing', 'Day Scholar'), finance=request.form.get('finance', 'Pending'))
        db.session.add(s); db.session.commit()
        flash('Student enrolled & Account generated successfully.', 'success')
    except IntegrityError: 
        db.session.rollback()
        flash('Error: Email already exists in the system.', 'warning')
    return redirect(url_for('dashboard'))

# THE RESTORED EDIT ROUTE!
@app.route('/edit_student/<int:id>', methods=['POST'])
@login_required
def edit_student(id):
    if current_user.role != 'admin': return redirect(url_for('dashboard'))
    s = Student.query.get_or_404(id)
    
    # Update Student Details
    s.first_name = request.form.get('first_name')
    s.last_name = request.form.get('last_name')
    s.phone = request.form.get('phone')
    s.major = request.form.get('major')
    s.semester = int(request.form.get('semester'))
    s.section = request.form.get('section')
    s.status = request.form.get('status')
    s.finance = request.form.get('finance')
    s.housing = request.form.get('housing')
    
    # Update the linked Account details so their portal matches
    if s.account:
        s.account.first_name = s.first_name
        s.account.last_name = s.last_name

    db.session.commit()
    flash('Student record successfully updated.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/delete_student/<int:id>')
@login_required
def delete_student(id):
    if current_user.role != 'admin': return redirect(url_for('dashboard'))
    s = Student.query.get_or_404(id)
    if s.account: db.session.delete(s.account)
    db.session.delete(s); db.session.commit()
    flash('Record completely archived.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/clear_finance/<int:id>')
@login_required
def clear_finance(id):
    if current_user.role != 'admin': return redirect(url_for('dashboard'))
    s = Student.query.get_or_404(id)
    s.finance = 'Cleared'; db.session.commit()
    flash(f'Clearance granted for {s.first_name}.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/post_result', methods=['POST'])
@login_required
def post_result():
    if current_user.role == 'student': return redirect(url_for('dashboard'))
    sid = request.form.get('student_id')
    marks = int(request.form.get('marks_obtained'))
    db.session.add(AcademicResult(student_id=sid, subject=request.form.get('subject'), marks_obtained=marks))
    s = Student.query.get(sid)
    s.cgpa = calculate_updated_cgpa(s.results)
    db.session.commit()
    flash(f'Result posted. CGPA calibrated to {s.cgpa}.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/export_data')
@login_required
def export_data():
    if current_user.role != 'admin': return redirect(url_for('dashboard'))
    students = Student.query.all()
    output = io.StringIO(); writer = csv.writer(output)
    writer.writerow(['ID', 'First Name', 'Last Name', 'Email', 'Phone', 'Major', 'Year', 'Semester', 'Section', 'CGPA', 'Status', 'Finance'])
    for s in students: writer.writerow([s.id, s.first_name, s.last_name, s.email, s.phone, s.major, (s.semester + 1) // 2 if s.semester else 1, s.semester, s.section, s.cgpa, s.status, s.finance])
    output.seek(0)
    return Response(output, mimetype="text/csv", headers={"Content-disposition": "attachment; filename=HITS_Report.csv"})

if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(debug=True)