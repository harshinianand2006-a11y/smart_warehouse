from flask import Blueprint, request, jsonify
from db import get_connection, fetchall

dispatch_bp=Blueprint('dispatch',__name__)

@dispatch_bp.post('/api/dispatch')
def dispatch_post():
    data=request.get_json(silent=True) or {}
    try:
        order_item_id=int(data.get('order_item_id'))
        if order_item_id<=0: raise ValueError
    except (TypeError,ValueError):
        return jsonify({'error':'order_item_id must be a positive integer'}),400
    cn=get_connection(); cur=cn.cursor(dictionary=True)
    try:
        cur.execute('''SELECT oi.order_item_id,oi.order_id,oi.product_id,oi.quantity,p.product_name,
            o.customer_name,o.status,
            COALESCE((SELECT SUM(quantity) FROM dispatches WHERE order_item_id=oi.order_item_id),0) AS dispatched_quantity
            FROM order_items oi JOIN products p ON p.product_id=oi.product_id JOIN orders o ON o.order_id=oi.order_id
            WHERE oi.order_item_id=%s FOR UPDATE''',(order_item_id,))
        item=cur.fetchone()
        if not item:
            return jsonify({'error':'Order item not found'}),404
        if item['status']=='DISPATCHED':
            return jsonify({'error':'Order item already fully dispatched'}),409
        cur.callproc('dispatch_fifo',(order_item_id,))
        cn.commit()
        cur.execute('''SELECT d.dispatch_id,d.quantity,d.dispatch_date,b.batch_id,b.batch_code,b.received_date
            FROM dispatches d JOIN batches b ON b.batch_id=d.batch_id
            WHERE d.order_item_id=%s ORDER BY d.dispatch_date,d.dispatch_id''',(order_item_id,))
        batches=cur.fetchall()
        return jsonify({'message':'FIFO dispatch completed','order_item_id':order_item_id,'batches_used':batches}),200
    except Exception as exc:
        cn.rollback()
        message=getattr(exc,'msg',None) or str(exc)
        if 'Insufficient eligible inventory' in message:
            return jsonify({'error':'Insufficient eligible inventory'}),409
        if 'already fully dispatched' in message:
            return jsonify({'error':'Order item already fully dispatched'}),409
        return jsonify({'error':message if len(message)<180 else 'Dispatch could not be completed'}),400
    finally:
        cur.close(); cn.close()

@dispatch_bp.get('/api/dispatches')
def dispatches_get():
    rows=fetchall('SELECT * FROM dispatch_history_view ORDER BY dispatch_date DESC')
    return jsonify({'dispatches':rows})
