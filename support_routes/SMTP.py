import smtplib
import ssl
from email.message import EmailMessage

from time import sleep

from flask import session

# Email credentials for sending from the support account
support = 'cardiasuppportf5@gmail.com'
password = 'ximvgffdzhxxgebd'

# Create a secure SSL context for encrypted communication
context = ssl.create_default_context()

# Initialize SMTP connection to Gmail's SMTP server with TLS
smtp = smtplib.SMTP('smtp.gmail.com', 587)
smtp.starttls(context=context)  # Start TLS encryption


def send_appointment_mail():
    """
    Sends an appointment confirmation email to the user based on
    session details like appointment date/time, doctor, and patient info.
    """

    # Compose the appointment message body using session variables
    appointment_message = (
        f"Greetings from CarDia, {session['first_name']} {session['last_name']}!\n\n"
        f"You made the following appointment through us.\n\n"
        f"Date => {session['appointment_date']}\n"
        f"Time => {session['appointment_time']}\n"
        f"Doctor Name => {session['doctor_name']}\n\n"
        f"Age => {session['age']}\n"
        f"Gender => {session['gender']}\n\n"
        f"Email ID => {session['email']}\n"
        f"Phone Number => {session['phone']}\n\n"
        f"Location => {session['location']}\n"
        f"City => {session['city']}\n"
        f"District => {session['district']}\n\n"
        f"Report Details => \n{session['report_details']}\n\n"
        "Please show this email to the receptionist on the day of appointment for verification.\n\n"
        "Thank you for using us! We hope to serve you again!\n\n"
        "From, CarDia!"
    )

    # Create an EmailMessage object and set headers and content
    appointment_em = EmailMessage()
    appointment_em['From'] = support  # Sender email
    appointment_em['To'] = session['email']  # Recipient email
    appointment_em['Subject'] = f'Appointment Details for {session["appointment_date"]}'
    appointment_em.set_content(appointment_message)

    # Retry sending email until successful to handle transient SMTP errors
    while True:
        try:
            # Login to the SMTP server with the support email and password
            smtp.login(support, password)

            smtp.sendmail(support, session['email'], appointment_em.as_string())
            break  # Exit loop once sent successfully
        
        except:
            sleep(1)  # Wait for 1 second before retrying


def send_complaint_mail():
    """
    Sends two emails when a complaint is submitted:
    1. To support with complaint details
    2. To complainant acknowledging receipt and resolution effort
    """

    # Email body sent to support team with complaint details
    req_body = (
        f"Complainant Name: {session['name']}\n\n"
        f"Complainant Email: {session['email']}\n\n"
        "Complaint:\n"
        f"{session['message']}"
    )

    # Email body sent to complainant acknowledging receipt
    res_body = (
        f"Greetings from CarDia, {session['name']}!\n\n"
        "You made the following complaint through us.\n\n"
        f"Complainant Name: {session['name']}\n"
        f"Complainant Email: {session['email']}\n\n"
        "Complaint:\n"
        f"{session['message']}\n\n"
        "Having received this message, the support team is currently resolving the problem as fast as possible.\n"
        "Please expect the problem to be resolved within a week.\n\n"
        "Thank you for using us! We hope to serve you again!\n\n"
        "From, CarDia!"
    )

    # Compose email to support team
    req_em = EmailMessage()
    req_em['From'] = support
    req_em['To'] = support  # Support receives the complaint email
    req_em['Subject'] = 'Complaint Received'
    req_em.set_content(req_body)

    # Compose acknowledgment email to complainant
    res_em = EmailMessage()
    res_em['From'] = support
    res_em['To'] = session['email']
    res_em['Subject'] = 'Complaint Received'
    res_em.set_content(res_body)

    # Retry sending complaint email to support until successful
    while True:
        try:
            # Login to the SMTP server with the support email and password
            smtp.login(support, password)
            
            smtp.sendmail(support, support, req_em.as_string())
            break
        
        except:
            sleep(1)

    # Retry sending acknowledgment email to complainant until successful
    while True:
        try:
            smtp.sendmail(support, session['email'], res_em.as_string())
            break
        except:
            sleep(1)
