from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash
from app.models import User

auth_bp = Blueprint("auth", __name__)


# ==========================================
# Home
# ==========================================
@auth_bp.route("/")
def home():

    if "user_id" in session:

        role = session.get("role")

        if role == "Admin":
            return redirect(url_for("admin.dashboard"))

        elif role == "HR":
            return redirect(url_for("employee.dashboard"))

        else:
            return redirect(url_for("employee.dashboard"))

    return redirect(url_for("auth.login"))


# ==========================================
# Login
# ==========================================
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("auth.home"))

    if request.method == "POST":

        username = request.form.get("username").strip()

        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if user is None:

            flash("Invalid Username or Password.", "danger")

            return render_template("auth/login.html")

        if not check_password_hash(user.password, password):

            flash("Invalid Username or Password.", "danger")

            return render_template("auth/login.html")

        # Login Successful
        session["user_id"] = user.id
        session["username"] = user.username
        session["role"] = user.role

        flash(f"Welcome {user.username}!", "success")

        # Redirect according to role

        if user.role == "Admin":
            return redirect(url_for("admin.dashboard"))

        elif user.role == "HR":
            return redirect(url_for("employee.dashboard"))

        else:
            return redirect(url_for("employee.dashboard"))

    return render_template("auth/login.html")


# ==========================================
# Logout
# ==========================================
@auth_bp.route("/logout")
def logout():

    session.clear()

    flash("Logged out successfully.", "info")

    return redirect(url_for("auth.login"))