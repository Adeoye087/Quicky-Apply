from flask import Flask, render_template, request, redirect, url_for
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
import sqlite3
import os
import smtplib
from email.message import EmailMessage

app = Flask(__name__)
app.secret_key = "secret123"

# CONFIG
app.config['UPLOAD_FOLDER'] = 'uploads'
EMAIL = "adeoyebright63@gmail.com"
PASSWORD = "dnfs ntaq iwlx rqwm"  # ⚠️ PUT YOUR APP PASSWORD HERE
# LOGIN SETUP
login_manager = LoginManager()
login_manager.init_app(app)
class User(UserMixin):
    def __init__(self, id):
        self.id = id

@login_manager.user_loader
def load_user(user_id):
    return User(user_id)

# DATABASE SETUP
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        phone TEXT,
        country TEXT,
        state TEXT,
        age TEXT,
        gender TEXT,
        work_status TEXT,
        education TEXT,
        skills TEXT,
        reason TEXT,
        achievement TEXT,
        experience TEXT,
        cv TEXT
    )''')

    conn.commit()
    conn.close()

init_db()

# EMAIL FUNCTION
def send_email(data, filepath):
    msg = EmailMessage()
    msg['Subject'] = "New Application Received"
    msg['From'] = EMAIL
    msg['To'] = EMAIL

    msg.set_content(f"""
New Application:

Name: {data['name']}
Email: {data['email']}
Phone: {data['phone']}
Country: {data['country']}
State: {data['state']}
Age: {data['age']}
Gender: {data['gender']}
Work Status: {data['work_status']}
Education: {data['education']}
Skills: {data['skills']}
Reason: {data['reason']}
Achievements: {data['achievement']}
Experience: {data['experience']}
""")

    # Attach CV
    with open(filepath, "rb") as f:
        msg.add_attachment(f.read(), maintype="application", subtype="octet-stream", filename=os.path.basename(filepath))

    # Send to admin
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(EMAIL, PASSWORD)
    server.send_message(msg)
    server.quit()

    # Confirmation email to user
    confirm = EmailMessage()
    confirm['Subject'] = "Application Received"
    confirm['From'] = EMAIL
    confirm['To'] = data['email']

    confirm.set_content(f"""
Hello {data['name']},

Your application has been successfully received.

We will review it and get back to you soon.

Thank you!
""")

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(EMAIL, PASSWORD)
    server.send_message(confirm)
    server.quit()

# HOME ROUTE
@app.route("/", methods=["GET", "POST"])
def home():
    success = False

    if request.method == "POST":
        data = request.form

        # HANDLE FILE
        file = request.files['cv']
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # SAVE TO DATABASE
        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute('''INSERT INTO applications 
        (name,email,phone,country,state,age,gender,work_status,education,skills,reason,achievement,experience,cv)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',

        (data['name'], data['email'], data['phone'], data['country'], data['state'],
         data['age'], data['gender'], data['work_status'], data['education'],
         data['skills'], data['reason'], data['achievement'], data['experience'], filename))

        conn.commit()
        conn.close()

        # SEND EMAIL
        send_email(data, filepath)

        success = True

    return render_template("index.html", success=success)

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "1234":
            user = User(1)
            login_user(user)
            return redirect("/admin")

    return render_template("login.html")

# ADMIN DASHBOARD
@app.route("/admin")
@login_required
def admin():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM applications")
    data = c.fetchall()
    conn.close()

    return render_template("admin.html", data=data)

# LOGOUT
@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)