USE smart_warehouse;

-- Schema and constraints
SHOW TABLES;
DESCRIBE batches;
SELECT TABLE_NAME,COLUMN_NAME,CONSTRAINT_NAME FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA='smart_warehouse';
SELECT TABLE_NAME,CONSTRAINT_NAME,CHECK_CLAUSE FROM INFORMATION_SCHEMA.CHECK_CONSTRAINTS cc JOIN INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc ON cc.CONSTRAINT_SCHEMA=tc.CONSTRAINT_SCHEMA AND cc.CONSTRAINT_NAME=tc.CONSTRAINT_NAME WHERE cc.CONSTRAINT_SCHEMA='smart_warehouse';

-- Database objects
SHOW FULL TABLES WHERE Table_type='VIEW';
SHOW PROCEDURE STATUS WHERE Db='smart_warehouse';
SHOW TRIGGERS;
SELECT TABLE_NAME,INDEX_NAME,COLUMN_NAME FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA='smart_warehouse' ORDER BY TABLE_NAME,INDEX_NAME,SEQ_IN_INDEX;

-- Dashboard statistics
SELECT COUNT(*) AS total_products FROM products;
SELECT COUNT(*) AS total_suppliers FROM suppliers;
SELECT COUNT(*) AS total_batches FROM batches;
SELECT COALESCE(SUM(available_quantity),0) AS total_inventory FROM batches;
SELECT COUNT(*) AS pending_orders FROM orders WHERE status='PENDING';
SELECT COUNT(*) AS dispatch_records FROM dispatches;
SELECT COALESCE(SUM(quantity),0) AS damaged_stock FROM wastage_logs WHERE wastage_type='DAMAGED';
SELECT COALESCE(SUM(quantity),0) AS expired_stock FROM wastage_logs WHERE wastage_type='EXPIRED';
SELECT COALESCE(SUM(loss_value),0) AS wastage_cost FROM wastage_logs;

-- Joins, aggregation, nested query and window function
SELECT * FROM inventory_summary_view;
SELECT * FROM expiry_alert_view ORDER BY days_remaining;
SELECT * FROM supplier_wastage_view;
SELECT s.supplier_name,SUM(w.loss_value) AS loss FROM suppliers s JOIN batches b ON b.supplier_id=s.supplier_id JOIN wastage_logs w ON w.batch_id=b.batch_id GROUP BY s.supplier_id,s.supplier_name HAVING loss>0;
SELECT batch_id,batch_code,available_quantity,RANK() OVER (ORDER BY available_quantity DESC) AS stock_rank FROM batches;

-- Safe read-only FIFO preview
SELECT b.batch_id,b.batch_code,b.available_quantity,b.received_date FROM batches b JOIN order_items oi ON oi.product_id=b.product_id WHERE oi.order_item_id=2 AND b.available_quantity>0 AND b.expiry_date>=CURDATE() ORDER BY b.received_date,b.batch_id;

-- Dispatch procedure: execute only with an actual remaining order item
-- CALL dispatch_fifo(2);
-- Expiry procedure: processes only expired batches and changes inventory
-- CALL process_expired_batches();
