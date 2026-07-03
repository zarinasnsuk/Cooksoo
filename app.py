from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import datetime
import os
from flask import jsonify
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask import session

app = Flask(__name__)

conn = sqlite3.connect('food.db', check_same_thread=False)
c = conn.cursor()

c.execute("""
    CREATE TABLE IF NOT EXISTS orders
    (
    [order_id] INTEGER PRIMARY KEY,
    [customer_name] TEXT,
    [dish_name] TEXT,
    [order_time] TIMESTAMP
    )
    """)


c.execute("""
    CREATE TABLE IF NOT EXISTS dishes
    (
        dish_id INTEGER PRIMARY KEY AUTOINCREMENT,
        dish_name TEXT,
        image_path TEXT, 
        category_id INTEGER,
        price REAL,
        FOREIGN KEY (category_id) REFERENCES categories(category_id)
    )
""")



c.execute("""
    CREATE TABLE IF NOT EXISTS categories
    (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_name TEXT
    )
""")

c.execute("""
    CREATE TABLE IF NOT EXISTS couriers
    (
        courier_id INTEGER PRIMARY KEY AUTOINCREMENT,
        courier_name TEXT,
        courier_phone TEXT
    )
""")

c.execute("""
    CREATE TABLE IF NOT EXISTS promotions
    (
        promo_id INTEGER PRIMARY KEY AUTOINCREMENT,
        promo_code TEXT,
        discount_percentage INTEGER
    )
""")

c.execute("""
    CREATE TABLE IF NOT EXISTS branches
    (
        branch_id INTEGER PRIMARY KEY AUTOINCREMENT,
        branch_name TEXT,
        branch_image TEXT
    )
""")

c.execute("""
    CREATE TABLE IF NOT EXISTS users
    (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
""")


conn.commit()


app.secret_key = 'secret'


@app.route("/")
def main():
    c.execute("SELECT * FROM dishes")
    dishes = c.fetchall()

    c.execute("SELECT * FROM categories")
    categories = c.fetchall()

    dishes_with_images = [(dish[0], dish[1], dish[2], dish[3], dish[4]) for dish in dishes]

    return render_template("main.html", dishes=dishes_with_images, categories=categories)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["is_admin"] = (user[1] == 'admin@gmail.com')  # Check if the user is admin
            flash("Вы успешно вошли в систему!", "success")
            return redirect("/order")

        else:
            session["is_admin"] = False
            flash("Неверное имя пользователя или пароль", "error")

    return render_template("login.html")





@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        hashed_password = generate_password_hash(password, method="pbkdf2:sha256")

        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_password))
        conn.commit()

        flash("Вы успешно зарегистрировались! Теперь вы можете войти.", "success")
        return redirect("/login")

    return render_template("register.html")


@app.route("/index")
def index():
    return render_template("index.html")

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("Вы успешно вышли из системы.", "success")
    return redirect("/")

@app.route("/order")
def order():
    c.execute("SELECT * FROM dishes")
    dishes = c.fetchall()

    c.execute("SELECT * FROM categories")
    categories = c.fetchall()

    return render_template("index.html", dishes=dishes, categories=categories)


@app.route("/admin")
def admin():
    # Check if the user is an admin
    # if not session.get('is_admin'):
    #     # If not admin, redirect to the main page
    #     flash('Access denied. You must be an administrator.')
    #     return redirect(url_for('main'))

    c.execute("SELECT * FROM dishes")
    dishes = c.fetchall()

    c.execute("SELECT * FROM categories")
    categories = c.fetchall()

    return render_template("admin.html", dishes=dishes, categories=categories)

@app.route("/branches")
def branches():
    c.execute("SELECT * FROM branches")
    branches = c.fetchall()
    return render_template("branches.html", branches=branches)

@app.route("/manage_branch", methods=["POST"])
def manage_branch():
    action = request.form.get("action")

    if action == "add":
        branch_name = request.form.get("branch_name")
        branch_image = request.files.get("branch_image")

        if branch_image:
            filename = secure_filename(branch_image.filename)
            image_path = os.path.join("static/branch_images", filename)
            branch_image.save(image_path)
        else:
            image_path = None

        c.execute("INSERT INTO branches (branch_name, branch_image) VALUES (?, ?)", (branch_name, image_path))
        conn.commit()

    elif action == "delete":
        branch_id = request.form.get("branch_id")
        c.execute("DELETE FROM branches WHERE branch_id=?", (branch_id,))
        conn.commit()

    return redirect("/branches")



@app.route("/add_category", methods=["POST"])
def add_category():
    category_name = request.form.get("category_name")
    c.execute("INSERT INTO categories (category_name) VALUES (?)", (category_name,))
    conn.commit()
    return redirect("/admin")

@app.route('/delete_category', methods=['POST'])
def delete_category():
    if request.method == 'POST':
        category_id_to_delete = request.form.get('delete_category_id')
        c.execute("DELETE FROM categories WHERE category_id=?", (category_id_to_delete,))
        conn.commit()
        return redirect("/admin")



@app.route("/couriers")
def couriers():
    c.execute("SELECT * FROM couriers")
    couriers = c.fetchall()
    return render_template("couriers.html", couriers=couriers)

@app.route("/add_courier", methods=["POST"])
def add_courier():
    courier_name = request.form.get("courier_name")
    courier_phone = request.form.get("courier_phone")
    c.execute("INSERT INTO couriers (courier_name, courier_phone) VALUES (?, ?)", (courier_name, courier_phone))
    conn.commit()

    c.execute("SELECT * FROM couriers")
    couriers = c.fetchall()
    print("Couriers in the database:", couriers)

    return redirect("/couriers")



@app.route("/delete_courier", methods=["POST"])
def delete_courier():
    courier_id = request.form.get("courier_id")
    c.execute("DELETE FROM couriers WHERE courier_id=?", (courier_id, ))
    conn.commit()
    return redirect("/couriers")




@app.route("/add_branch", methods=["POST"])
def add_branch():
    branch_name = request.form.get("branch_name")



@app.route('/promotions')
def promotions():
    try:
        c.execute("SELECT * FROM promotions")
        promotions = c.fetchall()
        print(promotions)
        return render_template('create_promo.html', promotions=promotions)
    except Exception as e:
        print(f"Error fetching promotions: {e}")
        return "An error occurred while fetching promotions."

@app.route("/create_promo", methods=["POST"])
def create_promo():
    try:
        promo_code = request.form.get("promo_code")
        discount_percentage = request.form.get("discount_percentage")
        c.execute("INSERT INTO promotions (promo_code, discount_percentage) VALUES (?, ?)", (promo_code, discount_percentage))
        conn.commit()
        return redirect("/promotions")
    except Exception as e:
        print(f"Error creating promo: {e}")
        return "An error occurred while creating promo."

@app.route("/delete_promo", methods=["POST"])
def delete_promo():
    try:
        promo_id = request.form.get("promo_id")
        c.execute("DELETE FROM promotions WHERE promo_id=?", (promo_id,))
        conn.commit()
        return redirect("/promotions")
    except Exception as e:
        print(f"Error deleting promo: {e}")
        return "An error occurred while deleting promo."




@app.route("/add_dish", methods=["POST"])
def add_dish():
    dish_name = request.form.get("dish_name")
    category_id = request.form.get("category_id")
    dish_image = request.files.get("image_path")
    price = request.form.get("price")

    if dish_image:
        filename = secure_filename(dish_image.filename)
        image_path = os.path.join("static/dish_images", filename)
        dish_image.save(image_path)
    else:
        image_path = None

    c.execute("INSERT INTO dishes (dish_name, category_id, image_path, price) VALUES (?, ?, ?, ?)",
              (dish_name, category_id, image_path, price))
    conn.commit()

    return redirect("/admin")




@app.route('/add_dish', methods=['GET'])
def add_dish_page():
    categories_query = "SELECT category_id, category_name FROM categories"
    categories = c.execute(categories_query).fetchall()

    return render_template('add_dish.html', categories=categories)



@app.route("/get_dishes")
def get_dishes():
    category_id = request.args.get("category_id")

    if category_id:
        c.execute("SELECT dish_id, dish_name FROM dishes WHERE category_id=?", (category_id,))
        dishes = c.fetchall()
        return jsonify(dishes)

    return jsonify([])



@app.route("/delete_dish", methods=["POST"])
def delete_dish():
    dish_id = request.form.get("dish_id")
    c.execute("DELETE FROM dishes WHERE dish_id=?", (dish_id,))
    conn.commit()
    return redirect("/admin")



@app.route("/success", methods=["POST"])
def success():
    imya = request.form.get("name")
    selected_foods = request.form.getlist("food")

    selected_dishes = []
    selected_dish_images = []

    for dish_id in selected_foods:
        c.execute("SELECT dish_name, image_path FROM dishes WHERE dish_id=?", (dish_id,))
        result = c.fetchone()
        dish_name = result[0]
        image_path = result[1]
        selected_dishes.append((dish_name, image_path))
        selected_dish_images.append(image_path)

    order_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for dish_name, _ in selected_dishes:
        c.execute("INSERT INTO orders (customer_name, dish_name, order_time) VALUES (?, ?, ?)",
                  (imya, dish_name, order_time))

    conn.commit()

    return render_template("success.html", name=imya, selected_dishes=selected_dishes)



@app.route("/orders")
def orders():
    c.execute("SELECT * FROM orders")
    zakazy = c.fetchall()
    return render_template("orders.html", zakazy=zakazy)

@app.route("/delete_order/<int:order_id>", methods=["POST"])
def delete_order(order_id):
    c.execute("DELETE FROM orders WHERE order_id=?", (order_id,))
    conn.commit()
    return redirect("/orders")



@app.route("/edit_dish", methods=["POST"])
def edit_dish():
    dish_id = request.form.get("edit_dish_id")
    new_dish_name = request.form.get("edit_dish_name")
    new_category_id = request.form.get("edit_category_id")
    new_image = request.files.get("edit_image")

    if new_image:
        new_image_path = os.path.join("static/dish_images", new_image.filename)
        new_image.save(new_image_path)
    else:
        new_image_path = None

    c.execute("UPDATE dishes SET dish_name=?, image_path=?, category_id=? WHERE dish_id=?",
              (new_dish_name, new_image_path, new_category_id, dish_id))
    conn.commit()
    return redirect("/admin")



if __name__ == "__main__":
    app.run(debug=True, port=5005)
