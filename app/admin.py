from . import db
from .forms import CSRF
from .models import User, RoleEnum
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

bp = Blueprint("admin", __name__, url_prefix="/admin")

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for("auth.auth_login"))
        if current_user.role != RoleEnum.admin:
            abort(403)
        return f(*args, **kwargs)
    return wrapper

@bp.route("/users")
@login_required
@admin_required
def users():
    q = request.args.get("q", "").strip()
    query = User.query.order_by(User.created_at.desc())
    if q:
        ilike = f"%{q}%"
        query = query.filter((User.login.ilike(ilike)) | (User.display_name.ilike(ilike)))
    users = query.all()
    csrf = CSRF()
    return render_template("admin_users.html", users=users, q=q, csrf=csrf)

@bp.route("/user/<int:user_id>/set_role", methods=["POST"])
@login_required
@admin_required
def set_role(user_id):
    target = User.query.get_or_404(user_id)
    new_role = request.form.get("role")
    if new_role not in ("reader", "editor"):
        flash("Недопустимая роль", "warning")
        return redirect(request.referrer or url_for("admin.users"))
    if target.role == RoleEnum.admin:
        flash("Нельзя менять роль другого администратора", "warning")
        return redirect(request.referrer or url_for("admin.users"))
    target.role = RoleEnum(new_role)
    db.session.commit()
    flash("Роль пользователя обновлена", "success")
    return redirect(request.referrer or url_for("admin.users"))

@bp.route("/user/<int:user_id>/toggle_block", methods=["POST"])
@login_required
@admin_required
def toggle_block(user_id):
    target = User.query.get_or_404(user_id)
    if target.role == RoleEnum.admin:
        flash("Нельзя изменять статус блока другого администратора", "warning")
        return redirect(request.referrer or url_for("admin.users"))
    if target.id == current_user.id:
        flash("Нельзя блокировать/разблокировать себя", "warning")
        return redirect(request.referrer or url_for("admin.users"))
    target.is_blocked = not target.is_blocked
    db.session.commit()
    state = "заблокирован" if target.is_blocked else "разблокирован"
    flash(f"Пользователь {state}", "info")
    return redirect(request.referrer or url_for("admin.users"))