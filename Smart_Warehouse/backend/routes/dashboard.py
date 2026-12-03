from flask import Blueprint, jsonify
from db import fetchall, fetchone

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.get('/api/dashboard')
def dashboard():
    stats = {
        'total_products': fetchone('SELECT COUNT(*) AS value FROM products')['value'],
        'total_suppliers': fetchone('SELECT COUNT(*) AS value FROM suppliers')['value'],
        'total_batches': fetchone('SELECT COUNT(*) AS value FROM batches')['value'],
        'total_inventory_quantity': fetchone('SELECT COALESCE(SUM(available_quantity),0) AS value FROM batches')['value'],
        'pending_orders': fetchone("SELECT COUNT(*) AS value FROM orders WHERE status='PENDING'")['value'],
        'completed_dispatches': fetchone("SELECT COUNT(*) AS value FROM dispatches")['value'],
        'total_damaged_stock': fetchone("SELECT COALESCE(SUM(quantity),0) AS value FROM wastage_logs WHERE wastage_type='DAMAGED'")['value'],
        'total_expired_stock': fetchone("SELECT COALESCE(SUM(quantity),0) AS value FROM wastage_logs WHERE wastage_type='EXPIRED'")['value'],
        'total_wastage_cost': fetchone('SELECT COALESCE(SUM(loss_value),0) AS value FROM wastage_logs')['value'],
    }
    distribution = fetchall('SELECT product_name, available_stock FROM inventory_summary_view ORDER BY available_stock DESC')
    supplier_wastage = fetchall('SELECT supplier_name, total_wasted, total_loss FROM supplier_wastage_view ORDER BY total_loss DESC')
    expiry_alerts = fetchall("SELECT * FROM expiry_alert_view WHERE expiry_status IN ('EXPIRED','CRITICAL','WARNING') ORDER BY days_remaining ASC LIMIT 20")
    dispatches = fetchall('SELECT * FROM dispatch_history_view ORDER BY dispatch_date DESC LIMIT 10')
    low_stock = fetchall("SELECT * FROM inventory_summary_view WHERE stock_status='LOW STOCK' ORDER BY available_stock ASC")
    return jsonify({'stats': stats, 'inventory_distribution': distribution, 'supplier_wastage': supplier_wastage, 'expiry_alerts': expiry_alerts, 'recent_dispatches': dispatches, 'low_stock': low_stock})

@dashboard_bp.get('/api/health')
def health():
    try:
        fetchone('SELECT 1 AS ok')
        return jsonify({'status': 'healthy', 'database': 'connected'})
    except Exception:
        return jsonify({'status': 'unhealthy', 'database': 'unavailable'}), 503
