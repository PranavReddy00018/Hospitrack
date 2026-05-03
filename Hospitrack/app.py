from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute('''
    CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        password TEXT,
        specialization TEXT,
        qualification TEXT,
        experience TEXT
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        password TEXT,
        age INTEGER,
        weight INTEGER
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT,
        doctor_name TEXT,
        specialization TEXT,
        date TEXT,
        time TEXT
    )
    ''')

    conn.commit()
    conn.close()

init_db()

# ---------- ROUTES ----------

@app.route('/')
def home():
    return render_template('login.html')

# REGISTER
@app.route('/register', methods=['POST'])
def register():
    name = request.form['name']
    password = request.form['password']
    role = request.form['role']

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    if role == "doctor":
        specialization = request.form['specialization']
        qualification = request.form['qualification']
        experience = request.form['experience']

        cur.execute("INSERT INTO doctors (name, password, specialization, qualification, experience) VALUES (?, ?, ?, ?, ?)",
                    (name, password, specialization, qualification, experience))

    else:
        age = request.form['age']
        weight = request.form['weight']

        cur.execute("INSERT INTO patients (name, password, age, weight) VALUES (?, ?, ?, ?)",
                    (name, password, age, weight))

    conn.commit()
    conn.close()

    return redirect('/')

# LOGIN
@app.route('/login', methods=['POST'])
def login():
    name = request.form['name']
    password = request.form['password']
    role = request.form['role']

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    if role == "doctor":
        cur.execute("SELECT * FROM doctors WHERE name=? AND password=?", (name, password))
    else:
        cur.execute("SELECT * FROM patients WHERE name=? AND password=?", (name, password))

    user = cur.fetchone()
    conn.close()

    if user:
        session['username'] = name
        session['role'] = role
        return redirect('/dashboard')
    else:
        return "Invalid Login ❌"

# DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    if session['role'] == "doctor":
        cur.execute("SELECT * FROM appointments WHERE doctor_name=?", (session['username'],))
    else:
        cur.execute("SELECT * FROM appointments WHERE patient_name=?", (session['username'],))

    appointments = cur.fetchall()
    conn.close()

    return render_template('dashboard.html',
                           username=session['username'],
                           role=session['role'],
                           appointments=appointments)

# APPOINTMENT PAGE
@app.route('/appointment')
def appointment():
    if 'role' in session and session['role'] == "doctor":
        return "Doctors cannot book appointments ❌"

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("SELECT name, specialization FROM doctors")
    doctors = cur.fetchall()

    conn.close()

    return render_template('appointment.html', doctors=doctors)
# ADD APPOINTMENT
@app.route('/add_appointment', methods=['POST'])
def add_appointment():
    patient_name = session['username']
    doctor_name = request.form['doctor_name']

    # get specialization automatically
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("SELECT specialization FROM doctors WHERE name=?", (doctor_name,))
    specialization = cur.fetchone()[0]

    date = request.form['date']
    time = request.form['time']

    cur.execute("INSERT INTO appointments (patient_name, doctor_name, specialization, date, time) VALUES (?, ?, ?, ?, ?)",
                (patient_name, doctor_name, specialization, date, time))

    conn.commit()
    conn.close()

    return redirect('/dashboard')

# DELETE
@app.route('/delete_appointment/<int:id>')
def delete_appointment(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute("DELETE FROM appointments WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/dashboard')

# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# RUN
if __name__ == '__main__':
    app.run(debug=True)