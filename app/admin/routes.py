from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from app import db
from app.models import User, Employee
from werkzeug.security import generate_password_hash
from datetime import datetime
import os
import uuid

UPLOAD_FOLDER = os.path.join("app", "static", "uploads")

admin_bp = Blueprint("admin", __name__)


# -----------------------------------
# Admin Dashboard
# -----------------------------------
@admin_bp.route("/admin/dashboard")
def dashboard():

    # Check Login
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    # Check Admin
    if session.get("role") != "Admin":
        flash("Access Denied!", "danger")
        return redirect(url_for("employee.dashboard"))

    total_users = User.query.count()

    total_employees = Employee.query.count()

    total_admins = User.query.filter_by(role="Admin").count()

    total_hr = User.query.filter_by(role="HR").count()

    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_employees=total_employees,
        total_admins=total_admins,
        total_hr=total_hr,
        recent_users=recent_users
    )


# -----------------------------------
# Users List
# -----------------------------------
@admin_bp.route("/users")
def users():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "Admin":
        flash("Access Denied!", "danger")
        return redirect(url_for("employee.dashboard"))

    users = User.query.all()

    return render_template(
        "admin/users.html",
        users=users
    )



# -----------------------------------
# Create HR
# -----------------------------------
@admin_bp.route("/create_hr", methods=["GET", "POST"])
def create_hr():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "Admin":
        flash("Access Denied!", "danger")
        return redirect(url_for("employee.dashboard"))

    if request.method == "POST":

        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        existing = User.query.filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if existing:
            flash("Username or Email already exists.", "danger")
            return render_template("admin/create_hr.html")

        from werkzeug.security import generate_password_hash

        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            role="HR"
        )

        db.session.add(user)
        db.session.commit()

        flash("HR created successfully.", "success")

        return redirect(url_for("admin.users"))

    return render_template("admin/create_hr.html")




# -----------------------------------
# Create Employee
# -----------------------------------
@admin_bp.route("/create_employee", methods=["GET", "POST"])
def create_employee():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") not in ["Admin", "HR"]:
        flash("Access Denied!", "danger")
        return redirect(url_for("employee.dashboard"))
    if request.method == "POST":

        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        employee_id = request.form.get("employee_id")
        name = request.form.get("name")
        phone = request.form.get("phone")
        department = request.form.get("department")
        position = request.form.get("position")
        salary = float(request.form.get("salary"))
        joining_date = datetime.strptime(
            request.form.get("joining_date"),
            "%Y-%m-%d"
        ).date()
        status = request.form.get("status")

        # Password check
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("admin.create_employee"))

        # Duplicate checks
        if User.query.filter_by(username=username).first():
            flash("Username already exists.", "danger")
            return redirect(url_for("admin.create_employee"))

        if User.query.filter_by(email=email).first():
            flash("Email already exists.", "danger")
            return redirect(url_for("admin.create_employee"))

        if Employee.query.filter_by(employee_id=employee_id).first():
            flash("Employee ID already exists.", "danger")
            return redirect(url_for("admin.create_employee"))

        # Create User
        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            role="Employee"
        )

        db.session.add(user)
        db.session.flush()      # Gives us user.id before commit

        filename = "default.png"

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

        employee = Employee(

            employee_id=employee_id,

            user_id=user.id,

            name=name,

            phone=phone,

            department=department,

            position=position,

            salary=salary,

            joining_date=joining_date,

            status=status,

            photo=filename
        )

        db.session.add(employee)

        db.session.commit()

        flash("Employee created successfully.", "success")

        return redirect(url_for("employee.employee_list"))

    return render_template("admin/create_employee.html")
# -----------------------------------
# Change Role
# -----------------------------------
@admin_bp.route("/change_role/<int:user_id>", methods=["GET", "POST"])
def change_role(user_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "Admin":
        flash("Access Denied!", "danger")
        return redirect(url_for("employee.dashboard"))

    user = User.query.get_or_404(user_id)
    
    

# Prevent admin from changing their own role
    if user.id == session["user_id"]:
        flash("You cannot change your own role.", "warning")
        return redirect(url_for("admin.users"))

    if request.method == "POST":
        
        
        role = request.form.get("role")

        if role not in ["Admin", "HR", "Employee"]:
            flash("Invalid role selected.", "danger")
            return redirect(url_for("admin.change_role", user_id=user.id))

        user.role = role

        db.session.commit()

        flash("User role updated successfully!", "success")

        return redirect(url_for("admin.users"))

    return render_template(
        "admin/change_role.html",
        user=user
    )


# -----------------------------------
# Delete User
# -----------------------------------
@admin_bp.route("/delete_user/<int:user_id>", methods=["POST"])
def delete_user(user_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "Admin":
        flash("Access Denied!", "danger")
        return redirect(url_for("employee.dashboard"))

    user = User.query.get_or_404(user_id)

    # Don't allow deleting yourself
    if user.id == session["user_id"]:
        flash("You cannot delete your own account.", "warning")
        return redirect(url_for("admin.users"))

    db.session.delete(user)
    db.session.commit()

    flash("User deleted successfully!", "success")

    return redirect(url_for("admin.users"))