from . import db
from .models import Post, Comment, User, RoleEnum
from .forms import PostForm, CommentForm, CSRF, PostForm as PF
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, abort, flash, current_app
from flask_login import login_required, current_user
from sqlalchemy.orm import selectinload

bp = Blueprint("posts", __name__)

def roles_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for("auth.auth_login"))
            if current_user.is_blocked:
                abort(403)
            allowed = [r if isinstance(r,str) else r.value for r in roles]
            if current_user.role.value not in allowed:
                abort(403)
            return f(*args, **kwargs)
        return wrapper
    return decorator

@bp.route("/")
@login_required
def index():
    try:
        category = request.args.get("category")
        q = db.session.query(Post).options(selectinload(Post.author)).order_by(Post.created_at.desc())
        if category:
            q = q.filter(Post.category == category)
        posts = q.all()
        posts_serialized = []
        for p in posts:
            posts_serialized.append({
                "id": p.id,
                "title": p.title,
                "category": p.category,
                "preview": p.preview,
                "content": p.content,
                "author": p.author.display_name if p.author else "",
                "author_id": p.author_id,
                "created_at": p.created_at
            })
        categories = [c[0] for c in PF().category.choices]
        csrf = CSRF()
        return render_template("index.html", posts=posts_serialized, csrf=csrf, categories=categories, current_category=category)
    except Exception:
        current_app.logger.exception("Error in posts.index")
        raise

@bp.route("/post/<int:post_id>")
@login_required
def show(post_id):
    post = Post.query.get_or_404(post_id)
    comments = [c for c in post.comments if not c.is_deleted]
    form = CommentForm()
    return render_template("post.html", post=post, comments=comments, form=form)

@bp.route("/newpost", methods=["GET","POST"])
@roles_required("editor", "admin")
def newpost():
    form = PostForm()
    if request.method == "GET":
        edit_id = request.args.get("edit")
        if edit_id:
            post = Post.query.get(edit_id)
            if not post or (post.author_id != current_user.id and current_user.role != RoleEnum.admin):
                abort(403)
            form.id.data = str(post.id)
            form.title.data = post.title
            form.category.data = post.category
            form.preview.data = post.preview
            form.content.data = post.content
        return render_template("newpost.html", form=form)
    if form.validate_on_submit():
        pid = form.id.data
        title = form.title.data.strip()
        category = form.category.data
        preview = form.preview.data.strip() if form.preview.data else None
        content = form.content.data.strip()
        if pid:
            post = Post.query.get(pid)
            if not post or (post.author_id != current_user.id and current_user.role != RoleEnum.admin):
                abort(403)
            post.title = title
            post.category = category
            post.preview = preview
            post.content = content
            db.session.commit()
            flash("Пост обновлён", "success")
            return redirect(url_for("posts.index"))
        post = Post(title=title, category=category, preview=preview, content=content, author_id=current_user.id)
        db.session.add(post)
        db.session.commit()
        flash("Пост опубликован", "success")
        return redirect(url_for("posts.index"))
    return render_template("newpost.html", form=form)

@bp.route("/post/<int:post_id>/comment", methods=["POST"])
@login_required
def add_comment(post_id):
    post = Post.query.get_or_404(post_id)
    form = CommentForm()
    if form.validate_on_submit():
        content = form.content.data.strip()
        comment = Comment(content=content, post_id=post.id, author_id=current_user.id)
        db.session.add(comment)
        db.session.commit()
        flash("Комментарий добавлен", "success")
    else:
        flash("Ошибка: комментарий пуст или слишком длинный", "warning")
    return redirect(url_for("posts.show", post_id=post_id))

@bp.route("/comment/<int:comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    if current_user.role == RoleEnum.admin or (comment.author_id == current_user.id):
        if current_user.role == RoleEnum.admin:
            db.session.delete(comment)
            db.session.commit()
            flash("Комментарий удалён", "info")
            return redirect(request.referrer or url_for("posts.index"))
        else:
            comment.is_deleted = True
            db.session.commit()
            flash("Комментарий помечен как удалённый", "info")
            return redirect(request.referrer or url_for("posts.index"))
    abort(403)

@bp.route("/post/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if current_user.role == RoleEnum.admin or post.author_id == current_user.id:
        db.session.delete(post)
        db.session.commit()
        flash("Пост удалён", "info")
        return redirect(url_for("posts.index"))
    abort(403)

@bp.route("/admin/block_user/<int:user_id>", methods=["POST"])
@login_required
def block_user(user_id):
    if current_user.role != RoleEnum.admin:
        abort(403)
    target = User.query.get_or_404(user_id)
    if target.role == RoleEnum.admin:
        flash("Нельзя блокировать другого администратора", "warning")
        return redirect(request.referrer or url_for("posts.index"))
    target.is_blocked = True
    db.session.commit()
    flash("Пользователь заблокирован", "info")
    return redirect(request.referrer or url_for("posts.index"))