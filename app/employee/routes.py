from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app import db
from app.models import Employee, User

from datetime import datetime
from werkzeug.utils import secure_filename

import os
import uuid

employee_bp = Blueprint("employee", __name__)

UPLOAD_FOLDER = "app/static/uploads"


# ==========================================
# Dashboard
# ==========================================
@employee_bp.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    employees = []

    if session.get("role") in ["Admin", "HR"]:
        employees = Employee.query.all()

    return render_template(
        "employee/dashboard.html",
        employees=employees
    )


# ==========================================
# Employee List
# ==========================================
@employee_bp.route("/employees")
def employee_list():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    employees = Employee.query.all()
    
    # if session.get("role") not in ["Admin", "HR"]:
    #     flash("Access Denied!", "danger")
    #     return redirect(url_for("employee.dashboard"))

    return render_template(
        "employee/employee_list.html",
        employees=employees
    )

# ==========================================
# Edit Employee
# ==========================================
@employee_bp.route("/edit_employee/<int:employee_id>", methods=["GET", "POST"])
def edit_employee(employee_id):

    if session.get("role") not in ["Admin", "HR"]:
        flash("Access Denied!", "danger")
        return redirect(url_for("employee.dashboard"))

    employee = Employee.query.get_or_404(employee_id)

    if request.method == "POST":

        employee.employee_id = request.form.get("employee_id")
        employee.name = request.form.get("name")
        employee.phone = request.form.get("phone")
        employee.department = request.form.get("department")
        employee.position = request.form.get("position")
        employee.salary = float(request.form.get("salary"))

        employee.joining_date = datetime.strptime(
            request.form.get("joining_date"),
            "%Y-%m-%d"
        ).date()

        employee.status = request.form.get("status")

        photo = request.files.get("photo")

        if photo and photo.filename:

            ext = photo.filename.rsplit(".", 1)[1].lower()

            filename = f"{uuid.uuid4().hex}.{ext}"

            os.makedirs(UPLOAD_FOLDER, exist_ok=True)

            photo.save(
                os.path.join(
                    UPLOAD_FOLDER,
                    filename
                )
            )

            employee.photo = filename

        db.session.commit()

        flash("Employee updated successfully!", "success")

        return redirect(url_for("employee.employee_list"))

    return render_template(
        "employee/edit_employee.html",
        employee=employee
    )


# ==========================================
# Delete Employee
# ==========================================
@employee_bp.route("/delete_employee/<int:employee_id>", methods=["POST"])
def delete_employee(employee_id):

    if session.get("role") != "Admin":
        flash("Only Admin can delete employees.", "danger")
        return redirect(url_for("employee.employee_list"))

    employee = Employee.query.get_or_404(employee_id)

    user = employee.user

    db.session.delete(employee)

    if user:
        db.session.delete(user)

        db.session.commit()

        flash("Employee deleted successfully!", "success")

        return redirect(url_for("employee.employee_list"))


# ==========================================
# Profile
# ==========================================
@employee_bp.route("/profile")
@employee_bp.route("/profile/<int:employee_id>")
def profile(employee_id=None):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if employee_id:

        if session.get("role") not in ["Admin", "HR"]:
            flash("Access Denied!", "danger")
            return redirect(url_for("employee.dashboard"))

        employee = Employee.query.get_or_404(employee_id)

    else:

        employee = Employee.query.filter_by(
            user_id=session["user_id"]
        ).first()

    if employee is None:
        flash("Profile not found.", "warning")
        return redirect(url_for("employee.dashboard"))

    return render_template(
        "employee/profile.html",
        employee=employee
    )