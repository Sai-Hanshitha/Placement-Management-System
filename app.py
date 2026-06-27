from flask import Flask, render_template, request, session, redirect, url_for
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import smtplib
import PyPDF2
import os
from email.message import EmailMessage

app = Flask(__name__)
app.secret_key = "placement_manager_secret"

def init_db():
    conn = sqlite3.connect("placement.db")

    with open("database/schema.sql", "r") as f:
        conn.executescript(f.read())

    conn.commit()
    conn.close()

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        try:
            name = request.form["name"]
            email = request.form["email"]
            password = request.form["password"]

            hashed_password = generate_password_hash(password)

            conn = sqlite3.connect("placement.db")
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO users(name,email,password)
                VALUES(?,?,?)
                """,
                (name, email, hashed_password)
            )

            conn.commit()
            conn.close()

            return "Registration Successful"

        except sqlite3.IntegrityError:
            return "Email already registered"

        except Exception as e:
            return f"Error: {e}"

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("placement.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT user_id, name, password FROM users WHERE email=?",
            (email,)
        )

        user = cursor.fetchone()

        conn.close()

        if user and check_password_hash(user[2], password):

            session["user_id"] = user[0]
            session["user_name"] = user[1]

            return redirect("/dashboard")

        return "Invalid Email or Password"

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM applications")
    total_applications = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM interviews"
    )
    interviews = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM offers WHERE status='Accepted'"
    )
    offers = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE status='Rejected'"
    )
    rejections = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        name=session["user_name"],
        total_applications=total_applications,
        interviews=interviews,
        offers=offers,
        rejections=rejections
    )

@app.route("/companies", methods=["GET", "POST"])
def companies():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    if request.method == "POST":

        company_name = request.form["company_name"]
        role = request.form["role"]
        package = request.form["package"]
        eligibility = request.form["eligibility"]
        deadline = request.form["deadline"]

        cursor.execute(
            """
            INSERT INTO companies
            (company_name, role, package, eligibility, deadline)
            VALUES (?, ?, ?, ?, ?)
            """,
            (company_name, role, package, eligibility, deadline)
        )

        conn.commit()
        EMAIL_ADDRESS = "baddalasaihanshitha@gmail.com"
        EMAIL_PASSWORD = "utbt bxdk zyfg yrlf"

        msg = EmailMessage()
        msg["Subject"] = "New Placement Opportunity"
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = "baddalasaihanshitha@gmail.com"

        msg.set_content(
            f"{company_name} has been added to the Placement Management System.\n"
            f"Application deadline: {deadline}"
)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
         smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
         smtp.send_message(msg)

    search = request.args.get("search")
    package = request.args.get("package")
    eligibility = request.args.get("eligibility")
    deadline = request.args.get("deadline")

    query = "SELECT * FROM companies WHERE 1=1"
    values = []

    if search:
        query += " AND company_name LIKE ?"
        values.append("%" + search + "%")

    if package:
        query += " AND package >= ?"
        values.append(package)

    if eligibility:
        query += " AND eligibility LIKE ?"
        values.append("%" + eligibility + "%")

    if deadline:
        query += " AND deadline <= ?"
        values.append(deadline)

    cursor.execute(query, values)

    companies_list = cursor.fetchall()

    conn.close()

    return render_template(
        "companies.html",
        companies=companies_list
    )

@app.route("/applications", methods=["GET", "POST"])
def applications():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    if request.method == "POST":

        company_id = request.form["company_id"]
        status = request.form["status"]
        applied_date = request.form["applied_date"]

        cursor.execute(
            """
            INSERT INTO applications
            (company_id, status, applied_date)
            VALUES (?, ?, ?)
            """,
            (company_id, status, applied_date)
        )

        conn.commit()

    cursor.execute(
        """
        SELECT
            applications.application_id,
            companies.company_name,
            applications.status,
            applications.applied_date
        FROM applications
        JOIN companies
        ON applications.company_id = companies.company_id
        """
    )

    applications_list = cursor.fetchall()

    cursor.execute("SELECT * FROM companies")
    companies_list = cursor.fetchall()

    conn.close()

    return render_template(
        "applications.html",
        applications=applications_list,
        companies=companies_list
    )

@app.route("/delete_application/<int:application_id>")
def delete_application(application_id):

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM applications WHERE application_id=?",
        (application_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/applications")

@app.route("/resumes", methods=["GET", "POST"])
def resumes():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    if request.method == "POST":

        file = request.files["resume"]

        filename = secure_filename(file.filename)

        file.save(
            f"static/uploads/resumes/{filename}"
        )

        cursor.execute(
            """
            INSERT INTO resumes
            (user_id, file_name)
            VALUES (?, ?)
            """,
            (session["user_id"], filename)
        )

        conn.commit()

    cursor.execute(
        """
        SELECT resume_id, file_name
        FROM resumes
        """
    )

    resumes_list = cursor.fetchall()

    conn.close()

    return render_template(
        "resumes.html",
        resumes=resumes_list
    )

@app.route("/preparation", methods=["GET", "POST"])
def preparation():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    if request.method == "POST":

        dsa_progress = request.form["dsa_progress"]
        aptitude_progress = request.form["aptitude_progress"]
        mock_interviews = request.form["mock_interviews"]
        projects_completed = request.form["projects_completed"]

        cursor.execute(
            """
            INSERT INTO preparation
            (
                user_id,
                dsa_progress,
                aptitude_progress,
                mock_interviews,
                projects_completed
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                dsa_progress,
                aptitude_progress,
                mock_interviews,
                projects_completed
            )
        )

        conn.commit()

        return "Preparation Saved Successfully"

    conn.close()

    return render_template("preparation.html")

@app.route("/notes", methods=["GET", "POST"])
def notes():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    if request.method == "POST":

        title = request.form["title"]
        content = request.form["content"]

        cursor.execute(
            """
            INSERT INTO notes
            (user_id, title, content)
            VALUES (?, ?, ?)
            """,
            (1, title, content)
        )

        conn.commit()

        return redirect("/notes")

    cursor.execute(
        "SELECT * FROM notes ORDER BY note_id DESC"
    )

    notes_data = cursor.fetchall()

    conn.close()

    return render_template(
        "notes.html",
        notes=notes_data
    )

@app.route("/interviews", methods=["GET", "POST"])
def interviews():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    if request.method == "POST":

        company_name = request.form["company_name"]
        round_type = request.form["round_type"]
        interview_date = request.form["interview_date"]
        interview_time = request.form["interview_time"]

        cursor.execute(
            """
            INSERT INTO interviews(
                company_name,
                round_type,
                interview_date,
                interview_time
            )
            VALUES(?,?,?,?)
            """,
            (
                company_name,
                round_type,
                interview_date,
                interview_time
            )
        )

        conn.commit()

    cursor.execute(
        "SELECT * FROM interviews ORDER BY interview_date"
    )

    interviews_data = cursor.fetchall()

    conn.close()

    return render_template(
        "interview.html",
        interviews=interviews_data
    )

@app.route("/analytics")
def analytics():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    # Total companies
    cursor.execute("SELECT COUNT(*) FROM companies")
    total_companies = cursor.fetchone()[0]

    # Total applications
    cursor.execute("SELECT COUNT(*) FROM applications")
    total_applications = cursor.fetchone()[0]

    # Total interviews
    cursor.execute("SELECT COUNT(*) FROM interviews")
    total_interviews = cursor.fetchone()[0]

    # Offers received
    cursor.execute("SELECT COUNT(*) FROM offers")
    offers = cursor.fetchone()[0]

    # Rejections
    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE status='Rejected'"
    )
    rejections = cursor.fetchone()[0]

    # Pie chart data
    cursor.execute("""
        SELECT status, COUNT(*)
        FROM applications
        GROUP BY status
    """)
    status_data = cursor.fetchall()

    # Bar chart data (Applications per month)
    cursor.execute("""
        SELECT
            strftime('%m', applied_date) AS month,
            COUNT(*)
        FROM applications
        GROUP BY month
        ORDER BY month
    """)
    month_data = cursor.fetchall()

    conn.close()

    # Pie chart lists
    labels = []
    values = []

    for row in status_data:
        labels.append(row[0])
        values.append(row[1])

    # Convert month number to month name
    month_names = {
        "01": "Jan",
        "02": "Feb",
        "03": "Mar",
        "04": "Apr",
        "05": "May",
        "06": "Jun",
        "07": "Jul",
        "08": "Aug",
        "09": "Sep",
        "10": "Oct",
        "11": "Nov",
        "12": "Dec"
    }

    month_labels = []
    month_values = []

    for row in month_data:
        month_labels.append(month_names[row[0]])
        month_values.append(row[1])

    return render_template(
        "analytics.html",
        total_companies=total_companies,
        total_applications=total_applications,
        total_interviews=total_interviews,
        offers=offers,
        rejections=rejections,
        labels=labels,
        values=values,
        month_labels=month_labels,
        month_values=month_values
    )

@app.route("/offers", methods=["GET", "POST"])
def offers():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    if request.method == "POST":

        company_name = request.form["company_name"]
        package = request.form["package"]
        joining_date = request.form["joining_date"]
        status = request.form["status"]

        cursor.execute(
            """
            INSERT INTO offers
            (company_name, package, joining_date, status)
            VALUES (?, ?, ?, ?)
            """,
            (company_name, package, joining_date, status)
        )

        conn.commit()

    cursor.execute(
        "SELECT * FROM offers ORDER BY offer_id DESC"
    )

    offers_data = cursor.fetchall()

    conn.close()

    return render_template(
        "offers.html",
        offers=offers_data
    )

@app.route("/profile", methods=["GET", "POST"])
def profile():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    if request.method == "POST":

        full_name = request.form["full_name"]
        roll_number = request.form["roll_number"]
        department = request.form["department"]
        year = request.form["year"]
        cgpa = request.form["cgpa"]
        skills = request.form["skills"]
        phone = request.form["phone"]
        email = request.form["email"]
        github = request.form["github"]
        linkedin = request.form["linkedin"]

        cursor.execute(
            """
            INSERT INTO profile
            (
                user_id,
                full_name,
                roll_number,
                department,
                year,
                cgpa,
                skills,
                phone,
                email,
                github,
                linkedin
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                full_name,
                roll_number,
                department,
                year,
                cgpa,
                skills,
                phone,
                email,
                github,
                linkedin
            )
        )

        conn.commit()

    cursor.execute(
        "SELECT * FROM profile WHERE user_id=?",
        (session["user_id"],)
    )

    profile_data = cursor.fetchone()

    conn.close()

    return render_template(
        "profile.html",
        profile=profile_data
    )

@app.route("/delete_company/<int:company_id>")
def delete_company(company_id):

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM companies WHERE company_id=?",
        (company_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/companies")

@app.route("/edit_company/<int:company_id>", methods=["GET", "POST"])
def edit_company(company_id):

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    if request.method == "POST":

        company_name = request.form["company_name"]
        role = request.form["role"]
        package = request.form["package"]
        eligibility = request.form["eligibility"]
        deadline = request.form["deadline"]

        cursor.execute("""
            UPDATE companies
            SET company_name=?,
                role=?,
                package=?,
                eligibility=?,
                deadline=?
            WHERE company_id=?
        """, (
            company_name,
            role,
            package,
            eligibility,
            deadline,
            company_id
        ))

        conn.commit()
        conn.close()

        return redirect("/companies")

    cursor.execute(
        "SELECT * FROM companies WHERE company_id=?",
        (company_id,)
    )

    company = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_company.html",
        company=company
    )

@app.route("/notifications")
def notifications():

    notifications = []

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT company_name, deadline FROM companies"
    )

    companies = cursor.fetchall()

    for company in companies:
        notifications.append(
            f"Company {company[0]} deadline is {company[1]}"
        )

    cursor.execute(
        "SELECT company_name, interview_date FROM interviews"
    )

    interviews = cursor.fetchall()

    for interview in interviews:
        notifications.append(
            f"{interview[0]} interview on {interview[1]}"
        )

    conn.close()

    return render_template(
        "notifications.html",
        notifications=notifications
    )

@app.route("/admin")
def admin():

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    # Get all companies
    cursor.execute("SELECT * FROM companies")
    companies = cursor.fetchall()

    cursor.execute("SELECT * FROM users")
    students = cursor.fetchall()

    # Get all applications with company names
    cursor.execute("""
        SELECT
            applications.application_id,
            companies.company_name,
            applications.status,
            applications.applied_date
        FROM applications
        JOIN companies
        ON applications.company_id = companies.company_id
    """)
    applications = cursor.fetchall()

    # Statistics
    cursor.execute("SELECT COUNT(*) FROM companies")
    total_companies = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM applications")
    total_applications = cursor.fetchone()[0]

    conn.close()

    return render_template(
    "admin.html",
    companies=companies,
    applications=applications,
    students=students,
    total_companies=total_companies,
    total_applications=total_applications
)

@app.route("/admin_delete_company/<int:company_id>")
def admin_delete_company(company_id):

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM companies WHERE company_id = ?",
        (company_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")

@app.route("/admin_delete_application/<int:application_id>")
def admin_delete_application(application_id):

    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM applications WHERE application_id = ?",
        (application_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")

@app.route("/check")
def check():
    conn = sqlite3.connect("placement.db")
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(companies)")
    companies = cursor.fetchall()

    cursor.execute("PRAGMA table_info(applications)")
    applications = cursor.fetchall()

    cursor.execute("PRAGMA table_info(users)")
    users = cursor.fetchall()

    conn.close()

    return f"""
    Companies: {companies}<br><br>
    Applications: {applications}<br><br>
    Users: {users}
    """

@app.route("/resume_analyzer", methods=["GET", "POST"])
def resume_analyzer():

    if request.method == "POST":

        resume = request.files["resume"]

        filepath = os.path.join(
            "static/uploads",
            resume.filename
        )

        resume.save(filepath)

        text = ""

        with open(filepath, "rb") as file:
            reader = PyPDF2.PdfReader(file)

            for page in reader.pages:
                text += page.extract_text()

        text = text.lower()

        skills = [
            "python",
            "java",
            "sql",
            "html",
            "css",
            "javascript",
            "flask",
            "machine learning",
            "data structures"
        ]

        found_skills = []
        missing_skills = []

        for skill in skills:

            if skill in text:
                found_skills.append(skill)
            else:
                missing_skills.append(skill)

        score = int(
            (len(found_skills) / len(skills))
            * 100
        )

        return render_template(
            "resume_analyzer.html",
            score=score,
            found_skills=found_skills,
            missing_skills=missing_skills
        )

    return render_template(
        "resume_analyzer.html"
    )

@app.route("/ai_assistant", methods=["GET", "POST"])
def ai_assistant():

    answer = ""

    if request.method == "POST":

        question = request.form["question"].lower()

        if "skill" in question:
            answer = (
                "Improve Python, DSA, SQL, and aptitude skills "
                "for better placement opportunities."
            )

        elif "prepare" in question:
            answer = (
                "Focus on Data Structures, Aptitude, "
                "Projects, and Mock Interviews."
            )

        elif "placement ready" in question:
            answer = (
                "Keep improving your skills and resume. "
                "Practice coding and interview questions regularly."
            )

        elif "company" in question:
            answer = (
                "Based on a good CGPA and strong coding skills, "
                "you can target product-based companies."
            )

        else:
            answer = (
                "Please ask about skills, preparation, "
                "placements, or companies."
            )

    return render_template(
        "ai_assistant.html",
        answer=answer
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)