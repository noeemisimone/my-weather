import os
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from sqlalchemy import func

from config import config_map
from forms import LoginForm, RegisterForm, SearchForm
from models import City, SearchHistory, User, db
from test_api import format_weather, get_forecast, get_weather

app = Flask(__name__)

env = os.environ.get("FLASK_ENV", "development")
app.config.from_object(config_map.get(env, config_map["development"]))

db.init_app(app)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("You must log in", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


@app.context_processor
def inject_current_user():
    user_id = session.get("user_id")
    current_user = db.session.get(User, user_id) if user_id else None
    return {"current_user": current_user}


# ---------------------------------------------------------------------------
# Public routes (no authentication required)
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        user = User.query.filter_by(username=username).first()
        if user is None or not user.check_password(password):
            flash("Username o password errati", "error")
            return render_template("login.html", form=form)

        session["user_id"] = user.id
        flash("Login successful!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html", form=form)


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data.strip()
        email = form.email.data.strip()
        password = form.password.data

        if User.query.filter_by(username=username).first():
            flash("Username already taken.", "error")
            return render_template("register.html", form=form)

        if User.query.filter_by(email=email).first():
            flash("Email already registered.", "error")
            return render_template("register.html", form=form)

        user = User(username=username, email=email)
        user.set_password(password)

        try:
            db.session.add(user)
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("Error creating account. Please try again.", "error")
            return render_template("register.html", form=form)

        flash("Account created! You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out", "success")
    return redirect(url_for("login"))


# --- Weather lookup pages -------------------------------------------------

@app.route("/Pechino")
def Pechino():
    data = get_weather("Pechino")
    weather = format_weather(data)
    return render_template("meteo.html", weather=weather)


@app.route("/London")
def London():
    data = get_weather("London")
    weather = format_weather(data)
    return render_template("meteo.html", weather=weather)


@app.route("/Toronto")
def Toronto():
    data = get_weather("Toronto")
    weather = format_weather(data)
    return render_template("meteo.html", weather=weather)


@app.route("/Roma")
def Roma():
    data = get_weather("Rome")
    weather = format_weather(data)
    return render_template("meteo.html", weather=weather)


# ---------------------------------------------------------------------------
# Private routes (will require authentication)
# ---------------------------------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    weather = format_weather(get_weather("Rome,IT"))
    forecast = get_forecast("Rome,IT")
    user = db.session.get(User, session["user_id"])
    saved_cities = user.cities
    return render_template(
        "dashboard.html",
        weather=weather,
        forecast=forecast,
        saved_cities=saved_cities,
    )


@app.route("/search", methods=["GET", "POST"])
def search():
    form = SearchForm()
    if form.validate_on_submit():
        city = form.city.data
        try:
            data = get_weather(city)
        except Exception:
            data = None

        if data:
            weather_data = format_weather(data)

            search_entry = SearchHistory(city_name=city, user_id=session["user_id"])
            try:
                db.session.add(search_entry)
                db.session.commit()
            except Exception:
                db.session.rollback()

            return render_template(
                "search.html",
                form=form,
                weather_data=weather_data,
                searched_city=city,
            )

        flash("City not found", "error")

    return render_template("search.html", form=form)


@app.route("/history")
@login_required
def history():
    searches = (
        SearchHistory.query.filter_by(user_id=session["user_id"])
        .order_by(SearchHistory.searched_at.desc())
        .limit(10)
        .all()
    )
    total_searches = SearchHistory.query.filter_by(user_id=session["user_id"]).count()
    return render_template(
        "history.html",
        searches=searches,
        total_searches=total_searches,
    )


@app.route("/profile")
@login_required
def profile():
    user = db.session.get(User, session["user_id"])
    cities_count = len(user.cities)
    searches_count = SearchHistory.query.filter_by(user_id=user.id).count()

    most_searched_row = (
        db.session.query(SearchHistory.city_name, func.count(SearchHistory.id).label("n"))
        .filter_by(user_id=user.id)
        .group_by(SearchHistory.city_name)
        .order_by(func.count(SearchHistory.id).desc())
        .first()
    )
    most_searched_city = most_searched_row[0] if most_searched_row else None

    return render_template(
        "profile.html",
        user=user,
        cities_count=cities_count,
        searches_count=searches_count,
        most_searched_city=most_searched_city,
    )


@app.route("/save_city", methods=["POST"])
@login_required
def save_city():
    city_name = request.form.get("city_name", "").strip()
    country = request.form.get("country", "").strip() or None
    lat = request.form.get("lat", type=float)
    lon = request.form.get("lon", type=float)

    user = db.session.get(User, session["user_id"])

    existing = City.query.filter_by(user_id=user.id, name=city_name).first()
    if existing:
        flash("City already saved", "warning")
        return redirect(url_for("dashboard"))

    city = City(
        name=city_name,
        country=country,
        lat=lat,
        lon=lon,
        user_id=user.id,
    )

    try:
        db.session.add(city)
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("Error saving the city. Please try again.", "error")
        return redirect(url_for("dashboard"))

    flash("City saved successfully!", "success")
    return redirect(url_for("dashboard"))


@app.route("/delete_city/<int:city_id>", methods=["POST"])
@login_required
def delete_city(city_id):
    city = City.query.get_or_404(city_id)

    if city.user_id != session["user_id"]:
        flash("Operation not allowed", "error")
        return redirect(url_for("dashboard"))

    try:
        db.session.delete(city)
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("Error removing the city. Please try again.", "error")
        return redirect(url_for("dashboard"))

    flash("City removed", "success")
    return redirect(url_for("dashboard"))

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template("500.html"), 500


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
