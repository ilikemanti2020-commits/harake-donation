import os
from flask import Flask, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db, login_manager

# Import models
from models import User, Donation, Temple

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'dev-secret-key-harake'  # Change for production
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///harake.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'login'

    with app.app_context():
        db.create_all()

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Routes
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            user = User.query.filter_by(email=email).first()
            
            if user and check_password_hash(user.password_hash, password):
                login_user(user)
                return redirect(url_for('temples')) # Redirect to Temples search
            else:
                flash('Please check your login details and try again.')
        return render_template('login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            username = request.form.get('name')
            email = request.form.get('email')
            password = request.form.get('password')

            user = User.query.filter_by(email=email).first()
            if user:
                flash('Email address already exists')
                return redirect(url_for('register'))

            new_user = User(username=username, email=email, password_hash=generate_password_hash(password, method='pbkdf2:sha256'))
            db.session.add(new_user)
            db.session.commit()

            return redirect(url_for('login'))
        return render_template('register.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('index'))

    @app.route('/temples')
    @login_required
    def temples():
        query = request.args.get('q')
        if query:
            temples_list = Temple.query.filter(Temple.name.ilike(f'%{query}%') | Temple.location.ilike(f'%{query}%')).all()
        else:
            temples_list = Temple.query.all()
        return render_template('temples.html', temples=temples_list)

    @app.route('/donate', methods=['GET', 'POST'])
    @login_required
    def donate():
        temple_id = request.args.get('temple_id')
        temple = None
        if temple_id:
            temple = db.session.get(Temple, int(temple_id))

        if request.method == 'POST':
            flower_type = request.form.get('flower')
            quantity = int(request.form.get('donation_quantity'))
            donation_date = request.form.get('date')
            frequency = request.form.get('frequency')
            
            # Simple pricing logic (₹)
            prices = {'Lotus': 50, 'Jasmine': 20, 'Rose': 30}
            price_per_unit = prices.get(flower_type, 50)
            total_amount = price_per_unit * quantity

            temple_name = None
            if temple_id:
                t = db.session.get(Temple, int(temple_id))
                if t:
                    temple_name = t.name

            # Render payment page with details
            return render_template('payment.html', flower=flower_type, qty=quantity, amount=total_amount, temple_id=temple_id, date=donation_date, frequency=frequency, temple_name=temple_name)
        
        return render_template('donate.html', temple=temple)

    @app.route('/payment', methods=['POST'])
    @login_required
    def payment():
        # Mock payment processing
        flower_type = request.form.get('flower')
        quantity = int(request.form.get('quantity'))
        amount = float(request.form.get('amount'))
        temple_id_str = request.form.get('temple_id')
        donation_date = request.form.get('date')
        frequency = request.form.get('frequency')
        
        temple_id = int(temple_id_str) if temple_id_str and temple_id_str != 'None' else None

        new_donation = Donation(
            user_id=current_user.id,
            flower_type=flower_type,
            quantity=quantity,
            amount=amount,
            temple_id=temple_id,
            donation_date=donation_date,
            frequency=frequency
        )
        db.session.add(new_donation)
        db.session.commit()

        temple_name = None
        if temple_id:
            t = db.session.get(Temple, temple_id)
            if t:
                temple_name = t.name

        return render_template('confirmation.html', temple_name=temple_name, frequency=frequency)

    @app.route('/history')
    @login_required
    def history():
        # Fetch donations with temple details
        # Using a join to get temple name efficiently
        results = db.session.query(Donation, Temple).outerjoin(Temple, Donation.temple_id == Temple.id).filter(Donation.user_id == current_user.id).order_by(Donation.timestamp.desc()).all()
        return render_template('history.html', donations=results)

    @app.route('/profile', methods=['GET', 'POST'])
    @login_required
    def profile():
        if request.method == 'POST':
            current_password = request.form.get('current_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')

            if not check_password_hash(current_user.password_hash, current_password):
                flash('Incorrect current password.')
                return redirect(url_for('profile'))
            
            if new_password != confirm_password:
                flash('New passwords do not match.')
                return redirect(url_for('profile'))
            
            # Update password
            current_user.password_hash = generate_password_hash(new_password, method='pbkdf2:sha256')
            db.session.commit()
            flash('Your password has been updated successfully.')
            return redirect(url_for('profile'))

        return render_template('profile.html')

    @app.route('/confirmation')
    @login_required
    def confirmation():
        # Fallback route if accessed directly, though typical flow is via POST return
        return render_template('confirmation.html')

    return app

if __name__ == '__main__':
    app = create_app()
    
    # Check for trusted certificates
    cert_file = os.environ.get('SSL_CERT_PATH', 'harake.hulmane.com.pem')
    key_file = os.environ.get('SSL_KEY_PATH', 'harake.hulmane.com-key.pem')
    
    if os.path.exists(cert_file) and os.path.exists(key_file):
        print(f"Using trusted certificates: {cert_file}, {key_file}")
        ssl_context = (cert_file, key_file)
    else:
        print(f"No custom certificates found at {cert_file}. Using adhoc (self-signed) certificate.")
        ssl_context = 'adhoc'

    app.run(debug=True, host='0.0.0.0', port=443, ssl_context=ssl_context)
