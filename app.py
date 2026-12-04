
import os
from pathlib import Path
from functools import wraps
from flask_wtf.csrf import CSRFProtect

import mysql.connector
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)
from werkzeug.security import check_password_hash
from dotenv import load_dotenv

from database import get_db_connection


# ==========================================
# 1. ENVIRONMENT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(
    dotenv_path=BASE_DIR / ".env",
    override=True
)

app = Flask(__name__, template_folder="templete")

app.secret_key = os.environ.get("CIVICFIX_SECRET_KEY")
app.config["WTF_CSRF_ENABLED"] = True
app.config["WTF_CSRF_TIME_LIMIT"] = 3600

csrf = CSRFProtect(app)

if not app.secret_key:
    raise RuntimeError(
        "CIVICFIX_SECRET_KEY is missing from .env"
    )

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)


# ==========================================
# 2. ADMIN CONFIGURATION
# ==========================================

ADMIN_USERNAME = os.environ.get(
    "CIVICFIX_ADMIN_USERNAME"
)

ADMIN_PASSWORD_HASH = os.environ.get(
    "CIVICFIX_ADMIN_PASSWORD_HASH"
)


# ==========================================
# 3. ADMIN LOGIN PROTECTION
# ==========================================

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):
            flash("Please login as admin.")
            return redirect(url_for("admin_login"))

        return function(*args, **kwargs)

    return wrapper


# ==========================================
# 4. HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# 5. SUBMIT COMPLAINT
# ==========================================

@app.route("/submit", methods=["POST"])
def submit():

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    category = request.form.get("category", "").strip()
    location = request.form.get("location", "").strip()
    description = request.form.get("description", "").strip()

    if not all([name, email, category, location, description]):
        flash("Please fill in all complaint fields.")
        return redirect(url_for("home"))

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
            INSERT INTO complaints
            (name, email, category, location, description, status)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            name,
            email,
            category,
            location,
            description,
            "Pending"
        )

        cursor.execute(sql, values)
        connection.commit()

        complaint_id = cursor.lastrowid

        flash(
            f"Complaint submitted successfully! "
            f"Your Complaint ID is {complaint_id}"
        )

        return redirect(url_for("home"))

    except mysql.connector.Error:

        if connection:
            connection.rollback()

        app.logger.exception("Complaint submission failed")

        flash("Unable to submit complaint. Please try again.")

        return redirect(url_for("home"))

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==========================================
# 6. TRACK COMPLAINT
# ==========================================

@app.route("/track", methods=["GET", "POST"])
def track():

    complaint = None

    if request.method == "POST":

        complaint_id = request.form.get(
            "complaint_id", ""
        ).strip()

        if not complaint_id.isdigit():
            flash("Please enter a valid Complaint ID.")
            return render_template(
                "track.html",
                complaint=None
            )

        connection = None
        cursor = None

        try:

            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                """
                SELECT *
                FROM complaints
                WHERE id = %s
                """,
                (complaint_id,)
            )

            complaint = cursor.fetchone()

            if not complaint:
                flash("Complaint not found.")

        except mysql.connector.Error:

            app.logger.exception("Complaint tracking failed")

            flash("Unable to track complaint.")

        finally:

            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template(
        "track.html",
        complaint=complaint
    )


# ==========================================
# 7. ADMIN LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def admin_login():

    if session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        if not ADMIN_USERNAME or not ADMIN_PASSWORD_HASH:
            app.logger.error("Admin credentials are missing.")
            flash("Admin login is not configured.")
            return render_template("login.html")

        if (
            username == ADMIN_USERNAME
            and check_password_hash(
                ADMIN_PASSWORD_HASH,
                password
            )
        ):

            session.clear()
            session["admin_logged_in"] = True
            session["admin_username"] = username

            flash("Admin login successful!")

            return redirect(url_for("admin"))

        flash("Invalid username or password.")

    return render_template("login.html")


# ==========================================
# 8. ADMIN LOGOUT
# ==========================================

@app.route("/logout", methods=["POST"])
@admin_required
def admin_logout():

    session.clear()

    flash("You have logged out successfully.")

    return redirect(url_for("admin_login"))


# ==========================================
# 9. ADMIN DASHBOARD
# ==========================================

@app.route("/admin")
@admin_required
def admin():

    connection = None
    cursor = None

    search = request.args.get(
        "search", ""
    ).strip()

    category = request.args.get(
        "category", ""
    ).strip()

    status = request.args.get(
        "status", ""
    ).strip()

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Resolved"
    ]

    try:

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Search and filter
        sql = """
            SELECT *
            FROM complaints
            WHERE 1=1
        """

        params = []

        if search:

            if search.isdigit():

                sql += """
                    AND (
                        id = %s
                        OR name LIKE %s
                        OR email LIKE %s
                    )
                """

                params.extend([
                    int(search),
                    f"%{search}%",
                    f"%{search}%"
                ])

            else:

                sql += """
                    AND (
                        name LIKE %s
                        OR email LIKE %s
                    )
                """

                params.extend([
                    f"%{search}%",
                    f"%{search}%"
                ])

        if category:

            sql += " AND category = %s"
            params.append(category)

        if status in allowed_statuses:

            sql += " AND status = %s"
            params.append(status)

        sql += " ORDER BY id DESC"

        cursor.execute(sql, tuple(params))

        complaints = cursor.fetchall()

        # Dashboard statistics
        cursor.execute("""
            SELECT
                COUNT(*) AS total_complaints,

                SUM(
                    CASE
                        WHEN status = 'Pending'
                        THEN 1 ELSE 0
                    END
                ) AS pending,

                SUM(
                    CASE
                        WHEN status = 'In Progress'
                        THEN 1 ELSE 0
                    END
                ) AS in_progress,

                SUM(
                    CASE
                        WHEN status = 'Resolved'
                        THEN 1 ELSE 0
                    END
                ) AS resolved

            FROM complaints
        """)

        stats = cursor.fetchone()

        # Category list
        cursor.execute("""
            SELECT DISTINCT category
            FROM complaints
            WHERE category IS NOT NULL
            AND category != ''
            ORDER BY category
        """)

        categories = cursor.fetchall()

        return render_template(
            "admin.html",
            complaints=complaints,
            stats=stats,
            categories=categories,
            search=search,
            selected_category=category,
            selected_status=status
        )

    except mysql.connector.Error:

        app.logger.exception("Admin dashboard failed")

        return "Unable to load complaints.", 500

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==========================================
# 10. UPDATE COMPLAINT STATUS
# ==========================================

@app.route("/update_status", methods=["POST"])
@admin_required
def update_status():

    complaint_id = request.form.get(
        "complaint_id", ""
    ).strip()

    status = request.form.get("status")

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Resolved"
    ]

    if (
        not complaint_id.isdigit()
        or status not in allowed_statuses
    ):

        flash("Invalid complaint or status.")

        return redirect(url_for("admin"))

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Get existing status
        cursor.execute(
            """
            SELECT status
            FROM complaints
            WHERE id = %s
            """,
            (complaint_id,)
        )

        complaint = cursor.fetchone()

        if not complaint:

            flash("Complaint not found.")

            return redirect(url_for("admin"))

        old_status = complaint["status"]

        # Save only if status changes
        if old_status != status:

            cursor.execute(
                """
                UPDATE complaints
                SET status = %s
                WHERE id = %s
                """,
                (status, complaint_id)
            )

            cursor.execute(
                """
                INSERT INTO complaint_status_history
                (
                    complaint_id,
                    old_status,
                    new_status
                )
                VALUES (%s, %s, %s)
                """,
                (
                    complaint_id,
                    old_status,
                    status
                )
            )

            connection.commit()

            flash(
                "Status updated and history saved successfully!"
            )

        else:

            flash("Status is already the same.")

    except mysql.connector.Error:

        if connection:
            connection.rollback()

        app.logger.exception("Status update failed")

        flash("Unable to update complaint status.")

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return redirect(url_for("admin"))


# ==========================================
# 11. COMPLAINT STATUS HISTORY
# ==========================================

@app.route("/complaint_history/<int:complaint_id>")
@admin_required
def complaint_history(complaint_id):

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Check complaint
        cursor.execute(
            """
            SELECT id
            FROM complaints
            WHERE id = %s
            """,
            (complaint_id,)
        )

        complaint = cursor.fetchone()

        if not complaint:
            return "Complaint not found.", 404

        # Get history
        cursor.execute(
            """
            SELECT
                old_status,
                new_status,
                changed_at
            FROM complaint_status_history
            WHERE complaint_id = %s
            ORDER BY changed_at DESC
            """,
            (complaint_id,)
        )

        history = cursor.fetchall()

        return render_template(
            "history.html",
            complaint_id=complaint_id,
            history=history
        )

    except mysql.connector.Error:

        app.logger.exception(
            "Complaint history failed"
        )

        return "Unable to load complaint history.", 500

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==========================================
# 12. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )
