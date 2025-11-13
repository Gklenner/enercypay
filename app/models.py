from app import db, login
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

@login.user_loader
def load_user(id):
    return User.query.get(int(id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    user_type = db.Column(db.String(10)) # 'producer' or 'consumer'
    energy_balance = db.Column(db.Float, default=0.0)
    cashback = db.Column(db.Float, default=0.0)
    points = db.Column(db.Integer, default=0)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

class EnergyOffer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    producer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    amount_kwh = db.Column(db.Float)
    price_per_kwh = db.Column(db.Float)
    status = db.Column(db.String(10), default='available') # 'available', 'sold'

    def __repr__(self):
        return f'<EnergyOffer {self.id}>'

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    offer_id = db.Column(db.Integer, db.ForeignKey('energy_offer.id'))
    consumer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    amount_kwh = db.Column(db.Float)
    total_price = db.Column(db.Float)

    def __repr__(self):
        return f'<Transaction {self.id}>'
