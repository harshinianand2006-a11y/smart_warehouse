from db import fetchall

class InventoryService:
    @staticmethod
    def stock_for_product(product_id):
        return fetchall('''SELECT b.batch_id,b.batch_code,b.available_quantity,b.expiry_date,b.received_date
            FROM batches b WHERE b.product_id=%s AND b.available_quantity>0
            AND b.expiry_date>=CURDATE() ORDER BY b.received_date ASC,b.batch_id ASC''',(product_id,))
