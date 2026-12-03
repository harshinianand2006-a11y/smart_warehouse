from flask import Blueprint, request, jsonify
from db import fetchall, fetchone

products_bp = Blueprint('products', __name__)

@products_bp.get('/api/products')
def products():
    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    params, conditions = [], []
    if search:
        conditions.append('p.product_name LIKE %s'); params.append(f'%{search}%')
    if category:
        conditions.append('p.category=%s'); params.append(category)
    where = (' WHERE ' + ' AND '.join(conditions)) if conditions else ''
    rows = fetchall('''SELECT p.product_id,p.product_name,p.category,p.unit_price,p.minimum_stock,
        COALESCE(SUM(CASE WHEN b.expiry_date>=CURDATE() THEN b.available_quantity ELSE 0 END),0) AS available_stock
        FROM products p LEFT JOIN batches b ON b.product_id=p.product_id'''+where+''' GROUP BY p.product_id,p.product_name,p.category,p.unit_price,p.minimum_stock
        ORDER BY p.product_name''', tuple(params))
    categories = fetchall('SELECT DISTINCT category FROM products ORDER BY category')
    return jsonify({'products': rows, 'categories': categories})

@products_bp.get('/api/products/<int:product_id>')
def product_detail(product_id):
    product = fetchone('SELECT * FROM products WHERE product_id=%s', (product_id,))
    if not product:
        return jsonify({'error':'Product not found'}), 404
    batches = fetchall('''SELECT b.*, s.supplier_name,
        CASE WHEN b.available_quantity=0 THEN 'OUT OF STOCK'
             WHEN b.expiry_date<CURDATE() THEN 'EXPIRED'
             WHEN b.expiry_date<=CURDATE()+INTERVAL 3 DAY THEN 'CRITICAL'
             WHEN b.expiry_date<=CURDATE()+INTERVAL 7 DAY THEN 'WARNING'
             ELSE 'SAFE' END AS stock_status
        FROM batches b JOIN suppliers s ON s.supplier_id=b.supplier_id
        WHERE b.product_id=%s ORDER BY b.received_date,b.batch_id''', (product_id,))
    return jsonify({'product':product,'batches':batches})
