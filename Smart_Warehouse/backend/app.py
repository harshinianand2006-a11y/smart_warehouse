from flask import Flask, jsonify
from flask_cors import CORS
from mysql.connector import Error

from config import Config
from routes.dashboard import dashboard_bp
from routes.products import products_bp
from routes.suppliers import suppliers_bp
from routes.inventory import inventory_bp
from routes.orders import orders_bp
from routes.dispatch import dispatch_bp
from routes.wastage import wastage_bp

app=Flask(__name__)
app.config.from_object(Config)
CORS(app)

for blueprint in (dashboard_bp,products_bp,suppliers_bp,inventory_bp,orders_bp,dispatch_bp,wastage_bp):
    app.register_blueprint(blueprint)

@app.errorhandler(Error)
def database_error(_exc):
    return jsonify({'error':'Database operation failed'}),500

@app.errorhandler(ValueError)
def value_error(exc):
    return jsonify({'error':str(exc)}),400

@app.errorhandler(Exception)
def unhandled_error(_exc):
    return jsonify({'error':'An unexpected server error occurred'}),500

if __name__=='__main__':
    app.run(host='0.0.0.0',port=5000,debug=False)
