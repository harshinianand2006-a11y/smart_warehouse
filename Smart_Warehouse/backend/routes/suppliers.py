from flask import Blueprint, jsonify
from db import fetchall, fetchone

suppliers_bp = Blueprint('suppliers', __name__)

@suppliers_bp.get('/api/suppliers')
def suppliers():
    rows = fetchall('''SELECT s.*, COUNT(DISTINCT b.batch_id) AS total_batches,
        COALESCE(SUM(DISTINCT b.available_quantity),0) AS available_quantity,
        COALESCE(w.total_loss,0) AS wastage_cost
        FROM suppliers s LEFT JOIN batches b ON b.supplier_id=s.supplier_id
        LEFT JOIN supplier_wastage_view w ON w.supplier_id=s.supplier_id
        GROUP BY s.supplier_id,s.supplier_name,s.contact_person,s.phone,s.email,s.address,s.created_at,w.total_loss
        ORDER BY s.supplier_name''')
    return jsonify({'suppliers':rows})

@suppliers_bp.get('/api/suppliers/<int:supplier_id>')
def supplier_detail(supplier_id):
    supplier = fetchone('SELECT * FROM suppliers WHERE supplier_id=%s',(supplier_id,))
    if not supplier:
        return jsonify({'error':'Supplier not found'}),404
    products = fetchall('''SELECT p.*, COUNT(DISTINCT b.batch_id) AS batch_count,
        COALESCE(SUM(b.available_quantity),0) AS available_quantity
        FROM products p JOIN batches b ON b.product_id=p.product_id
        WHERE b.supplier_id=%s GROUP BY p.product_id,p.product_name,p.category,p.unit_price,p.minimum_stock''',(supplier_id,))
    wastage = fetchone('''SELECT COALESCE(SUM(w.quantity),0) AS damaged_quantity,
        COALESCE(SUM(w.loss_value),0) AS wastage_cost
        FROM wastage_logs w JOIN batches b ON b.batch_id=w.batch_id
        WHERE b.supplier_id=%s''',(supplier_id,))
    performance = fetchall('''SELECT b.batch_id,b.batch_code,p.product_name,b.available_quantity,b.initial_quantity,
        ROUND((b.available_quantity/b.initial_quantity)*100,2) AS stock_retention_pct
        FROM batches b JOIN products p ON p.product_id=b.product_id
        WHERE b.supplier_id=%s ORDER BY stock_retention_pct DESC''',(supplier_id,))
    return jsonify({'supplier':supplier,'products':products,'wastage':wastage,'batches':performance})

@suppliers_bp.get('/api/analytics/supplier-performance')
def supplier_performance():
    rows = fetchall('''SELECT s.supplier_id,s.supplier_name,
        COUNT(DISTINCT b.batch_id) AS total_batches,
        COALESCE(SUM(w.quantity),0) AS damaged_quantity,
        COALESCE(SUM(w.loss_value),0) AS wastage_cost,
        RANK() OVER (ORDER BY COALESCE(SUM(w.loss_value),0) ASC) AS performance_rank
        FROM suppliers s LEFT JOIN batches b ON b.supplier_id=s.supplier_id
        LEFT JOIN wastage_logs w ON w.batch_id=b.batch_id
        GROUP BY s.supplier_id,s.supplier_name ORDER BY performance_rank''')
    return jsonify({'suppliers':rows})
