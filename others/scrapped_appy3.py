# Route for patient registration page
@appy3.route("/patient_registration")
def patient_registration():
    return render_template("patient_registration.html")


@appy3.route("/register_patient", methods=["POST"])
def register_patient():
    try:
        # Handle patient-specific form data
        first_name = request.form["first-name"]
        last_name = request.form["last-name"]
        email = request.form["email"]
        phone = request.form["phone"]
        dob = request.form["dob"]
        username = request.form["username"]
        password = request.form["password"]
        gender = request.form["gender"]
        location = request.form["location"]
        city = request.form["city"]
        pincode = request.form["pincode"]
        
        # Hash the password before storing
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        
        # Add logic to save this data to the database
        with connect.cursor() as cursor:
            cursor.execute('''
                INSERT INTO Patient 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                first_name, last_name, email, str(phone), dob, city, pincode, username, hashed_password)
            cursor.commit()

        return render_template("success.html", message="Patient Registration Successful", login_url="/patient_login")
    except KeyError as e:
        return f"Missing field in form: {e}"

    return render_template("patient_registration.html")

# Route for handling login data (POST request)
@appy3.route('/login_patient', methods=['POST'])
def login_patient():
    username = request.form['username']
    password = request.form['password']

    with connect.cursor() as cursor:
        # Check login credentials for Patient
        cursor.execute("SELECT Password FROM Patient WHERE Username = ?", username)
        row = cursor.fetchone()

    if row and check_password_hash(row[0], password):
        # Login successful
        session['username'] = username
        session['role'] = 'patient'  # Store the role in the session
        return redirect(url_for('doctor_dashboard'))
    else:
        return 'Invalid email or password!'

@appy3.route('/patient_dashboard')
def patient_dashboard():
    if 'username' in session and session.get('role') == 'patient':
        return render_template('patient_dashboard.html', username=session['username'])
    return redirect(url_for('patient_login'))

@appy3.route('/info')
def info():
    if 'username' in session:
        return render_template('info.html')
    return redirect(url_for('login'))


@appy3.route('/about')
def about():
    return render_template('about.html')

# New route for Terms and Conditions
@appy3.route("/terms")
def terms():
    return render_template("terms.html")
