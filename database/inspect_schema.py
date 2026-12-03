from dotenv import dotenv_values
import mysql.connector as m

env = dotenv_values('../backend/.env')
db = env['DB_NAME']
cn = m.connect(host=env['DB_HOST'], port=int(env['DB_PORT']), user=env['DB_USER'], password=env['DB_PASSWORD'], database=db)
cur = cn.cursor(dictionary=True)

print('CHECKS')
cur.execute("SELECT tc.TABLE_NAME,cc.CONSTRAINT_NAME,cc.CHECK_CLAUSE FROM INFORMATION_SCHEMA.CHECK_CONSTRAINTS cc JOIN INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc ON cc.CONSTRAINT_SCHEMA=tc.CONSTRAINT_SCHEMA AND cc.CONSTRAINT_NAME=tc.CONSTRAINT_NAME WHERE cc.CONSTRAINT_SCHEMA=%s", (db,))
print(cur.fetchall())

print('COUNTS')
for table in ['suppliers','products','batches','orders','order_items','dispatches','defect_logs','wastage_logs']:
    cur.execute(f'Select COUNT(*) AS n FROM {table}')
    print(table, cur.fetchone()['n'])

print('DESCRIBE')
for table in ['suppliers','products','batches','orders','order_items','dispatches','defect_logs','wastage_logs']:
    cur.execute('DESCRIBE ' + table)
    print(table, cur.fetchall())

print('ROUTINE SQL')
cur.execute('SELECT ROUTINE_NAME,ROUTINE_DEFINITION FROM INFORMATION_SCHEMA.ROUTINES WHERE ROUTINE_SCHEMA=%s', (db,))
print(cur.fetchall())

cur.close()
cn.close()
