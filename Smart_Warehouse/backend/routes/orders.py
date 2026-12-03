from flask import Blueprint, request, jsonify
from db import get_connection, fetchall, fetchone
from utils.validators import positive_int, required_text

orders_bp = Blueprint('orders', __name__)

@orders_bp.get('/api/orders')
def orders_get():
    status=request.args.get('status','').strip()
    params=(); where=''
    if status:
        where=' WHERE o.status=%s'; params=(status,)
    rows=fetchall('''SELECT o.*,
        JSON_ARRAYAGG(JSON_OBJECT('order_item_id',oi.order_item_id,'product_id',oi.product_id,
        'product_name',p.product_name,'quantity',oi.quantity,
        'dispatched_quantity',COALESCE((SELECT SUM(d.quantity) FROM dispatches d WHERE d.order_item_id=oi.order_item_id),0))) AS items
        FROM orders o JOIN order_items oi ON oi.order_id=o.order_id JOIN products p ON p.product_id=oi.product_id'''+where+''' GROUP BY o.order_id,o.customer_name,o.order_date,o.status ORDER BY o.order_date DESC''',params)
    return jsonify({'orders':rows})

@orders_bp.post('/api/orders')
def orders_post():
    data=request.get_json(silent=True) or {}
    try:
        customer=required_text(data.get('customer_name'),'customer_name')
        items=data.get('items')
        if not isinstance(items,list) or not items:
            raise ValueError('items must contain at least one order item')
        clean=[]
        for item in items:
            clean.append((positive_int(item.get('product_id'),'product_id'),positive_int(item.get('quantity'),'quantity')))
    except ValueError as exc:
        return jsonify({'error':str(exc)}),400
    cn=get_connection(); cur=cn.cursor(dictionary=True)
    try:
        cur.execute('INSERT INTO orders (customer_name,status) VALUES (%s,%s)',(customer,'PENDING'))
        order_id=cur.lastrowid
        for product_id,quantity in clean:
            cur.execute('SELECT product_id FROM products WHERE product_id=%s',(product_id,))
            if not cur.fetchone(): raise ValueError('Product not found')
            cur.execute('INSERT INTO order_items (order_id,product_id,quantity) VALUES (%s,%s,%s)',(order_id,product_id,quantity))
        cn.commit()
        return jsonify({'message':'Order created','order_id':order_id}),201
    except Exception:
        cn.rollback(); raise
    finally:
        cur.close(); cn.close()
