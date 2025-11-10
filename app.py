from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_bcrypt import Bcrypt
import oracledb
import datetime

app = Flask(__name__)
app.secret_key = 'ambapambajamba_1234567890'
bcrypt = Bcrypt(app)

# Oracle Database configuration
oracledb.init_oracle_client(lib_dir=r"C:\Users\oorji\Downloads\instantclient-basic-windows.x64-23.7.0.25.01\instantclient_23_7")
username = 'OORJA'
password = 'OORJA'
dsn = 'localhost/XE'

def get_db_connection():
    return oracledb.connect(user=username, password=password, dsn=dsn)

def check_user_role():
    if 'user_id' not in session:
        return None
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing check_user_role query...")  # Debug
        cursor.execute("SELECT role FROM users WHERE user_id = :1", [session['user_id']])
        role = cursor.fetchone()
        return role[0] if role else None
    except oracledb.DatabaseError as e:
        print(f"Error in check_user_role: {str(e)}")  # Debug
        raise e
    finally:
        cursor.close()
        connection.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            print("Executing login query...")  # Debug
            cursor.execute("SELECT user_id, password, role, customer_id FROM users WHERE username = :1", [username])
            user = cursor.fetchone()
            if user and user[1] == password:
                session['user_id'] = user[0]
                session['customer_id'] = user[3]
                print(f"Login - User ID: {user[0]}, Customer ID: {user[3]}")  # Debug
                if user[2] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                else:
                    return redirect(url_for('user_dashboard'))
            else:
                flash('Invalid username or password', 'danger')
                return render_template('login.html')
        except oracledb.DatabaseError as e:
            flash(f'Login error: {str(e)}', 'danger')
            return render_template('login.html')
        finally:
            cursor.close()
            connection.close()
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('customer_id', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/admin')
def admin_dashboard():
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing customer count query...")  # Debug
        cursor.execute("SELECT COUNT(*) FROM customer")
        customer_count = cursor.fetchone()[0]
        
        print("Executing active customer count query...")  # Debug
        cursor.execute("SELECT COUNT(*) FROM water_connection WHERE connection_status = 'Active'")
        active_customer_count = cursor.fetchone()[0]
        
        print("Executing pending requests query...")  # Debug
        cursor.execute("SELECT COUNT(*) FROM connection_request WHERE request_status = 'Pending'")
        pending_requests = cursor.fetchone()[0]
        
        print("Executing pending bills query...")  # Debug
        cursor.execute("SELECT COUNT(*) FROM billing WHERE billing_status = 'Pending'")
        pending_bills = cursor.fetchone()[0]
        
        return render_template('admin_dashboard.html', customer_count=customer_count, active_customer_count=active_customer_count, pending_requests=pending_requests, pending_bills=pending_bills)
    except oracledb.DatabaseError as e:
        flash(f'Database error in admin dashboard: {str(e)}', 'danger')
        return redirect(url_for('login'))
    finally:
        cursor.close()
        connection.close()

@app.route('/admin/customers')
def admin_customers():
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    search_query = request.args.get('search', '')
    status = request.args.get('status', 'all')  # Default to 'all'
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        if search_query:
            query = """
            SELECT c.customer_id, c.first_name, c.last_name, c.street, c.city, c.pincode, c.contact_no, c.email
            FROM customer c
            {}
            WHERE (LOWER(c.first_name) LIKE LOWER(:1) OR LOWER(c.last_name) LIKE LOWER(:1) OR LOWER(c.city) LIKE LOWER(:1))
            """
            if status == 'active':
                query = query.format("""
                JOIN water_connection wc ON c.customer_id = wc.customer_id
                WHERE wc.connection_status = 'Active'
                """)
            else:
                query = query.format("")
            print(f"Executing customer search query: {query}")  # Debug
            cursor.execute(query, ['%' + search_query + '%'])
        else:
            query = """
            SELECT c.customer_id, c.first_name, c.last_name, c.street, c.city, c.pincode, c.contact_no, c.email
            FROM customer c
            {}
            """
            if status == 'active':
                query = query.format("""
                JOIN water_connection wc ON c.customer_id = wc.customer_id
                WHERE wc.connection_status = 'Active'
                """)
            else:
                query = query.format("")
            print(f"Executing customer query: {query}")  # Debug
            cursor.execute(query)
        customers = cursor.fetchall()
        customers = [dict(zip(['customer_id', 'first_name', 'last_name', 'street', 'city', 'pincode', 'contact_no', 'email'], customer)) for customer in customers]
        return render_template('admin_customers.html', customers=customers, search_query=search_query)
    except oracledb.DatabaseError as e:
        flash(f'Database error in admin customers: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))
    finally:
        cursor.close()
        connection.close()

@app.route('/admin/customer/<customer_id>')
def admin_view_customer(customer_id):
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing customer detail query...")  # Debug
        cursor.execute("""
            SELECT customer_id, first_name, last_name, street, city, pincode, contact_no, email
            FROM customer
            WHERE customer_id = :1
        """, [customer_id])
        customer = cursor.fetchone()
        if not customer:
            flash('Customer not found', 'danger')
            return redirect(url_for('admin_customers'))
        customer = dict(zip(['customer_id', 'first_name', 'last_name', 'street', 'city', 'pincode', 'contact_no', 'email'], customer))
        return render_template('admin_customer_detail.html', customer=customer)
    except oracledb.DatabaseError as e:
        flash(f'Database error in admin view customer: {str(e)}', 'danger')
        return redirect(url_for('admin_customers'))
    finally:
        cursor.close()
        connection.close()

@app.route('/admin/customer/<customer_id>/delete', methods=['POST'])
def admin_delete_customer(customer_id):
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing customer delete query...")  # Debug
        cursor.execute("DELETE FROM customer WHERE customer_id = :1", [customer_id])
        connection.commit()
        flash('Customer deleted successfully', 'success')
    except oracledb.Error as e:
        connection.rollback()
        flash(f'Error deleting customer: {str(e)}', 'danger')
    finally:
        cursor.close()
        connection.close()
    return redirect(url_for('admin_customers'))

@app.route('/admin/requests')
def admin_requests():
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing admin requests query...")  # Debug
        cursor.execute("""
            SELECT cr.request_id, c.first_name || ' ' || c.last_name AS customer_name, cr.request_date, cr.request_type, cr.request_status
            FROM connection_request cr
            JOIN customer c ON cr.customer_id = c.customer_id
        """)
        requests = cursor.fetchall()
        requests = [dict(zip(['request_id', 'customer_name', 'request_date', 'request_type', 'request_status'], req)) for req in requests]
        return render_template('admin_requests.html', requests=requests)
    except oracledb.DatabaseError as e:
        flash(f'Database error in admin requests: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))
    finally:
        cursor.close()
        connection.close()

@app.route('/admin/billing')
def admin_billing():
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing admin billing query...")  # Debug
        cursor.execute("""
            SELECT bill_id, connection_id, meter_id, bill_date, consumption, amount, due_date, billing_status
            FROM billing
        """)
        bills = cursor.fetchall()
        bills = [dict(zip(['bill_id', 'connection_id', 'meter_id', 'bill_date', 'consumption', 'amount', 'due_date', 'billing_status'], bill)) for bill in bills]
        print(f"Bills fetched: {bills}")  # Debug
        return render_template('admin_billing.html', bills=bills)
    except oracledb.DatabaseError as e:
        flash(f'Database error in admin billing: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))
    finally:
        cursor.close()
        connection.close()

@app.route('/admin/payments')
def admin_payments():
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing admin payments query...")  # Debug
        cursor.execute("""
            SELECT p.payment_id, c.first_name || ' ' || c.last_name AS customer_name, p.bill_id, b.amount,
                   p.payment_date, p.payment_mode
            FROM payment p
            JOIN billing b ON p.bill_id = b.bill_id
            JOIN water_connection wc ON b.connection_id = wc.connection_id
            JOIN customer c ON wc.customer_id = c.customer_id
        """)
        payments = cursor.fetchall()
        payments = [dict(zip(['payment_id', 'customer_name', 'bill_id', 'amount', 'payment_date', 'payment_mode'], payment)) for payment in payments]
        return render_template('admin_payments.html', payments=payments)
    except oracledb.DatabaseError as e:
        flash(f'Database error in admin payments: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))
    finally:
        cursor.close()
        connection.close()

@app.route('/admin/distribution_units')
def admin_distribution_units():
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing distribution units query...")  # Debug
        cursor.execute("""
            SELECT du.unit_id, du.location, du.coverage_area, ws.source_name
            FROM distribution_unit du
            JOIN water_source ws ON du.source_id = ws.source_id
        """)
        units = cursor.fetchall()
        units = [dict(zip(['unit_id', 'location', 'coverage_area', 'source_name'], unit)) for unit in units]
        return render_template('admin_distribution_units.html', units=units)
    except oracledb.DatabaseError as e:
        flash(f'Database error in distribution units: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))
    finally:
        cursor.close()
        connection.close()

@app.route('/admin/water_sources')
def admin_water_sources():
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing water sources query...")  # Debug
        cursor.execute("SELECT source_id, source_name, capacity, city, zone FROM water_source")
        sources = cursor.fetchall()
        sources = [dict(zip(['source_id', 'source_name', 'capacity', 'city', 'zone'], source)) for source in sources]
        return render_template('admin_water_sources.html', sources=sources)
    except oracledb.DatabaseError as e:
        flash(f'Database error in water sources: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))
    finally:
        cursor.close()
        connection.close()

@app.route('/admin/add_user', methods=['GET', 'POST'])
def admin_add_user():
    if check_user_role() != 'admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Extract form data
        username = request.form['username']
        password = request.form['password']  # Store as plaintext
        role = request.form['role']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        street = request.form['street']
        city = request.form['city']
        pincode = request.form['pincode']
        contact_no = request.form['contact_no']
        email = request.form['email']

        # Generate a unique customer_id and user_id
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            print("Executing customer count query for customer_id...")  # Debug
            cursor.execute("SELECT 'C' || TO_CHAR(COUNT(*) + 1) FROM customer")
            customer_id = cursor.fetchone()[0]

            print("Executing customer insert query...")  # Debug
            cursor.execute("""
                INSERT INTO customer (customer_id, first_name, last_name, street, city, pincode, contact_no, email)
                VALUES (:1, :2, :3, :4, :5, :6, :7, :8)
            """, [customer_id, first_name, last_name, street, city, pincode, contact_no, email])

            print("Executing user count query for user_id...")  # Debug
            cursor.execute("SELECT 'U' || TO_CHAR(COUNT(*) + 1) FROM users")
            user_id = cursor.fetchone()[0]

            print("Executing user insert query...")  # Debug
            cursor.execute("""
                INSERT INTO users (user_id, username, password, role, customer_id)
                VALUES (:1, :2, :3, :4, :5)
            """, [user_id, username, password, role, customer_id])

            connection.commit()
            flash('User added successfully', 'success')
            return redirect(url_for('admin_dashboard'))
        except oracledb.Error as e:
            connection.rollback()
            flash(f'Error adding user: {str(e)}', 'danger')
        finally:
            cursor.close()
            connection.close()

    return render_template('admin_add_user.html')

@app.route('/user')
def user_dashboard():
    if check_user_role() != 'user':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    return render_template('user_dashboard.html')

@app.route('/user/profile')
def user_profile():
    if check_user_role() != 'user':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    customer_id = session.get('customer_id')
    print(f"Customer ID from session: {customer_id}")  # Debug
    if not customer_id:
        flash('No customer ID found in session', 'danger')
        return redirect(url_for('user_dashboard'))
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing customer query...")  # Debug
        cursor.execute(
            "SELECT first_name, last_name, street, city, pincode, contact_no, email FROM customer WHERE customer_id = :1",
            [customer_id]
        )
        customer = cursor.fetchone()
        print(f"Customer fetched: {customer}")  # Debug
        if not customer:
            flash('Customer not found', 'danger')
            cursor.close()
            connection.close()
            return redirect(url_for('user_dashboard'))
        customer = dict(zip(['first_name', 'last_name', 'street', 'city', 'pincode', 'contact_no', 'email'], customer))
        
        print("Executing connection status query...")  # Debug
        cursor.execute(
            "SELECT connection_status FROM water_connection WHERE customer_id = :1",
            [customer_id]
        )
        connection_status = cursor.fetchone()
        connection_status = connection_status[0] if connection_status else 'No Connection'
        
        print("Executing outstanding bill query...")  # Debug
        cursor.execute(
            "SELECT SUM(amount) FROM billing WHERE connection_id IN (SELECT connection_id FROM water_connection WHERE customer_id = :1) AND billing_status = 'Pending'",
            [customer_id]
        )
        outstanding_bill = cursor.fetchone()[0] or 0
        
        print("Executing last payment query...")  # Debug
        cursor.execute(
            """
            SELECT * FROM (
                SELECT b.amount, p.payment_date 
                FROM payment p 
                JOIN billing b ON p.bill_id = b.bill_id 
                WHERE b.connection_id IN (SELECT connection_id FROM water_connection WHERE customer_id = :1) 
                ORDER BY p.payment_date DESC
            ) WHERE ROWNUM = 1
            """,
            [customer_id]
        )
        last_payment = cursor.fetchone() or (0, 'Never')
        
        cursor.close()
        connection.close()
        return render_template('user_profile.html', customer=customer, connection_status=connection_status, outstanding_bill=outstanding_bill, last_payment=last_payment)
    except oracledb.DatabaseError as e:
        flash(f'Database error in user profile: {str(e)}', 'danger')
        cursor.close()
        connection.close()
        return redirect(url_for('user_dashboard'))

@app.route('/user/billing')
def user_billing():
    if check_user_role() != 'user':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    customer_id = session.get('customer_id')
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing user billing query...")  # Debug
        cursor.execute("""
            SELECT b.bill_id, b.amount, b.due_date, b.billing_status
            FROM billing b
            JOIN water_connection wc ON b.connection_id = wc.connection_id
            WHERE wc.customer_id = :1
        """, [customer_id])
        bills = cursor.fetchall()
        bills = [dict(zip(['bill_id', 'amount', 'due_date', 'billing_status'], bill)) for bill in bills]
        return render_template('user_billing.html', bills=bills)
    except oracledb.DatabaseError as e:
        flash(f'Database error in user billing: {str(e)}', 'danger')
        return redirect(url_for('user_dashboard'))
    finally:
        cursor.close()
        connection.close()

@app.route('/user/pay_bill/<bill_id>', methods=['GET', 'POST'])
def user_pay_bill(bill_id):
    if check_user_role() != 'user':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    customer_id = session.get('customer_id')
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing bill fetch query...")  # Debug
        cursor.execute("""
            SELECT b.bill_id, b.amount, b.due_date, b.billing_status
            FROM billing b
            JOIN water_connection wc ON b.connection_id = wc.connection_id
            WHERE b.bill_id = :1 AND wc.customer_id = :2
        """, [bill_id, customer_id])
        bill = cursor.fetchone()
        if not bill:
            flash('Bill not found or unauthorized', 'danger')
            return redirect(url_for('user_billing'))
        bill = dict(zip(['bill_id', 'amount', 'due_date', 'billing_status'], bill))
        if bill['billing_status'] != 'Pending':
            flash('Bill is already paid or invalid', 'danger')
            return redirect(url_for('user_billing'))
        if request.method == 'POST':
            payment_mode = request.form['payment_mode']
            payment_id = f"P{int(datetime.datetime.now().timestamp())}"
            try:
                print("Executing payment insert query...")  # Debug
                cursor.execute("""
                    INSERT INTO payment (payment_id, bill_id, payment_date, payment_mode)
                    VALUES (:1, :2, SYSDATE, :3)
                """, [payment_id, bill_id, payment_mode])
                print("Executing bill update query...")  # Debug
                cursor.execute("UPDATE billing SET billing_status = 'Paid' WHERE bill_id = :1", [bill_id])
                connection.commit()
                flash('Payment successful', 'success')
                return redirect(url_for('user_billing'))
            except oracledb.Error as e:
                connection.rollback()
                flash(f'Payment failed: {str(e)}', 'danger')
        return render_template('user_pay_bill.html', bill=bill)
    except oracledb.DatabaseError as e:
        flash(f'Database error in user pay bill: {str(e)}', 'danger')
        return redirect(url_for('user_billing'))
    finally:
        cursor.close()
        connection.close()

@app.route('/user/requests')
def user_requests():
    if check_user_role() != 'user':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    customer_id = session.get('customer_id')
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        print("Executing user requests query...")  # Debug
        cursor.execute("""
            SELECT request_id, request_date, request_type, request_status
            FROM connection_request
            WHERE customer_id = :1
        """, [customer_id])
        requests = cursor.fetchall()
        requests = [dict(zip(['request_id', 'request_date', 'request_type', 'request_status'], req)) for req in requests]
        return render_template('user_requests.html', requests=requests)
    except oracledb.DatabaseError as e:
        flash(f'Database error in user requests: {str(e)}', 'danger')
        return redirect(url_for('user_dashboard'))
    finally:
        cursor.close()
        connection.close()

@app.route('/user/request_connection', methods=['GET', 'POST'])
def user_request_connection():
    if check_user_role() != 'user':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login'))
    if request.method == 'POST':
        request_type = request.form['request_type']
        customer_id = session.get('customer_id')
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            print("Executing request count query...")  # Debug
            cursor.execute("SELECT 'R' || TO_CHAR(COUNT(*) + 1) FROM connection_request")
            request_id = cursor.fetchone()[0]
            if len(request_id) > 10:
                flash('Request ID generation failed: ID too long', 'danger')
                return redirect(url_for('user_request_connection'))

            print("Executing request insert query...")  # Debug
            cursor.execute("""
                INSERT INTO connection_request (request_id, customer_id, request_date, request_type, request_status)
                VALUES (:1, :2, SYSDATE, :3, 'Pending')
            """, [request_id, customer_id, request_type])
            connection.commit()
            flash('Connection request submitted successfully', 'success')
            return redirect(url_for('user_requests'))
        except oracledb.Error as e:
            connection.rollback()
            flash(f'Error submitting request: {str(e)}', 'danger')
        finally:
            cursor.close()
            connection.close()
    return render_template('user_request_connection.html')

if __name__ == '__main__':
    app.run(debug=True)