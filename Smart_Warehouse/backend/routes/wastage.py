from flask import Blueprint, request, jsonify
from db import get_connection, fetchall
from utils.validators import positive_int

wastage_bp = Blueprint('wastage', __name__)

@wastage_bp.post('/api/defects')
def defects_post():
    data=request.get_json(silent=True) or {}
    try:
        batch_id=positive_int(data.get('batch_id'),'batch_id')
        quantity=positive_int(data.get('quantity'),'quantity')
        reason=(data.get('reason') or '').strip()
        if not reason: raise ValueError('reason is required')
    except ValueError as exc:
        return jsonify({'error':str(exc)}),400
    cn=get_connection(); cur=cn.cursor(dictionary=True)
    try:
        cur.execute('INSERT INTO defect_logs (batch_id,quantity,reason) VALUES (%s,%s,%s)',(batch_id,quantity,reason))
        defect_id=cur.lastrowid
        cn.commit()
        return jsonify({'message':'Damaged inventory recorded','defect_id':defect_id}),201
    except Exception as exc:
        cn.rollback()
        error_code = exc.args[0] if exc.args else None
        if error_code in (1062, 1452):  # MySQL error codes for duplicate entry and foreign key constraint
            return jsonify({'error': 'Invalid batch_id or quantity, or duplicate entry.'}), 400
        if error_code == 45000:  # Custom error code for trigger
            return jsonify({'error': 'Trigger error: check your input values.','details':exc.args}), 400
        raise
    finally:
        cur.close(); cn.close()

@wastage_bp.get('/api/wastage')
def wastage_get():
    logs=fetchall('''SELECT w.*,b.batch_code,p.product_name,p.unit_price,s.supplier_name
        FROM wastage_logs w JOIN batches b ON b.batch_id=w.batch_id
        JOIN products p ON p.product_id=b.product_id JOIN suppliers s ON s.supplier_id=b.supplier_id
        ORDER BY w.recorded_at DESC''')
    defects=fetchall('''SELECT d.*,b.batch_code,p.product_name
        FROM defect_logs d JOIN batches b ON b.batch_id=d.batch_id
        JOIN products p ON p.product_id=b.product_id ORDER BY d.reported_at DESC''')
    summary=fetchall('''SELECT wastage_type,SUM(quantity) AS quantity,SUM(loss_value) AS loss_value
        FROM wastage_logs GROUP BY wastage_type''')
    return jsonify({'logs':logs,'defects':defects,'summary':summary})

@wastage_bp.post('/api/expiry/process')
def process_expiry():
    cn=get_connection(); cur=cn.cursor()
    try:
        cur.callproc('process_expired_batches')
        cn.commit()
        return jsonify({'message':'Expired batch processing completed','affected':True})
    except Exception:
        cn.rollback(); raise
    finally:
        cur.close(); cn.close()
