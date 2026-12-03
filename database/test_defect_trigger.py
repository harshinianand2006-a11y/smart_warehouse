from dotenv import dotenv_values
import mysql.connector as m

env=dotenv_values('../backend/.env')
cn=m.connect(host=env['DB_HOST'],port=int(env['DB_PORT']),user=env['DB_USER'],password=env['DB_PASSWORD'],database=env['DB_NAME'])
cur=cn.cursor(dictionary=True)
cur.execute('SELECT batch_id,available_quantity FROM batches WHERE batch_id=2')
before=cur.fetchone()
cur.execute('INSERT INTO defect_logs(batch_id,quantity,reason) VALUES(2,1,%s)',('__rollback_test__',))
defect_id=cur.lastrowid
cur.execute('SELECT available_quantity FROM batches WHERE batch_id=2')
after=cur.fetchone()
cur.execute('SELECT COUNT(*) AS n,COALESCE(SUM(quantity),0) AS q,COALESCE(SUM(loss_value),0) AS v FROM wastage_logs WHERE defect_id=%s',(defect_id,))
loss=cur.fetchone()
print({'before':before,'after':after,'wastage':loss})
cn.rollback()
cur.close();cn.close()
