from flask import Flask, redirect, render_template, url_for, flash, request
from config import config
from models import db, User, Quote, Music 
from flask_migrate import Migrate
from flask_login import LoginManager, login_required, current_user
from auth import auth, admin_required
import click
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
import os


app = Flask(__name__)
app.config.from_object(config)
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER

db.init_app(app)
migrate = Migrate(app, db)
    
#Admin commands
@click.group("admin")
def admin_group():
    """Admin management commands."""
    pass
@admin_group.command("create-admin")
@click.option("--name", prompt=True, help="Admin name")
@click.option("--email", prompt=True, help="Admin email")
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True, help="Admin password")
@with_appcontext
def create_admin(name, email, password):
    if User.query.filter_by(email=email).first():
        click.echo("Admin with this email already exists.")
        return
    
    hashed_password = generate_password_hash(password)
    admin = User(name=name, email=email, password_hash=hashed_password, is_admin=True)
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Admin {name} <{email}> created successfully.")

@admin_group.command("list-admins")
@with_appcontext
def list_admins():
    admins = User.query.filter_by(is_admin=True).all()
    if not admins:
        click.echo("No admins found.")
        return
    
    click.echo("Admins:")
    for admin in admins:
        click.echo(f"- {admin.name} <{admin.email}>")

@admin_group.command("delete-admin")
@click.option("--email", prompt=True, help="Admin email to delete")
@with_appcontext
def delete_admin(email):
    admin = User.query.filter_by(email=email, is_admin=True).first()
    if not admin:
        click.echo("Admin with this email does not exist.")
        return
    
    db.session.delete(admin)
    db.session.commit()
    click.echo(f"Admin with email {email} deleted successfully.")

def init_app(app):
    app.cli.add_command(admin_group)

init_app(app)

#Homepage
@app.route("/")
def homepage():
    quotes = Quote.query.all()

    quote_list = [q.text for q in quotes]

    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    return render_template("home.html", quotes=quote_list)

#Login Manager
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Register auth 
app.register_blueprint(auth, url_prefix='/auth')

# Dashboard 
@app.route('/dashboard')
@login_required
def dashboard():
    featured = Music.query.filter_by(featured=True).first()
    return render_template(
        'user/dashboard.html',
        user=current_user.name, 
        featured=featured)

# User music page
@app.route('/user/music')
@login_required
def music():
    music = Music.query.order_by(Music.position.asc()).all()
    return render_template(
        'user/music.html',
        user=current_user.name,
        music=music
    )


#Admin Dashboard
@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    return render_template("admin/admin_dashboard.html")

#Admin Music
@app.route("/admin/music", methods=["GET", "POST"])
@login_required
@admin_required
def admin_music():

    if request.method == "POST":
        title = request.form.get("title")
        artist_name = request.form.get("artist_name")
        platform = request.form.get("platform")
        embed_url = request.form.get("embed_url")
        type = request.form.get("type")
        file = request.files.get("cover_image_url")
        last = Music.query.order_by(Music.position.desc()).first()
        next_position = (last.position + 1) if last else 0
        featured = True if request.form.get("featured") else False

        filename = None

        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            music.cover_image_url = filename

        if "embed" not in embed_url:
            flash("Please use a valid embed link")
            return redirect(url_for("admin_music"))
        
        if featured:
            Music.query.update({Music.featured: False})
            db.session.commit()
        
        new_music = Music(
            title=title,
            artist_name=artist_name,
            platform=platform,
            embed_url=embed_url,
            type=type,
            cover_image_url=filename,
            position=next_position,
            featured=featured
        )

        db.session.add(new_music)
        db.session.commit()

        flash("Music added successfully!")
        return redirect(url_for("admin_music"))
    
    

    music_list = Music.query.order_by(Music.created_at.desc()).all()
    return render_template("admin/music.html", music=music_list)

@app.route("/admin/music/feature/<int:id>", methods=["POST"])
@login_required
@admin_required
def feature_music(id):
    # clear all other featured tracks
    Music.query.update({Music.featured: False})
    db.session.commit()

    # set this one as featured
    music = Music.query.get_or_404(id)
    music.featured = True
    db.session.commit()

    flash(f"{music.title} is now the featured track!")
    return redirect(url_for("admin_music"))


@app.route("/admin/music/edit/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_music(id):
    music = Music.query.get_or_404(id)
    if request.method == "POST":
        music.title = request.form.get("title")
        music.artist_name = request.form.get("artist_name")
        music.platform = request.form.get("platform")
        music.type = request.form.get("type")
        music.embed_url = request.form.get("embed_url")
        music.featured = True if request.form.get("featured") else False
        
        if music.featured:
            Music.query.update({Music.featured: False})
            db.session.commit()
            music.featured = True

        db.session.commit()
        flash("Music updated successfully!")
        return redirect(url_for("admin_music"))
    return render_template("admin/edit_music.html", music=music)

@app.route("/admin/music/delete/<int:id>")
@login_required
@admin_required
def delete_music(id):
    music = Music.query.get_or_404(id)
    db.session.delete(music)
    db.session.commit()
    flash("Music deleted successfully!")
    return redirect(url_for("admin_music"))

@app.route("/admin/music/reorder", methods=["POST"])
@login_required
@admin_required
def reorder_music():
    data = request.get_json()

    for item in data:
        music = Music.query.get(int(item["id"]))
        if music:
            music.position = item["position"]

    db.session.commit()
    return {"status": "success"}

#Admin Quotes
@app.route("/admin/quotes")
@login_required
@admin_required
def admin_quotes():
    return render_template("admin/quotes.html")

#Admin Merch
@app.route("/admin/merch")
@login_required
@admin_required
def admin_merch():
    return render_template("admin/merch.html")

#Admin Events
@app.route("/admin/events")
@login_required
@admin_required
def admin_events():
    return render_template("admin/events.html")


if __name__ == "__main__":
    app.run(debug=True)