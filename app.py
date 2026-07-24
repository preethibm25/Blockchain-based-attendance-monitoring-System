from flask import Flask, render_template, request, redirect, url_for, session
import hashlib
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "attendance_secret_key"

# ---------------- USERS ----------------
faculty_users = {
    'mammatha': 'mammatha',
    'amith' : 'amith',
    'uday kumar': 'uday kumar',
    'rashmi': 'rashmi',
      

}

student_users = {
    f"1SV23CS{str(i).zfill(3)}": "pass"
    for i in range(71, 120)
}

# ---------------- BLOCKCHAIN ----------------
blockchain = []

# ---------------- EXTRA ----------------
faculty_login_time = {}
attendance_locked = {}

# ---------------- HOME ----------------
@app.route('/')
def index():
    return render_template('index.html')

# ---------------- FACULTY LOGIN ----------------
@app.route('/faculty', methods=['GET', 'POST'])
def faculty():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in faculty_users and faculty_users[username] == password:
            session['faculty'] = username
            faculty_login_time[username] = datetime.now()
            attendance_locked[username] = False
            return redirect(url_for('faculty_dashboard', name=username))

        return "Invalid Faculty Login"

    return render_template('faculty.html')

# ---------------- FACULTY DASHBOARD ----------------
@app.route('/faculty_dashboard/<name>')
def faculty_dashboard(name):
    return render_template('faculty_dashboard.html', name=name)

# ---------------- MARK ATTENDANCE ----------------
@app.route('/mark_attendance', methods=['GET', 'POST'])
def mark_attendance():

    faculty = session.get('faculty')
    if not faculty:
        return "Faculty not logged in"

    locked = attendance_locked.get(faculty, False)
    expired = False

    login_time = faculty_login_time.get(faculty)
    if login_time and datetime.now() > login_time + timedelta(hours=1):
        expired = True

    # If locked or expired
    if locked or expired:
        return render_template(
            'mark_attendance.html',
            students=student_users.keys(),
            locked=locked,
            expired=expired
        )

    if request.method == 'POST':

        for student_id in student_users.keys():
            status = request.form.get(student_id)

            if status:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                block_data = f"{student_id}{status}{timestamp}{faculty}"
                block_hash = hashlib.sha256(block_data.encode()).hexdigest()

                blockchain.append({
                    "student_id": student_id,
                    "status": status,
                    "timestamp": timestamp,
                    "faculty": faculty,   # ✅ FIXED
                    "hash": block_hash
                })

        attendance_locked[faculty] = True
        return redirect(url_for('faculty_dashboard', name=faculty))

    return render_template(
        'mark_attendance.html',
        students=student_users.keys(),
        locked=False,
        expired=False
    )

# ---------------- STUDENT LOGIN ----------------
@app.route('/student', methods=['GET', 'POST'])
def student():
    if request.method == 'POST':
        student_id = request.form['student_id']
        password = request.form['password']

        if student_id in student_users and student_users[student_id] == password:
            return redirect(url_for('student_dashboard', sid=student_id))

        return "Invalid Student Login"

    return render_template('student.html')

# ---------------- STUDENT DASHBOARD ----------------
@app.route('/student_dashboard/<sid>')
def student_dashboard(sid):

    records = []

    for block in blockchain:
        if block["student_id"] == sid:
            records.append({
                "faculty": block.get("faculty", "Not Available"),
                "status": block["status"],
                "timestamp": block["timestamp"],
                "hash": block["hash"]
            })

    return render_template(
        'student_dashboard.html',
        sid=sid,
        records=records
    )

# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)