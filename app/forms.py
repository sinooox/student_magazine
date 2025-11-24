from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, HiddenField
from wtforms.validators import DataRequired, Length, EqualTo, Regexp

class CSRF(FlaskForm):
    pass

class LoginForm(FlaskForm):
    login = StringField("Логин", validators=[DataRequired(), Length(min=3, max=150), Regexp(r'^[A-Za-z0-9_.-]+$', message="Логин содержит недопустимые символы")])
    password = PasswordField("Пароль", validators=[DataRequired(), Length(min=6)])

class RegisterForm(FlaskForm):
    login = StringField("Логин", validators=[DataRequired(), Length(min=3, max=150), Regexp(r'^[A-Za-z0-9_.-]+$', message="Логин содержит недопустимые символы")])
    display_name = StringField("Отображаемое имя", validators=[DataRequired(), Length(min=3, max=255)])
    password = PasswordField("Пароль", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Подтвердите пароль", validators=[DataRequired(), EqualTo('password', message='Пароли должны совпадать')])

class PostForm(FlaskForm):
    id = HiddenField()
    title = StringField("Заголовок", validators=[DataRequired(), Length(max=300)])
    category = SelectField("Категория", choices=[("Новости","Новости"),("Интервью","Интервью"),("Афиша","Афиша"),("Аналитика","Аналитика")], validators=[DataRequired()])
    preview = StringField("Краткий анонс", validators=[Length(max=1000)])
    content = TextAreaField("Текст", validators=[DataRequired(), Length(min=1)])

class CommentForm(FlaskForm):
    content = TextAreaField("Комментарий", validators=[DataRequired(), Length(min=1, max=2000)])

class ChangePasswordForm(FlaskForm):
    old_password = PasswordField("Старый пароль", validators=[DataRequired(), Length(min=6)])
    new_password = PasswordField("Новый пароль", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Подтвердите новый пароль", validators=[DataRequired(), EqualTo('new_password', message='Пароли должны совпадать')])