from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY","change-this-secret-key")

app.static_folder = 'static'
app.template_folder = 'templates'

ADMIN_USER = os.environ.get("ADMIN_USER" , 'admin')
ADMIN_PASS = os.environ.get("ADMIN_PASS" , '123456')


def get_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="tarek",
            database="perfume"
        )
    except Error as e:
        print("Database Connection failed:", e)
        return None


def get_products(limit=None, sort='newest', search='', collection_id=None, category=None):
    conn = None;
    cursor = None;
    try:
        conn = get_db()

        if not conn:
            return []
        
        cursor = conn.cursor(dictionary=True)

        sort_options = {
            'newest': 'id DESC',
            'az': 'name ASC',
            'price_low': 'price ASC',
            'price_high': 'price DESC'
        }

        order_by = sort_options.get(sort, 'id DESC')
        query = "SELECT * FROM products"
        params = []
        conditions = []

        if search:
            conditions.append("name LIKE %s")
            params.append(f"%{search}%")

        if collection_id:
            conditions.append("collection_id = %s")
            params.append(collection_id)

        if category:
            conditions.append("category = %s")
            params.append(category)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += f" ORDER BY {order_by}"

        if limit is not None:
            query += " LIMIT %s"
            params.append(limit)

        cursor.execute(query, params)

        return cursor.fetchall() or []
    except Exception as e:
        print("PRODUCT ERROR ", e)
        return []
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def product_detail(product_id):
    conn = None;
    cursor = None;
    try:
        conn = get_db()
        
        if not conn:
            return None
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM products WHERE id = %s",
            (product_id,)
        )
        return cursor.fetchone()
    except Error as e:
        print("Product Detail Error:",e)
        return None
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def get_collections():
    conn = None;
    cursor = None;

    try:
        conn = get_db()

        if not conn:
            return []
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM collections ORDER BY id ASC")
        return cursor.fetchall() or []
    except Error as e:
        print("Collection ERROR:",e)
        return []
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_users():
    conn = None;
    cursor = None;

    try:
        conn = get_db()

        if not conn:
            return []
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users ORDER BY id DESC")
        return cursor.fetchall() or []
    except Error as e:
        print("User ERROR:" , e)
        return []
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(app.static_folder, filename)


@app.route('/')
def home():
    products = get_products(3)
    collections = get_collections()
    return render_template(
        'home.html', 
        products=products, 
        collections=collections
        )


@app.route('/checkout')
def checkout():
    return render_template('checkout.html')


@app.route('/product')
def product():
    sort = request.args.get('sort', 'newest')
    search = request.args.get('search', '').strip()
    collection_id = request.args.get('collection', type=int)
    category = request.args.get('category', '').strip()
    products = get_products(
        sort=sort,
        search=search,
        collection_id=collection_id,
        category=category
    )
    return render_template(
        'product.html',
        products=products,
        current_sort=sort,
        current_search=search,
        current_category=category
    )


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
    if request.method == 'POST':
        action = request.form.get('action', '')

        # ADMIN LOGIN
        # USER REGISTER
        if action == 'user':
            username = request.form.get('username','').strip()
            password = request.form.get('password','')

            if not username or not password:
                flash('Please enter your username and password')
                return redirect(url_for('login'))

            if username == ADMIN_USER and password == ADMIN_PASS:
                session.clear()
                session['admin_logged_in'] = True
                flash('Admin login successful!')
                return redirect(url_for('login'))

            conn = None
            cursor = None
            
            try:
                conn = get_db()

                if not conn:
                    flash("Database connection failed.")
                    return redirect(url_for('login'))

                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM users WHERE username= %s",
                            (username,)
                            )
                user = cursor.fetchone()

                if user:
                    if check_password_hash(user['password'],password):
                        session.clear()
                        session['user_logged_in'] = True
                        session['username'] = username
                        flash('User login successful!')
                    else:
                        flash('Incorrect passsword')
                else:
                    hashed_password = generate_password_hash(password)
                    cursor.execute("INSERT INTO users (username,password) VALUES (%s,%s)",
                                (username, hashed_password)
                                )
                    
                    conn.commit()
                    flash('New user registered!')
            except Error as e:
                print("Login ERROR:",e)
                flash('something went wrong. please try again.')
            finally:
                if cursor:
                    cursor.close()
                if conn and conn.is_connected():
                    conn.close()

            # ADD USER
        elif action == 'add_user' and session.get('admin_logged_in'):
            username = request.form.get('username' , '').strip()
            password = request.form.get('password','')

            if not username or not password:
                flash('Please enter all user information.')
                return redirect(url_for('login'))            

            conn =None
            cursor = None

            try:
                conn = get_db()
                if conn:
                    cursor = conn.cursor()
                    hashed_password = generate_password_hash(password)
                    cursor.execute(
                        "INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_password))
                    conn.commit()
                    flash(f' User {username} added!')
            except Error as e:
                print("Add user ERROR:",e)
                flash("couldn't add user")
            finally:
                if cursor:
                    cursor.close()

                if conn and conn.is_connected():
                    conn.close()

        # ADMIN: DELETE USER
        elif action == 'delete' and session.get('admin_logged_in'):
            user_id = request.form.get('user_id', type=int)

            if user_id is None:
                flash('Invalid user ID')
                return redirect(url_for('login'))

            conn = None
            cursor = None

            try:
                conn = get_db()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
                    conn.commit()
                    flash(' User deleted!')
            except Error as e:
                print("Delete user ERROR:",e)
                flash("couldn't Delete user")
            finally:
                if cursor:
                    cursor.close()

                if conn and conn.is_connected():
                    conn.close()
        else:
            flash("Unauthorized action")
        return redirect(url_for('login'))
    users = get_users() if session.get('admin_logged_in') else []
    return render_template('login.html', users=users)


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('Admin logged out!')
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True, port=5000)
