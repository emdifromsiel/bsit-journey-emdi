import os
import sqlite3
from flask import Flask, jsonify, request, send_from_directory, g
from werkzeug.utils import secure_filename
import secured_db

# --- (0) APP CONFIGURATION ---
UPLOAD_FOLDER = 'frontend/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# -----------------------------------------------
# --- (1) STATIC FILE ROUTES (FOR HTML/CSS/JS) ---
# -----------------------------------------------

# --- Main Page Routes ---
@app.route('/')
def serve_index():
    """Serves the main cashier page (index.html)."""
    return send_from_directory('frontend', 'index.html')

@app.route('/main.js')
def serve_main_js():
    """Serves the main cashier JavaScript."""
    return send_from_directory('frontend', 'main.js', mimetype='application/javascript')

# --- Admin Page Routes ---
@app.route('/admin')
def serve_admin():
    """Serves the admin panel (admin.html)."""
    return send_from_directory('frontend', 'admin.html')

@app.route('/admin.js')
def serve_admin_js():
    """Serves the admin panel JavaScript."""
    return send_from_directory('frontend', 'admin.js', mimetype='application/javascript')

# --- Shared Static Routes ---
@app.route('/style.css')
def serve_css():
    """Serves the shared stylesheet."""
    return send_from_directory('frontend', 'style.css')

@app.route('/uploads/<filename>')
def serve_upload(filename):
    """Serves uploaded product images."""
    return send_from_directory('frontend/uploads', filename)

# --- (NEW) PWA (APP) ROUTES ---

@app.route('/manifest.json')
def serve_manifest():
    """Serves the manifest.json file for PWA."""
    print("API: Request for manifest.json received.")
    return send_from_directory('frontend', 'manifest.json')

@app.route('/service-worker.js')
def serve_service_worker():
    """Serves the service-worker.js file for PWA."""
    print("API: Request for service-worker.js received.")
    return send_from_directory('frontend', 'service-worker.js', mimetype='application/javascript')

# -----------------------------------------------
# --- (2) API ROUTES (FOR DATA) ---
# -----------------------------------------------

# --- CATEGORY API ROUTES ---
@app.route('/categories', methods=['GET'])
def get_categories():
    """API endpoint to get all categories."""
    print("API: Request for all categories received.")
    categories = secured_db.get_all_categories_from_db()
    return jsonify(categories)

@app.route('/categories', methods=['POST'])
def add_category():
    """API endpoint to add a new category."""
    data = request.json
    name = data.get('name')
    if not name:
        return jsonify({"message": "Missing category name"}), 400
    
    print(f"API: Request to add category '{name}' received.")
    success = secured_db.add_category_to_db(name)
    
    if success:
        return jsonify({"message": "Category added successfully"}), 201
    else:
        return jsonify({"message": "Category name already exists or other error"}), 500

@app.route('/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    """API endpoint to delete a category."""
    print(f"API: Request to delete category ID {category_id} received.")
    success = secured_db.delete_category_from_db(category_id)
    if success:
        return jsonify({"message": "Category deleted"}), 200
    else:
        return jsonify({"message": "Failed to delete category"}), 500

@app.route('/api/products-admin')
def all_products_admin():
    """
    API endpoint to get ALL products as a simple, flat list.
    (This is for the admin panel, which doesn't need grouping)
    """
    products_list = secured_db.get_all_products_from_db()
    print("API: Sending flat product list to admin.")
    return jsonify(products_list)

# --- PRODUCT API ROUTES ---
@app.route('/products')
def all_products():
    """API endpoint to get all products, grouped by category."""
    products_list = secured_db.get_all_products_from_db()
    
    products_by_category = {}
    for product in products_list:
        category_name = product['category_name']
        if category_name not in products_by_category:
            products_by_category[category_name] = []
        products_by_category[category_name].append(product)
    
    print("API: Sending products grouped by category.")
    return jsonify(products_by_category)

@app.route('/products', methods=['POST'])
def add_product():
    """API endpoint to add a new product with an image and category."""
    name = request.form.get('name')
    price = request.form.get('price')
    category_id = request.form.get('category_id')
    
    if not name or not price or not category_id:
        return jsonify({"message": "Missing name, price, or category"}), 400

    image_filename = None 
    if 'product-image' in request.files:
        file = request.files['product-image']
        if file.filename != '':
            image_filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
            file.save(save_path)
            print(f"API: Saved image to {save_path}")

    success = secured_db.add_product_to_db(name, price, image_filename, category_id)

    if success:
        return jsonify({"message": "Product added successfully"}), 201
    else:
        return jsonify({"message": "Failed to add product to database"}), 500

@app.route('/products/<int:product_id>', methods=['POST'])
def update_product(product_id):
    """API endpoint to update an existing product."""
    print(f"API: Request to update product ID {product_id} received.")
    
    name = request.form.get('name')
    price = request.form.get('price')
    category_id = request.form.get('category_id')
    
    if not name or not price or not category_id:
        return jsonify({"message": "Missing name, price, or category"}), 400

    image_filename = None 
    if 'product-image' in request.files:
        file = request.files['product-image']
        if file.filename != '':
            image_filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
            file.save(save_path)
            print(f"API: Saved new image to {save_path}")

    success = secured_db.update_product_in_db(product_id, name, price, image_filename, category_id)

    if success:
        return jsonify({"message": "Product updated successfully"}), 200
    else:
        return jsonify({"message": "Failed to update product"}), 500

@app.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """API endpoint to delete a product."""
    print(f"API: Request to delete product ID {product_id} received.")
    
    success = secured_db.delete_product_from_db(product_id)
    
    if success:
        return jsonify({"message": "Product deleted successfully"}), 200
    else:
        return jsonify({"message": "Failed to delete product"}), 500

# --- ORDER API ROUTES ---
@app.route('/create-order', methods=['POST'])
def create_order():
    """API endpoint to create a new order."""
    data = request.json
    items = data.get('items')
    total = data.get('total')

    if not items or total is None:
        return jsonify({"message": "Missing order data"}), 400

    print(f"API: Received order with {len(items)} items, total: {total}")
    order_id = secured_db.create_order_in_db(items, total)
    
    if order_id:
        return jsonify({"message": "Order saved!", "order_id": order_id}), 201
    else:
        return jsonify({"message": "Failed to save order."}), 500

# --- REPORT API ROUTES ---
@app.route('/reports/cash-inflow')
def cash_inflow_report():
    """API endpoint for total cash inflow report."""
    period = request.args.get('period', 'all_time')
    print(f"API: Request for cash-inflow report received (Period: {period})")
    total = secured_db.get_cash_inflow_from_db(period)
    return jsonify({"total_inflow": total})

@app.route('/reports/best-sellers')
def best_sellers_report():
    """API endpoint for best-selling items report."""
    period = request.args.get('period', 'all_time')
    print(f"API: Request for best-sellers report received (Period: {period})")
    items = secured_db.get_best_sellers_from_db(period)
    return jsonify(items)

# -----------------------------------------------
# --- (3) RUN THE APP ---
# -----------------------------------------------
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')