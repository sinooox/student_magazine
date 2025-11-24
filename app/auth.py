from . import db
from .forms import LoginForm, RegisterForm, ChangePasswordForm, CSRF
from .models import User, RoleEnum
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user, login_required
from urllib.parse import urlparse, urljoin

bp = Blueprint("auth", __name__)

def is_safe_url(target):
    if not target:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return (test_url.scheme in ("http", "https")) and (ref_url.netloc == test_url.netloc)

@bp.route("/login", methods=["GET", "POST"])
def auth_login():
    if current_user.is_authenticated:
        return redirect(url_for("posts.index"))
    form = LoginForm()
    next_url = request.args.get("next")
    if form.validate_on_submit():
        login_val = form.login.data.strip().lower()
        password = form.password.data
        user = User.query.filter_by(login=login_val).first()
        if not user or not user.check_password(password) or user.is_blocked:
            flash("Неверный логин или пароль, либо аккаунт заблокирован", "danger")
            return render_template("login.html", form=form)
        login_user(user)
        if next_url and is_safe_url(next_url):
            return redirect(next_url)
        return redirect(url_for("posts.index"))
    return render_template("login.html", form=form)

@bp.route("/register", methods=["GET", "POST"])
def auth_register():
    if current_user.is_authenticated:
        return redirect(url_for("posts.index"))
    form = RegisterForm()
    if form.validate_on_submit():
        login_val = form.login.data.strip().lower()
        display_name = form.display_name.data.strip()
        password = form.password.data
        if User.query.filter_by(login=login_val).first():
            flash("Пользователь с таким логином уже существует", "warning")
            return render_template("register.html", form=form)
        user = User(login=login_val, display_name=display_name, role=RoleEnum.reader)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return redirect(url_for("posts.index"))
    return render_template("register.html", form=form)

@bp.route("/logout")
@login_required
def auth_logout():
    logout_user()
    return redirect(url_for("auth.auth_login"))

@bp.route("/profile")
@login_required
def profile():
    csrf = CSRF()
    return render_template("profile.html", csrf=csrf)

@bp.route("/profile/change_password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        old = form.old_password.data
        new = form.new_password.data
        if not current_user.check_password(old):
            flash("Старый пароль неверный", "danger")
            return render_template("change_password.html", form=form)
        current_user.set_password(new)
        db.session.commit()
        flash("Пароль успешно изменён", "success")
        return redirect(url_for("auth.profile"))
    return render_template("change_password.html", form=form)