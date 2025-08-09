from flask import Flask, render_template, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os, base64, uuid
import config

app = Flask(__name__)
app.config.from_object(config)

db = SQLAlchemy(app)

app.config['UPLOAD_FOLDER'] = 'static/images'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ----------------------- DATABASE MODELS -----------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))
    photo_path = db.Column(db.String(200))

class VisitorLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    checkin_time = db.Column(db.DateTime)
    checkout_time = db.Column(db.DateTime, nullable=True)
    feedback = db.Column(db.Text, nullable=True)
    rating = db.Column(db.Float, default=2.5)  # 👈 ADD THIS


# ------------------------ ROUTES ------------------------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        full_name = request.form['full_name']
        phone = request.form['phone']
        username = request.form['username']
        password = request.form['password']
        photo_data = request.form['photo']

        if User.query.filter_by(username=username).first():
            return render_template('signup.html', error="⚠️ Username already exists.")


        if not photo_data or not photo_data.startswith('data:image'):
            return "❌ No photo provided."

        filename = f"{uuid.uuid4().hex}.png"
        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

        try:
            header, encoded = photo_data.split(",", 1)
            image_data = base64.b64decode(encoded)
            with open(photo_path, "wb") as f:
                f.write(image_data)
        except Exception as e:
            return f"Error saving image: {str(e)}"

        new_user = User(
            full_name=full_name,
            phone=phone,
            username=username,
            password=password,
            photo_path=photo_path
        )

        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username, password=password).first()

        if user:
            session['username'] = username
            return redirect(url_for('checkin_checkout'))
        else:
            return "❌ Invalid username or password."

    return render_template('login.html')

@app.route('/checkin_checkout', methods=['GET', 'POST'])
def checkin_checkout():
    username = session.get('username')
    if not username:
        return redirect(url_for('login'))

    latest_log = VisitorLog.query.filter_by(username=username).order_by(VisitorLog.id.desc()).first()
    is_checked_in = latest_log and latest_log.checkout_time is None

    return render_template('checkin_checkout.html', username=username, is_checked_in=is_checked_in)

@app.route('/checkin', methods=['POST'])
def checkin():
    username = session.get('username')
    if username:
        new_log = VisitorLog(username=username, checkin_time=datetime.now())
        db.session.add(new_log)
        db.session.commit()
        return render_template('thankyou.html', message="✅ Checked in successfully! Have a nice stay!")
    return redirect(url_for('login'))

@app.route('/checkout', methods=['POST'])
def checkout():
    username = session.get('username')
    feedback = request.form.get('feedback')
    rating = request.form.get('rating')  # ✅ get the rating submitted

    if username:
        log = VisitorLog.query.filter_by(username=username, checkout_time=None).first()
        if log:
            log.checkout_time = datetime.now()
            log.feedback = feedback
            log.rating = float(rating) if rating else 2.5  # ✅ save rating or use default
            db.session.commit()
            return render_template('thankyou.html', message="✅ Checked out successfully! Please visit again.")
    return redirect(url_for('login'))

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == "admin" and password == "admin":
            return redirect(url_for('admin_dashboard'))
        else:
            return "❌ Invalid admin credentials."

    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    users = User.query.all()
    visitor_logs = VisitorLog.query.order_by(VisitorLog.checkin_time.desc()).all()

    # Calculate average rating
    valid_ratings = [log.rating for log in visitor_logs if log.rating is not None]
    average_rating = sum(valid_ratings) / len(valid_ratings) if valid_ratings else 2.5  # fallback

    return render_template(
        'admin_dashboard.html',
        users=users,
        visitor_logs=visitor_logs,
        average_rating=average_rating  # ✅ This was missing
    )



@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
