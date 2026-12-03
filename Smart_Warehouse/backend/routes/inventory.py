from flask import Blueprint, request, jsonify
from db import fetchall

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.get('/api/batches')
def batches():
    supplier = request.args.get('supplier', '').strip()
    status = request.args.get('status', '').strip()
    params, conditions = [], []
    if supplier:
        conditions.append('b.supplier_id=%s'); params.append(supplier)
    if status:
        status_where = {'EXPIRED': 'b.expiry_date<CURDATE()', 'CRITICAL': 'b.expiry_date>=CURDATE() AND b.expiry_date<=CURDATE()+INTERVAL 3 DAY', 'WARNING': 'b.expiry_date>CURDATE()+INTERVAL 3 DAY AND b.expiry_date<=CURDATE()+INTERVAL 7 DAY', 'SAFE': 'b.expiry_date>CURDATE()+INTERVAL 7 DAY', 'OUT_OF_STOCK': 'b.available_quantity=0'}
        if status in status_where:
            conditions.append(status_where[status])
    where = (' WHERE ' + ' AND '.join(conditions)) if conditions else ''
    rows = fetchall('''SELECT b.*,p.product_name,p.category,p.unit_price,s.supplier_name,
        CASE WHEN b.available_quantity=0 THEN 'OUT OF STOCK' WHEN b.expiry_date<CURDATE() THEN 'EXPIRED'
        WHEN b.expiry_date<=CURDATE()+INTERVAL 3 DAY THEN 'CRITICAL'
        WHEN b.expiry_date<=CURDATE()+INTERVAL 7 DAY THEN 'WARNING' ELSE 'SAFE' END AS expiry_status
        FROM batches b JOIN products p ON p.product_id=b.product_id JOIN suppliers s ON s.supplier_id=b.supplier_id'''+where+''' ORDER BY b.expiry_date,b.received_date''', tuple(params))
    suppliers = fetchall('SELECT supplier_id,supplier_name FROM suppliers ORDER BY supplier_name')
    return jsonify({'batches':rows,'suppliers':suppliers})

@inventory_bp.get('/api/expiry-alerts')
def expiry_alerts():
    rows = fetchall('''SELECT * FROM expiry_alert_view
        WHERE expiry_status IN ('EXPIRED','CRITICAL','WARNING')
        ORDER BY days_remaining ASC''')
    return jsonify({'alerts':rows})
