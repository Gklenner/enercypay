from flask import render_template, flash, redirect, url_for, request
from app import app, db
from app.forms import LoginForm, RegistrationForm, EnergyOfferForm
from flask_login import current_user, login_user, logout_user, login_required
from app.models import User, EnergyOffer, Transaction

@app.route('/')
@app.route('/index')
@login_required
def index():
    return render_template('index.html', title='Home')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password')
            return redirect(url_for('login'))
        login_user(user, remember=form.remember_me.data)
        return redirect(url_for('index'))
    return render_template('login.html', title='Sign In', form=form)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, user_type=form.user_type.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)

@app.route('/create_offer', methods=['GET', 'POST'])
@login_required
def create_offer():
    if current_user.user_type != 'producer':
        flash('Only producers can create offers.')
        return redirect(url_for('index'))
    form = EnergyOfferForm()
    if form.validate_on_submit():
        offer = EnergyOffer(producer_id=current_user.id, amount_kwh=form.amount_kwh.data, price_per_kwh=form.price_per_kwh.data)
        db.session.add(offer)
        db.session.commit()
        flash('Your energy offer has been created!')
        return redirect(url_for('index'))
    return render_template('create_offer.html', title='Create Offer', form=form)

@app.route('/marketplace')
@login_required
def marketplace():
    offers = db.session.query(EnergyOffer, User).join(User, EnergyOffer.producer_id == User.id).filter(EnergyOffer.status == 'available').all()
    return render_template('marketplace.html', title='Marketplace', offers=offers)

@app.route('/buy_offer/<int:offer_id>', methods=['POST'])
@login_required
def buy_offer(offer_id):
    offer = EnergyOffer.query.get_or_404(offer_id)
    if offer.status == 'sold':
        flash('This offer is no longer available.')
        return redirect(url_for('marketplace'))

    # In a real app, you'd handle partial buys, but for now, we'll keep it simple
    transaction = Transaction(
        offer_id=offer.id,
        consumer_id=current_user.id,
        amount_kwh=offer.amount_kwh,
        total_price=offer.amount_kwh * offer.price_per_kwh
    )

    # Update balances and statuses
    consumer = User.query.get(current_user.id)
    producer = User.query.get(offer.producer_id)

    consumer.energy_balance += offer.amount_kwh
    consumer.cashback += transaction.total_price * 0.05 # 5% cashback
    consumer.points += int(transaction.total_price) # 1 point per dollar

    offer.status = 'sold'

    db.session.add(transaction)
    db.session.commit()

    flash('You have successfully purchased energy!')
    return redirect(url_for('marketplace'))

@app.route('/wallet')
@login_required
def wallet():
    return render_template('wallet.html', title='My Wallet')

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.user_type != 'producer':
        flash('Only producers can access the dashboard.')
        return redirect(url_for('index'))

    offers = EnergyOffer.query.filter_by(producer_id=current_user.id).all()

    total_earnings = 0
    sold_offers = EnergyOffer.query.filter_by(producer_id=current_user.id, status='sold').all()
    for offer in sold_offers:
        total_earnings += offer.amount_kwh * offer.price_per_kwh

    return render_template('dashboard.html', title='Dashboard', offers=offers, total_earnings=total_earnings)
