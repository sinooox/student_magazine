from .config import Config
from flask import Flask, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login = LoginManager()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(Config)

    app.config.setdefault("APP_NAME", "Студенческая газета")

    db.init_app(app)
    login.init_app(app)
    login.login_view = "auth.auth_login"
    csrf.init_app(app)

    from .auth import bp as auth_bp
    from .posts import bp as posts_bp
    from .admin import bp as admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(posts_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_app_name():
        return {"app_name": app.config.get("APP_NAME", app.import_name)}

    @app.before_request
    def require_login_for_everything():
        endpoint = request.endpoint
        if not endpoint:
            return None
        if endpoint.startswith("static"):
            return None
        if endpoint.startswith("auth."):
            return None
        if current_user.is_authenticated:
            return None
        return redirect(url_for("auth.auth_login", next=request.path))

    return app