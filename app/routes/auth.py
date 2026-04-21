from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.get("/login")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    return render_template("auth/login.html")


@auth_bp.post("/login")
def login_post():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        flash("Invalid username or password.", "danger")
        return redirect(url_for("auth.login"))

    login_user(user)
    return redirect(url_for("main.index"))


@auth_bp.get("/register")
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    return render_template("auth/register.html")


@auth_bp.post("/register")
def register_post():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""
    confirm = request.form.get("confirm") or ""

    if not username or not password:
        flash("Username and password are required.", "danger")
        return redirect(url_for("auth.register"))
    if password != confirm:
        flash("Passwords do not match.", "danger")
        return redirect(url_for("auth.register"))
    if User.query.filter_by(username=username).first():
        flash("Username already exists.", "warning")
        return redirect(url_for("auth.register"))

    user = User(username=username, role="user")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    flash("Account created. Please log in.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


@auth_bp.get("/change-password")
@login_required
def change_password():
    return render_template("auth/change_password.html")


@auth_bp.post("/change-password")
@login_required
def change_password_post():
    current_password = request.form.get("current_password") or ""
    new_password = request.form.get("new_password") or ""
    confirm_password = request.form.get("confirm_password") or ""

    if not current_user.check_password(current_password):
        flash("Current password is incorrect.", "danger")
        return redirect(url_for("auth.change_password"))
    if not new_password:
        flash("New password is required.", "danger")
        return redirect(url_for("auth.change_password"))
    if len(new_password) < 6:
        flash("New password must be at least 6 characters.", "danger")
        return redirect(url_for("auth.change_password"))
    if new_password != confirm_password:
        flash("New passwords do not match.", "danger")
        return redirect(url_for("auth.change_password"))

    current_user.set_password(new_password)
    db.session.commit()

    flash("Password changed successfully.", "success")
    return redirect(url_for("main.index"))
