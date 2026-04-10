from flask import Blueprint, render_template, redirect, url_for, flash, request
from models import db, User
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
import re
from functools import wraps

auth = Blueprint('auth', __name__)


# --- Admin decorator---
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required')
            return redirect(url_for('homepage'))
        return f(*args, **kwargs)
    return decorated_function

#Signup
@auth.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':

        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not name or not email or not password or not confirm_password:
            flash('All fields are required', 'error')
            return render_template('signup.html')

        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('signup.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('signup.html')   

        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]+$'
        if not re.match(pattern, password): 
            flash('Password must contain at least one uppercase letter, one lowercase letter, one number, and one special character', 'error')
            return render_template('signup.html')

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email address already exists', 'error')
            return render_template('signup.html')
        
        hashed_password = generate_password_hash(password)

        new_user = User(name=name, 
                        email=email, 
                        password_hash=hashed_password)
        
        db.session.add(new_user)
        db.session.commit()

        
        return render_template('login.html')

    return render_template('signup.html')

#Login
@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if not user:
            flash('No such user exists. Please sign up first.', 'error')
            return render_template("login.html")
        
        if not user or not check_password_hash(user.password_hash, password):
            flash('Invalid email or password', 'error')
            return render_template("login.html")
        login_user(user)
        

        if user.is_admin:
            return redirect(url_for("admin_dashboard"))
        else:
            return redirect(url_for("dashboard"))

    return render_template("login.html")

#logout
@auth.route('/logout')
@login_required
def logout():
    
    logout_user()
    return redirect(url_for('homepage'))