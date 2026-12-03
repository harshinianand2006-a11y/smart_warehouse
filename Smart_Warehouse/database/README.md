# Database Compatibility Report

The application inspected the live `smart_warehouse` database and uses these existing objects:

- Tables: suppliers, products, batches, orders, order_items, dispatches, defect_logs, wastage_logs
- Views: inventory_summary_view, expiry_alert_view, supplier_wastage_view, dispatch_history_view
- Procedures: dispatch_fifo, process_expired_batches
- Triggers: check_damaged_stock, record_damaged_wastage, check_defect_stock, deduct_damaged_stock

The backend calls `dispatch_fifo` for FIFO dispatch and `process_expired_batches` for expiry processing. It does not calculate FIFO or deduct stock in Python. Defect inserts rely on existing database triggers and do not deduct stock again in Python.

## Existing database issue

The live database currently contains duplicate defect triggers:
- `record_damaged_wastage` and `deduct_damaged_stock` both update batch stock and insert wastage records.
- A rolled-back test against a stocked batch showed the stock deducted twice and two wastage records created.

This project does not create or modify triggers. Database administrator review is required to retain only one validation trigger and one stock/wastage trigger.
