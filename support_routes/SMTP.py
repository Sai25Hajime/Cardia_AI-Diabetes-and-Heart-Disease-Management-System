import smtplib
import ssl
from email.message import EmailMessage

from time import sleep

from flask import session

support = 'cardiasuppportf5@gmail.com'
password = 'ximvgffdzhxxgebd'

context = ssl.create_default_context()
smtp = smtplib.SMTP('smtp.gmail.com', 587)
smtp.starttls(context=context)

smtp.login(support, password)

def send_appointment_mail():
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

    appointment_em = EmailMessage()
    appointment_em['From'] = support
    appointment_em['To'] = session['email']
    appointment_em['Subject'] = f'Appointment Details for {session["appointment_date"]}'
    appointment_em.set_content(appointment_message)

    while True:
        try:
            smtp.sendmail(support, session['email'], appointment_em.as_string())
            break

        except:
            sleep(1)
            continue

def send_complaint_mail():
    req_body = (
        f"Complainant Name: {session['name']}\n\n"
        f"Complainant Email: {session['email']}\n\n"
        "Complaint:\n"
        f"{session['message']}"
    )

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

    req_em = EmailMessage()
    req_em['From'] = support
    req_em['To'] = support
    req_em['Subject'] = 'Complaint Received'
    req_em.set_content(req_body)

    res_em = EmailMessage()
    res_em['From'] = support
    res_em['To'] = session['email']
    res_em['Subject'] = 'Complaint Received'
    res_em.set_content(res_body)


    while True:
        try:
            smtp.sendmail(support, support, req_em.as_string())
            break

        except:
            sleep(1)
            continue

    while True:
        try:
            smtp.sendmail(support, session['email'], res_em.as_string())
            break

        except:
            sleep(1)
            continue
