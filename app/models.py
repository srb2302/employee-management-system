from app import db
from datetime import datetime, UTC


# ==========================================
# User Model
# ==========================================

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(UTC)
    )

    # One User -> One Employee
    employee = db.relationship(
        "Employee",
        back_populates="user",
        uselist=False,
        cascade="all, delete"
    )

    def __repr__(self):
        return f"<User {self.username}>"




# ==========================================
# Employee Model
# ==========================================

class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(
        db.String(20),
        unique=True,
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    phone = db.Column(
        db.String(15),
        nullable=False
    )

    department = db.Column(
        db.String(50),
        nullable=False
    )

    position = db.Column(
        db.String(50),
        nullable=False
    )

    salary = db.Column(
        db.Float,
        nullable=False
    )

    joining_date = db.Column(
        db.Date,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        default="Active"
    )

    photo = db.Column(
        db.String(255),
        default="default.png"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(UTC)
    )

    # Relationship back to User
    user = db.relationship(
        "User",
        back_populates="employee"
    )

    def __repr__(self):
        return f"<Employee {self.employee_id}>"