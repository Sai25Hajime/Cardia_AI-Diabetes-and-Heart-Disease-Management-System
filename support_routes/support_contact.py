from flask import Blueprint, request, session, render_template, redirect, url_for, flash
from support_routes import SMTP  # Importing your SMTP email helper functions

# Create a Blueprint for contact-related routes with the templates folder specified
contact_bp = Blueprint('contact_bp', __name__, template_folder='templates')


@contact_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    """
    Handles the contact form where users can submit complaints.
    On POST, stores form data in session, sends complaint emails,
    flashes a success message, and redirects to the contact page.
    On GET, renders the contact form template.
    """
    if request.method == 'POST':
        # Get form data submitted by the user
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        # Store form data in the session to be accessible elsewhere (e.g., for sending emails)
        session['name'] = name
        session['email'] = email
        session['message'] = message

        # Use the SMTP helper to send complaint emails (to support and user)
        SMTP.send_complaint_mail()

        # Flash a one-time success message to the user (using Flask's flash system)
        flash('Your complaint has been sent successfully!', 'success')

        # Redirect to the same contact page to show the flash message and clear POST data
        return redirect(url_for('contact_bp.contact'))

    # For GET requests, render the contact form template
    return render_template('contact.html')
