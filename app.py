from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
import mysql.connector
app = Flask(__name__)
app.secret_key = 'adore-super-secret-2024'
app.static_folder = 'static'
app.template_folder = 'templates'

ADMIN_USER = 'admin'
ADMIN_PASS = '123456'

def get_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="tarek",
            database="perfume"
        )
    except:
        return None

def get_products(limit=None):
    try:
        conn = get_db()        
        cursor = conn.cursor(dictionary=True)
        if limit:
            cursor.execute("SELECT * FROM products ORDER BY id DESC LIMIT %s", (limit,))
        else:
            cursor.execute("SELECT * FROM products ORDER BY id DESC")
        products = cursor.fetchall()
        cursor.close()
        conn.close()
        return products or []
    except:
        return []

def product_detail(product_id):
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM products WHERE id = %s",
            (product_id,)
        )
        product = cursor.fetchone()
        cursor.close()
        conn.close()
        return product
    except:
        return None

def get_users():
    try:
        conn = get_db()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users ORDER BY id DESC")
        users = cursor.fetchall()
        cursor.close()
        conn.close()
        return users or []
    except:
        return []

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(app.static_folder, filename)

@app.route('/')
def home():
    return render_template('home.html', products=get_products(3))

@app.route('/checkout')
def checkout():
    return render_template('checkout.html')

@app.route('/product')
def product():
    return render_template('product.html', products=get_products())

@app.route('/product/<int:product_id>')
def product_details(product_id):
    product = product_detail(product_id)

    if not product:
        return "Product not found", 404

    return render_template(
        'product_details.html',
        product=product
    )

@app.route('/cart')
def cart():
    return render_template('cart.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    users = get_users()
    
    if request.method == 'POST':
        action = request.form.get('action', '')
        
        # ADMIN LOGIN
        # USER REGISTER
        if action == 'user':
            username = request.form['username']
            password = request.form['password']

            if username == ADMIN_USER and password == ADMIN_PASS:
                session['admin_logged_in'] = True
                flash('Admin login successful!', 'success')
                return redirect(url_for('login'))

            conn = get_db()
            if conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                    (username, password)
                )
                user = cursor.fetchone()
                cursor.close()
                conn.close()

                if user:
                    session['user_logged_in'] = True
                    session['username'] = username
                    flash('User login successful!', 'success')
                else:
                    conn = get_db()
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO users (username,password) VALUES (%s,%s)",
                        (username,password)
                    )
                    conn.commit()
                    cursor.close()
                    conn.close()
                    flash('New user registered!', 'success')
                return redirect(url_for('login'))
            
            #ADD USER
        elif action == 'add_user' and session.get('admin_logged_in'):
            username = request.form['username']
            password = request.form['password']
            conn = get_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
                conn.commit()
                cursor.close()
                conn.close()
                flash(f' User {username} added!', 'success')
        
        # ADMIN: DELETE USER
        elif action == 'delete' and session.get('admin_logged_in'):
            user_id = request.form['user_id']
            conn = get_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
                conn.commit()
                cursor.close()
                conn.close()
                flash(' User deleted!', 'success')
        
        return redirect(url_for('login'))
        
    return render_template('login.html', users=users)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('Admin logged out!')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)