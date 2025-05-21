from flask import Blueprint, request, session, render_template, redirect, url_for, flash
from support_routes import SMTP 

contact_bp = Blueprint('contact_bp', __name__, template_folder='templates')

@contact_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        session['name'] = name
        session['email'] = email
        session['message'] = message

        SMTP.send_complaint_mail()

        flash('Your complaint has been sent successfully!', 'success')
        return redirect(url_for('contact_bp.contact'))

    return render_template('contact.html')
