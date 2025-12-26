from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.secret_key = "kirana_secret_key"

# Admin page to add products
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        unit = request.form['unit']
        image = request.files['image']

        # Save image to static/uploads
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], image.filename)
        image.save(image_path)

        # Store in database
        conn = sqlite3.connect('products.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO products (name, price, unit, image) VALUES (?, ?, ?, ?)",
            (name, price, unit, 'uploads/' + image.filename)
        )
        conn.commit()
        conn.close()
        return redirect('/admin')

    return render_template('products.html')


def get_products():
    conn = sqlite3.connect('products.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price, unit, image FROM products")
    products = cursor.fetchall()
    conn.close()
    
    # Convert to list of dictionaries
    product_list = []
    for p in products:
        product_list.append({
            "id": p[0],
            "name": p[1],
            "price": p[2],
            "unit": p[3],
            "image": p[4]
        })
    return product_list

@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):

    if 'cart' not in session:
        session['cart'] = []

    session['cart'].append(product_id)
    session.modified = True

    return redirect('/')

@app.route('/cart')
def cart():
    cart_items = []
    total = 0

    if 'cart' in session:
        conn = sqlite3.connect('products.db')
        cursor = conn.cursor()

        for pid in session['cart']:
            cursor.execute(
                "SELECT id, name, price, unit, image FROM products WHERE id=?",
                (pid,)
            )
            item = cursor.fetchone()
            if item:
                cart_items.append(item)
                total += item[2]

        conn.close()

    return render_template("test.html", cart_items=cart_items, total=total)


@app.route('/')
def home():
    products = get_products()
    return render_template("home.html", products=products)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
