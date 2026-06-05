from flask import Flask, render_template, request, send_file
import subprocess
import os
import sqlite3
from datetime import datetime

app = Flask(__name__)

# =========================================================
# DATABASE
# =========================================================

def init_db():

    conn = sqlite3.connect("cv_records.db")

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cv_records (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT,

        department TEXT,

        date TEXT,

        time TEXT,

        filename TEXT

    )
    """)

    conn.commit()

    conn.close()


init_db()

# =========================================================
# HOME PAGE
# =========================================================

@app.route('/')
def home():

    return render_template('index.html')

# =========================================================
# ADMIN PANEL
# =========================================================

@app.route('/admin')
def admin():

    conn = sqlite3.connect("cv_records.db")

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM cv_records
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    total_cv = len(records)

    today = datetime.now().strftime("%d-%m-%Y")

    today_count = 0

    for row in records:

        if row["date"] == today:

            today_count += 1

    week_count = total_cv

    month_count = total_cv

    cursor.execute("""
        SELECT COUNT(DISTINCT department)
        FROM cv_records
    """)

    department_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT department, COUNT(*) as total
        FROM cv_records
        GROUP BY department
        ORDER BY total DESC
    """)

    department_stats = cursor.fetchall()

    conn.close()

    return render_template(
        "admin.html",
        records=records,
        total_cv=total_cv,
        today_count=today_count,
        week_count=week_count,
        month_count=month_count,
        department_count=department_count,
        recent_records=records[:10]
    )

    
# =========================================================
# DOWNLOAD PDF
# =========================================================

@app.route('/download/<filename>')

def download_pdf(filename):

    file_path = os.path.join(
        "generated",
        filename
    )

    return send_file(
        file_path,
        as_attachment=True
    )


# =========================================================
# SAFE VALUE FUNCTION
# =========================================================

def get_value(field):

    value = request.form.get(field)

    if value is None:

        return ""

    return value.strip()


# =========================================================
# GENERATE PDF
# =========================================================

@app.route('/generate', methods=['POST'])
def generate():

    # =====================================================
    # BASIC DETAILS
    # =====================================================

    full_name = get_value('full_name')
    designation = get_value('designation')
    department = get_value('department')
    email = get_value('email')
    phone = get_value('phone')
    address = get_value('address')

    scholar = get_value('scholar')
    scopus = get_value('scopus')
    orcid = get_value('orcid')
    linkedin = get_value('linkedin')

    summary = get_value('summary')

    # =====================================================
    # SIGNATURE UPLOAD
    # =====================================================

    signature_path = ""

    if 'signature' in request.files:

        signature = request.files['signature']

        if signature.filename != "":

            if not os.path.exists("static"):

                os.makedirs("static")

            signature_path = os.path.join(
                "static",
                "signature.png"
            )

            signature.save(signature_path)

    # =====================================================
    # CORE STRENGTHS
    # =====================================================

    strengths = request.form.getlist('strength[]')

    core_strengths = []

    for strength in strengths:

        if strength.strip() != "":

            core_strengths.append(
                f"\\item {strength.strip()}"
            )

    if len(core_strengths) == 0:

        core_strength_rows = ""
        core_strength_section = ""

    else:

        core_strength_rows = "\n".join(core_strengths)

        core_strength_section = (
            r"\section*{Core Academic Strengths}"
        )

    # =====================================================
    # RESEARCH PROFILE
    # =====================================================

    research_area = get_value('research_area')
    thesis_title = get_value('thesis_title')
    research_metrics = get_value('research_metrics')
    current_interests = get_value('current_interests')

    # =====================================================
    # SKILLS
    # =====================================================

    teaching_tools = get_value('teaching_tools')
    research_tools = get_value('research_tools')
    domain_tools = get_value('domain_tools')
    document_tools = get_value('document_tools')

    # =====================================================
    # PERSONAL DETAILS
    # =====================================================

    dob = get_value('dob')
    nationality = get_value('nationality')
    languages = get_value('languages')

    # =====================================================
    # CONTENT SECTIONS
    # =====================================================

    admin_content = get_value('admin_content')
    guidance_content = get_value('guidance_content')

    # =====================================================
    # PROFESSIONAL DEVELOPMENT
    # =====================================================

    fdp_entries = request.form.getlist('fdp_content[]')

    fdp_list = []

    for entry in fdp_entries:

        if entry.strip() != "":

            fdp_list.append(
                f"\\item {entry.strip()}"
            )

    if len(fdp_list) == 0:

        fdp_content = ""
        fdp_section = ""

    else:

        fdp_content = f"""
\\begin{{itemize}}

{chr(10).join(fdp_list)}

\\end{{itemize}}
"""

        fdp_section = (
            r"\section*{{Professional Development}}"
        )

    # =====================================================
    # AWARDS
    # =====================================================

    award_entries = request.form.getlist('award_content[]')

    award_list = []

    for entry in award_entries:

        if entry.strip() != "":

            award_list.append(
                f"\\item {entry.strip()}"
            )

    if len(award_list) == 0:

        award_content = ""
        award_section = ""

    else:

        award_content = f"""
\\begin{{itemize}}

{chr(10).join(award_list)}

\\end{{itemize}}
"""

        award_section = (
            r"\section*{{Awards and Recognition}}"
        )

    # =====================================================
    # MEMBERSHIPS
    # =====================================================

    membership_entries = request.form.getlist('membership_content[]')

    membership_list = []

    for entry in membership_entries:

        if entry.strip() != "":

            membership_list.append(
                f"\\item {entry.strip()}"
            )

    if len(membership_list) == 0:

        membership_content = ""
        membership_section = ""

    else:

        membership_content = f"""
\\begin{{itemize}}

{chr(10).join(membership_list)}

\\end{{itemize}}
"""

        membership_section = (
            r"\section*{{Professional Memberships}}"
        )

    # =====================================================
    # QUALIFICATIONS
    # =====================================================

    qualifications = []

    degrees = request.form.getlist('degree[]')
    specializations = request.form.getlist('specialization[]')
    institutes = request.form.getlist('institute[]')
    years = request.form.getlist('year[]')
    results = request.form.getlist('result[]')

    for i in range(len(degrees)):

        degree = degrees[i].strip()
        specialization = specializations[i].strip()
        institute = institutes[i].strip()
        year = years[i].strip()
        result = results[i].strip()

        if (
            degree == "" and
            specialization == "" and
            institute == "" and
            year == "" and
            result == ""
        ):

            continue

        qualifications.append(f"""
{degree} &
{specialization} &
{institute} &
{year} &
{result}
\\\\ \\hline
""")

    if len(qualifications) == 0:

        qualification_rows = ""
        qualification_section = ""

    else:

        qualification_rows = "".join(qualifications)

        qualification_section = (
            r"\section*{{Academic Qualifications}}"
        )

    # =====================================================
    # EXPERIENCE
    # =====================================================

    experiences = []

    exp_designation = request.form.getlist('exp_designation[]')
    exp_institute = request.form.getlist('exp_institute[]')
    exp_duration = request.form.getlist('exp_duration[]')
    exp_work = request.form.getlist('exp_work[]')

    for i in range(len(exp_designation)):

        designation_val = exp_designation[i].strip()
        institute_val = exp_institute[i].strip()
        duration_val = exp_duration[i].strip()
        work_val = exp_work[i].strip()

        if (
            designation_val == "" and
            institute_val == "" and
            duration_val == "" and
            work_val == ""
        ):

            continue

        experiences.append(f"""
{designation_val} &
{institute_val} &
{duration_val} &
{work_val}
\\\\ \\hline
""")

    if len(experiences) == 0:

        experience_rows = ""
        experience_section = ""

    else:

        experience_rows = "".join(experiences)

        experience_section = (
            r"\section*{{Teaching Experience}}"
        )

    # =====================================================
    # SUBJECTS
    # =====================================================

    subjects = []

    subject_names = request.form.getlist('subject[]')

    for subject in subject_names:

        if subject.strip() != "":

            subjects.append(
                f"\\item {subject.strip()}"
            )

    if len(subjects) == 0:

        subject_rows = ""
        subject_section = ""

    else:

        subject_rows = "\n".join(subjects)

        subject_section = (
            r"\section*{{Subjects Taught}}"
        )

    # =====================================================
    # JOURNAL PUBLICATIONS
    # =====================================================

    journals = []

    journal_titles = request.form.getlist('journal_title[]')
    journal_names = request.form.getlist('journal_name[]')
    journal_publishers = request.form.getlist('journal_publisher[]')
    journal_years = request.form.getlist('journal_year[]')

    for i in range(len(journal_titles)):

        title = journal_titles[i].strip()
        name = journal_names[i].strip()
        publisher = journal_publishers[i].strip()
        year = journal_years[i].strip()

        if (
            title == "" and
            name == "" and
            publisher == "" and
            year == ""
        ):

            continue

        journals.append(f"""
\\item {title},
{name},
{publisher},
{year}
""")

    if len(journals) == 0:

        journal_rows = ""
        journal_section = ""

    else:

        journal_rows = "\n".join(journals)

        journal_section = (
            r"\section*{{Journal Publications}}"
        )

    # =====================================================
    # CONFERENCE PUBLICATIONS
    # =====================================================

    conferences = []

    conference_titles = request.form.getlist('conference_title[]')
    conference_names = request.form.getlist('conference_name[]')
    conference_years = request.form.getlist('conference_year[]')

    for i in range(len(conference_titles)):

        title = conference_titles[i].strip()
        name = conference_names[i].strip()
        year = conference_years[i].strip()

        if (
            title == "" and
            name == "" and
            year == ""
        ):

            continue

        conferences.append(f"""
\\item {title},
{name},
{year}
""")

    if len(conferences) == 0:

        conference_rows = ""
        conference_section = ""

    else:

        conference_rows = "\n".join(conferences)

        conference_section = (
            r"\section*{{Conference Publications}}"
        )

    # =====================================================
    # BOOKS / PROJECTS
    # =====================================================

    books = []

    book_category = request.form.getlist('book_category[]')
    book_details = request.form.getlist('book_details[]')
    book_year = request.form.getlist('book_year[]')

    for i in range(len(book_category)):

        category = book_category[i].strip()
        details = book_details[i].strip()
        year = book_year[i].strip()

        if (
            category == "" and
            details == "" and
            year == ""
        ):

            continue

        books.append(f"""
{category} &
{details} &
{year}
\\\\ \\hline
""")

    if len(books) == 0:

        book_rows = ""
        book_section = ""

    else:

        book_rows = "".join(books)

        book_section = (
            r"\section*{{Books, Patents and Research Projects}}"
        )

    # =====================================================
    # CREATE GENERATED FOLDER
    # =====================================================

    if not os.path.exists("generated"):

        os.makedirs("generated")

    # =====================================================
    # READ TEMPLATE
    # =====================================================

    with open("template.tex", "r", encoding="utf-8") as file:

        latex_code = file.read()

    # =====================================================
    # BASIC REPLACEMENTS
    # =====================================================

    latex_code = latex_code.replace("FULLNAME", full_name)
    latex_code = latex_code.replace("DESIGNATION", designation)
    latex_code = latex_code.replace("DEPARTMENT", department)
    latex_code = latex_code.replace("EMAIL", email)
    latex_code = latex_code.replace("PHONE", phone)
    latex_code = latex_code.replace("ADDRESS", address)

    latex_code = latex_code.replace("SCHOLAR", scholar)
    latex_code = latex_code.replace("SCOPUS", scopus)
    latex_code = latex_code.replace("ORCID", orcid)
    latex_code = latex_code.replace("LINKEDIN", linkedin)

    latex_code = latex_code.replace("SUMMARY", summary)

    # =====================================================
    # REMOVE EMPTY SUMMARY
    # =====================================================

    if summary.strip() == "":

        latex_code = latex_code.replace(
            r"\section*{Professional Summary}",
            ""
        )

    # =====================================================
    # RESEARCH REPLACEMENTS
    # =====================================================

    latex_code = latex_code.replace(
        "RESEARCHAREA",
        research_area
    )

    latex_code = latex_code.replace(
        "THESISTITLE",
        thesis_title
    )

    latex_code = latex_code.replace(
        "RESEARCHMETRICS",
        research_metrics
    )

    latex_code = latex_code.replace(
        "CURRENTINTERESTS",
        current_interests
    )

    # =====================================================
    # REMOVE EMPTY RESEARCH PROFILE
    # =====================================================

    if (
        research_area.strip() == "" and
        thesis_title.strip() == "" and
        research_metrics.strip() == "" and
        current_interests.strip() == ""
    ):

        latex_code = latex_code.replace(
            r"\section*{Research Profile}",
            ""
        )

        latex_code = latex_code.replace(
            r"""
\begin{tabular}{p{4cm} p{10cm}}

\textbf{Research Area} &
RESEARCHAREA
\\

\textbf{Ph.D. Thesis Title} &
THESISTITLE
\\

\textbf{Research Metrics} &
RESEARCHMETRICS
\\

\textbf{Current Research Interests} &
CURRENTINTERESTS
\\

\end{tabular}
""",
            ""
        )

    # =====================================================
    # SKILLS REPLACEMENTS
    # =====================================================

    latex_code = latex_code.replace(
        "TEACHINGTOOLS",
        teaching_tools
    )

    latex_code = latex_code.replace(
        "RESEARCHTOOLS",
        research_tools
    )

    latex_code = latex_code.replace(
        "DOMAINTOOLS",
        domain_tools
    )

    latex_code = latex_code.replace(
        "DOCUMENTTOOLS",
        document_tools
    )

    # =====================================================
    # REMOVE EMPTY TECHNICAL SKILLS
    # =====================================================

    if (
        teaching_tools.strip() == "" and
        research_tools.strip() == "" and
        domain_tools.strip() == "" and
        document_tools.strip() == ""
    ):

        latex_code = latex_code.replace(
            r"\section*{Technical and Digital Skills}",
            ""
        )

    # =====================================================
    # PERSONAL DETAILS REPLACEMENTS
    # =====================================================

    latex_code = latex_code.replace(
        "DOB",
        dob
    )

    latex_code = latex_code.replace(
        "NATIONALITY",
        nationality
    )

    latex_code = latex_code.replace(
        "LANGUAGES",
        languages
    )

    # =====================================================
    # REMOVE EMPTY PERSONAL DETAILS
    # =====================================================

    if (
        dob.strip() == "" and
        nationality.strip() == "" and
        languages.strip() == ""
    ):

        latex_code = latex_code.replace(
            r"\section*{Personal Details}",
            ""
        )

    # =====================================================
    # CONTENT REPLACEMENTS
    # =====================================================

    latex_code = latex_code.replace(
        "ADMINCONTENT",
        admin_content
    )

    latex_code = latex_code.replace(
        "GUIDANCECONTENT",
        guidance_content
    )

    latex_code = latex_code.replace(
        "FDPCONTENT",
        fdp_content
    )

    latex_code = latex_code.replace(
        "AWARDCONTENT",
        award_content
    )

    latex_code = latex_code.replace(
        "MEMBERSHIPCONTENT",
        membership_content
    )

    # =====================================================
    # DYNAMIC TABLES
    # =====================================================

    latex_code = latex_code.replace(
        "QUALIFICATION_ROWS",
        qualification_rows
    )

    latex_code = latex_code.replace(
        "EXPERIENCE_ROWS",
        experience_rows
    )

    latex_code = latex_code.replace(
        "SUBJECT_ROWS",
        subject_rows
    )

    latex_code = latex_code.replace(
        "JOURNAL_ROWS",
        journal_rows
    )

    latex_code = latex_code.replace(
        "CONFERENCE_ROWS",
        conference_rows
    )

    latex_code = latex_code.replace(
        "BOOK_ROWS",
        book_rows
    )

    latex_code = latex_code.replace(
        "CORE_STRENGTH_SECTION",
        core_strength_section
    )

    latex_code = latex_code.replace(
        "CORE_STRENGTH_ROWS",
        core_strength_rows
    )

    # =====================================================
    # SIGNATURE
    # =====================================================

    if signature_path != "":

        signature_latex = r"\includegraphics[height=1.8cm]{static/signature.png}"

    else:

        signature_latex = ""

    latex_code = latex_code.replace(
        "SIGNATUREIMAGE",
        signature_latex
    )

    # =====================================================
    # REMOVE EMPTY SECTIONS
    # =====================================================

    latex_code = latex_code.replace(
        "QUALIFICATION_SECTION",
        qualification_section
    )

    latex_code = latex_code.replace(
        "EXPERIENCE_SECTION",
        experience_section
    )

    latex_code = latex_code.replace(
        "SUBJECT_SECTION",
        subject_section
    )

    latex_code = latex_code.replace(
        "JOURNAL_SECTION",
        journal_section
    )

    latex_code = latex_code.replace(
        "CONFERENCE_SECTION",
        conference_section
    )

    latex_code = latex_code.replace(
        "BOOK_SECTION",
        book_section
    )

    # =====================================================
    # REMOVE EMPTY BOOK TABLE
    # =====================================================

    if len(books) == 0:

        latex_code = latex_code.replace(
            r"""
\begin{longtable}{|p{3cm}|p{8cm}|p{3cm}|}

\hline

\textbf{Category} &
\textbf{Details} &
\textbf{Year / Status}

\\

\hline

BOOK_ROWS

\end{longtable}
""",
            ""
        )

    # =====================================================
    # REMOVE EMPTY EXPERIENCE TABLE
    # =====================================================

    if len(experiences) == 0:

        latex_code = latex_code.replace(
            r"""
\begin{longtable}{|p{3cm}|p{4cm}|p{2.5cm}|p{5cm}|}

\hline

\textbf{Designation} &
\textbf{Institute} &
\textbf{Duration} &
\textbf{Responsibilities}

\\

\hline

EXPERIENCE_ROWS

\end{longtable}
""",
            ""
        )

    # =====================================================
    # REMOVE EMPTY QUALIFICATION TABLE
    # =====================================================

    if len(qualifications) == 0:

        latex_code = latex_code.replace(
            r"""
\begin{longtable}{|p{2.5cm}|p{4cm}|p{4.5cm}|p{1.5cm}|p{2cm}|}

\hline

\textbf{Degree} &
\textbf{Specialization} &
\textbf{University / Institute} &
\textbf{Year} &
\textbf{Result}

\\

\hline

QUALIFICATION_ROWS

\end{longtable}
""",
            ""
        )

    # =====================================================
    # ADMIN SECTION
    # =====================================================

    if admin_content.strip() == "":

        latex_code = latex_code.replace(
            "ADMIN_SECTION",
            ""
        )

    else:

        latex_code = latex_code.replace(
            "ADMIN_SECTION",
            r"\section*{Academic Administration and Institutional Contributions}"
        )

    # =====================================================
    # GUIDANCE SECTION
    # =====================================================

    if guidance_content.strip() == "":

        latex_code = latex_code.replace(
            "GUIDANCE_SECTION",
            ""
        )

    else:

        latex_code = latex_code.replace(
            "GUIDANCE_SECTION",
            r"\section*{Student Guidance and Mentoring}"
        )

    latex_code = latex_code.replace(
        "FDP_SECTION",
        fdp_section
    )

    latex_code = latex_code.replace(
        "AWARD_SECTION",
        award_section
    )

    latex_code = latex_code.replace(
        "MEMBERSHIP_SECTION",
        membership_section
    )

    # =====================================================
    # SAVE TEX FILE
    # =====================================================

    tex_path = os.path.join(
        "generated",
        "output.tex"
    )

    with open(tex_path, "w", encoding="utf-8") as file:

        file.write(latex_code)

    # =====================================================
    # PDFLATEX PATH
    # =====================================================

    import platform

    if platform.system() == "Windows":

        pdflatex_path = (
            r"C:\Program Files\MiKTeX\miktex\bin\x64\pdflatex.exe"
        )

    else:

        pdflatex_path = "pdflatex"

    # =====================================================
    # COMPILE LATEX
    # =====================================================

    result = subprocess.run(

        [
            pdflatex_path,
            "-interaction=nonstopmode",
            "-output-directory=generated",
            tex_path
        ],

        capture_output=True,
        text=True
    )

    pdf_path = os.path.join(
        "generated",
        "output.pdf"
    )

    
    print(result.stdout)
    print(result.stderr)   
    if not os.path.exists(pdf_path):

        return f"""
        <h1>LaTeX Compilation Error</h1>

        <pre>{result.stdout}</pre>

        <pre>{result.stderr}</pre>
        """


    # =====================================================
    # PDF PATH
    # =====================================================
    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    safe_name = full_name.replace(" ", "_")

    safe_department = department.replace(" ", "_")

    pdf_filename = (
        f"{safe_name}_{safe_department}_{timestamp}.pdf"
    )
    
    pdf_path = os.path.join(
        "generated",
        "output.pdf"
    )

    new_pdf_path = os.path.join(
        "generated",
        pdf_filename
    )
    print("PDF PATH =", pdf_path)
    print("NEW PDF PATH =", new_pdf_path)
    print("EXISTS =", os.path.exists(new_pdf_path))
    if os.path.exists(pdf_path):

        os.rename(
            pdf_path,
            new_pdf_path
        )

    else:

        return """
        <h1>output.pdf was not generated by LaTeX</h1>
        """
    conn = sqlite3.connect(
        "cv_records.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO cv_records
        (
            name,
            department,
            date,
            time,
            filename
        )

        VALUES
        (?, ?, ?, ?, ?)
        """,
        (
            full_name,
            department,
            datetime.now().strftime("%d-%m-%Y"),
            datetime.now().strftime("%I:%M:%S %p"),
            pdf_filename
        )
    )

    conn.commit()

    conn.close()
    
    if not os.path.exists(new_pdf_path):

        return f"""
        <h1>PDF Generation Failed</h1>

        <pre>{result.stdout}</pre>

        <pre>{result.stderr}</pre>
        """

    # =====================================================
    # RETURN PDF
    # =====================================================

    return send_file(
        new_pdf_path,
        as_attachment=True
    )

# =========================================================
# RUN APP
# =========================================================

if __name__ == '__main__':

    app.run(debug=True)