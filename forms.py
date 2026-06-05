# Base class for Flask-WTF forms
from flask_wtf import FlaskForm

# Form fields: StringField/EmailField/PasswordField for inputs, SubmitField for submit buttons
from wtforms import EmailField, PasswordField, StringField, SubmitField

# Validators
from wtforms.validators import DataRequired, Email, EqualTo, Length


class SearchForm(FlaskForm):
    """City search form — used on the /search page."""

    # "City" text field: required, shows English error message when empty
    city = StringField(
        "City",
        validators=[DataRequired(message="Please enter a city name")],
    )

    # Submit button for the form
    submit = SubmitField("Search")


class LoginForm(FlaskForm):
    """Login form — used on the /login page."""

    username = StringField(
        "Username",
        validators=[DataRequired()],
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6)],
    )

    submit = SubmitField("Accedi")


class RegisterForm(FlaskForm):
    """Registration form — used on the /register page."""

    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=3, max=20)],
    )

    email = EmailField(
        "Email",
        validators=[DataRequired(), Email()],
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6)],
    )

    confirm_password = PasswordField(
        "Confirm password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Le password non corrispondono"),
        ],
    )

    submit = SubmitField("Registrati")
