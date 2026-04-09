from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from flask_login import UserMixin

db = SQLAlchemy()

# User model
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255))
    is_admin = db.Column(db.Boolean, default=False)
    is_premium = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    settings = db.relationship('UserSettings', backref='user', uselist=False)
    orders = db.relationship('Order', backref='user')
    cart = db.relationship('Cart', backref='user', uselist=False)


class UserSettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    theme = db.Column(db.String(20), default="dark")
    newsletter_subscribed = db.Column(db.Boolean, default=True)

#Music model
class Music(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    artist_name = db.Column(db.String(120))
    platform = db.Column(db.String(50))  # e.g., Spotify, Apple Music
    cover_image_url = db.Column(db.String(255))
    embed_url = db.Column(db.String(255))
    type = db.Column(db.String(50))  # single/album
    release_date = db.Column(db.DateTime)
    position = db.Column(db.Integer, default=0)  # For custom ordering
    featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Album(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    cover_image_url = db.Column(db.String(255))
    release_date = db.Column(db.DateTime)


class AlbumTrack(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    album_id = db.Column(db.Integer, db.ForeignKey('album.id'))
    music_id = db.Column(db.Integer, db.ForeignKey('music.id'))

# Video model
class Video(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    embed_url = db.Column(db.String(255))
    category = db.Column(db.String(50))  # lifestyle/music
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))  

#Events model
class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    event_date = db.Column(db.DateTime)
    ticket_url = db.Column(db.String(255))
    image_url = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
          
#Quotes model
class Quote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text)
    author = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

#Store models
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    description = db.Column(db.Text)
    price = db.Column(db.Float)
    image_url = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc)    )

    items = db.relationship('CartItem', backref='cart')

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cart_id = db.Column(db.Integer, db.ForeignKey('cart.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    quantity = db.Column(db.Integer, default=1)

    product = db.relationship('Product')

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    total_amount = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    items = db.relationship('OrderItem', backref='order')
    payment = db.relationship('Payment', backref='order', uselist=False)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    quantity = db.Column(db.Integer, default=1)
    price_at_purchase = db.Column(db.Float)

#Payment model           
class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    amount = db.Column(db.Float)
    currency = db.Column(db.String(10), default="USD")
    payment_method = db.Column(db.String(50))  # e.g., credit_card, paypal
    payment_method_id = db.Column(db.String(255))  # e.g., Stripe PaymentIntent ID or PayPal transaction ID
    payment_status = db.Column(db.String(20))  # e.g., pending, completed
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
#Bookings model
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    email = db.Column(db.String(120))
    event_type = db.Column(db.String(120))  # e.g., meet_and_greet, private_concert
    location = db.Column(db.String(200))
    event_date = db.Column(db.DateTime)
    budget = db.Column(db.Float)
    message = db.Column(db.Text)
    status = db.Column(db.String(50), default="pending")  # pending, confirmed, rejected
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

#Newsletter model
class NewsletterSubscriber(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    subscribed_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
#QR code model
class QRCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50))  # e.g., music, event, product
    reference_id = db.Column(db.Text)
    qr_image_url = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

#Admin logs model
class AdminLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(200))
    target_type = db.Column(db.String(50))  # e.g., user, product, event
    target_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

