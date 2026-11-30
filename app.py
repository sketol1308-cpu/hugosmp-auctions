import os
from decimal import Decimal, InvalidOperation
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-this-before-deploying")


database_url = os.environ.get("DATABASE_URL", "sqlite:///auction.db")

if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://", "postgresql://", 1
    )

if database_url.startswith("postgresql+psycopg://"):
    database_url = database_url.replace(
        "postgresql+psycopg://",
        "postgresql+psycopg2://",
        1
    )
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace(
        "postgresql://",
        "postgresql+psycopg2://",
        1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("COOKIE_SECURE", "false").lower() == "true"


db = SQLAlchemy(app)
csrf = CSRFProtect(app)


class AuctionSubmission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), nullable=False)
    item = db.Column(db.String(120), nullable=False)
    starting_price = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    created_at = db.Column(db.DateTime, server_default=db.func.now())


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Please log in to access the admin dashboard.", "error")
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        item = request.form.get("item", "").strip()
        raw_price = request.form.get("starting_price", "").strip().replace(",", ".")

        if not username or not item or not raw_price:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("home"))

        if len(username) > 32 or len(item) > 120:
            flash("Your username or item description is too long.", "error")
            return redirect(url_for("home"))

        try:
            price = Decimal(raw_price)
            if not price.is_finite() or price <= 0 or price > Decimal("9999999999.99"):
                raise InvalidOperation
            price = price.quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError):
            flash("Enter a valid starting price greater than 0.", "error")
            return redirect(url_for("home"))

        db.session.add(AuctionSubmission(
            username=username, item=item, starting_price=price
        ))
        db.session.commit()
        flash("Your auction request was submitted! Thanks.", "success")
        return redirect(url_for("home"))

    return render_template("index.html")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("is_admin"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        configured_password = os.environ.get("ADMIN_PASSWORD", "")
        entered_password = request.form.get("password", "")
        if not configured_password:
            flash("The site owner has not configured ADMIN_PASSWORD yet.", "error")
        elif check_password_hash(generate_password_hash(configured_password), entered_password):
            session.clear()
            session["is_admin"] = True
            flash("You are logged in.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Incorrect password.", "error")

    return render_template("login.html")


@app.route("/admin")
@admin_required
def dashboard():
    submissions = AuctionSubmission.query.order_by(AuctionSubmission.created_at.desc()).all()
    return render_template("dashboard.html", submissions=submissions)


@app.route("/admin/<int:submission_id>/status", methods=["POST"])
@admin_required
def update_status(submission_id):
    submission = db.get_or_404(AuctionSubmission, submission_id)
    submission.status = "Approved" if submission.status != "Approved" else "Pending"
    db.session.commit()
    flash(f"Submission #{submission.id} is now {submission.status.lower()}.", "success")
    return redirect(url_for("dashboard"))


@app.route("/admin/<int:submission_id>/delete", methods=["POST"])
@admin_required
def delete_submission(submission_id):
    submission = db.get_or_404(AuctionSubmission, submission_id)
    db.session.delete(submission)
    db.session.commit()
    flash("Submission deleted.", "success")
    return redirect(url_for("dashboard"))


@app.route("/admin/logout", methods=["POST"])
@admin_required
def admin_logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true",
            host="127.0.0.1", port=int(os.environ.get("PORT", 5000)))
