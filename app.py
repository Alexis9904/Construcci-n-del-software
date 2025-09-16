from flask import Flask, request, jsonify, send_from_directory
import psycopg2
from datetime import datetime
from flask_cors import CORS # Importamos el módulo CORS

app = Flask(__name__)
CORS(app) # Activamos CORS para toda la aplicación

# ================== CONFIGURACIÓN BD ==================
DB_NAME = "inventario_db"
DB_USER = "postgres"
DB_PASSWORD = "1234"
DB_HOST = "localhost"
DB_PORT = "5432"

def get_conexion():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )

# ================== RUTAS PARA SERVIR ARCHIVOS HTML ==================
@app.route("/")
def serve_index():
    return send_from_directory("static", "index.html")

@app.route("/<path:filename>")
def serve_static(filename):
    return send_from_directory("static", filename)

# ================== REPUESTOS ==================
@app.route("/repuestos", methods=["GET"])
def get_repuestos():
    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre, marca, cantidad, precio FROM repuestos")
    datos = cursor.fetchall()
    conexion.close()
    return jsonify([
        {"id": r[0], "nombre": r[1], "marca": r[2], "cantidad": r[3], "precio": float(r[4])}
        for r in datos
    ])

@app.route("/repuestos", methods=["POST"])
def add_repuesto():
    data = request.json
    nombre = data.get("nombre")
    marca = data.get("marca")
    cantidad = data.get("cantidad")
    precio = data.get("precio")

    if not nombre or not cantidad or not precio:
        return jsonify({"error": "Faltan datos obligatorios"}), 400

    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO repuestos (nombre, marca, cantidad, precio) VALUES (%s, %s, %s, %s)",
        (nombre, marca, cantidad, precio)
    )
    conexion.commit()
    conexion.close()
    return jsonify({"mensaje": f"Repuesto {nombre} agregado correctamente"}), 201

# ================== VENTAS ==================
@app.route("/ventas", methods=["POST"])
def registrar_venta():
    data = request.json
    cliente = data.get("cliente")
    repuesto = data.get("repuesto")
    precio = data.get("precio")
    cantidad = data.get("cantidad")
    comentario = data.get("comentario", "")

    if not cliente or not repuesto or not precio or not cantidad:
        return jsonify({"error": "Faltan datos para la venta"}), 400

    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO ventas (cliente, repuesto, precio, cantidad, comentario) VALUES (%s, %s, %s, %s, %s)",
        (cliente, repuesto, precio, cantidad, comentario)
    )
    conexion.commit()
    conexion.close()
    return jsonify({"mensaje": "Venta registrada correctamente"}), 201

# ================== ALERTAS ==================
@app.route("/alertas", methods=["POST"])
def crear_alerta():
    data = request.json
    repuesto = data.get("repuesto")
    estado = data.get("estado", "Bajo stock")
    fecha = datetime.now().date()

    if not repuesto:
        return jsonify({"error": "Falta el nombre del repuesto"}), 400

    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO alertas (repuesto, fecha, comentario, estado) VALUES (%s, %s, %s, %s)",
        (repuesto, fecha, estado, estado)
    )
    conexion.commit()
    conexion.close()
    return jsonify({"mensaje": f"Alerta creada para {repuesto}"}), 201

# ================== PROVEEDORES ==================
@app.route("/proveedores", methods=["GET"])
def get_proveedores():
    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre, contacto FROM proveedores")
    datos = cursor.fetchall()
    conexion.close()
    return jsonify([
        {"id": r[0], "nombre": r[1], "contacto": r[2]} for r in datos
    ])

@app.route("/proveedores", methods=["POST"])
def add_proveedor():
    data = request.json
    nombre = data.get("nombre")
    contacto = data.get("contacto")

    if not nombre:
        return jsonify({"error": "El nombre del proveedor es obligatorio"}), 400

    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO proveedores (nombre, contacto) VALUES (%s, %s)",
        (nombre, contacto)
    )
    conexion.commit()
    conexion.close()
    return jsonify({"mensaje": f"Proveedor {nombre} agregado correctamente"}), 201

# ================== INVENTARIO ==================
@app.route("/inventario", methods=["GET"])
def revisar_stock():
    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre, marca, cantidad, precio FROM repuestos")
    datos = cursor.fetchall()
    conexion.close()
    return jsonify([
        {"id": r[0], "nombre": r[1], "marca": r[2], "cantidad": r[3], "precio": float(r[4])}
        for r in datos
    ])

# ================== CONTABILIDAD ==================
@app.route("/contabilidad", methods=["POST"])
def registrar_contabilidad():
    data = request.json
    factura = data.get("factura")
    recibo = data.get("recibo")
    estado_cuenta = data.get("estado_cuenta")
    reporte = data.get("reporte")

    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO contabilidad (factura, recibo, estado_cuenta, reporte) VALUES (%s, %s, %s, %s)",
        (factura, recibo, estado_cuenta, reporte)
    )
    conexion.commit()
    conexion.close()
    return jsonify({"mensaje": "Registro contable agregado correctamente"}), 201

@app.route("/contabilidad", methods=["GET"])
def get_contabilidad():
    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM contabilidad")
    datos = cursor.fetchall()
    conexion.close()
    return jsonify([
        {"id": r[0], "factura": r[1], "recibo": r[2], "estado_cuenta": r[3], "reporte": r[4]}
        for r in datos
    ])

@app.route("/contabilidad/reportes", methods=["GET"])
def cantidad_reportes():
    conexion = get_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT COUNT(*) FROM contabilidad")
    cantidad = cursor.fetchone()[0]
    conexion.close()
    return jsonify({"cantidad_reportes": cantidad})

@app.route("/contabilidad/ajustes", methods=["POST"])
def ajustes():
    return jsonify({"mensaje": "Revisión de ajustes completada"})

@app.route("/contabilidad/alerta", methods=["POST"])
def alerta_balance():
    return jsonify({"mensaje": "¡Alerta de balance general creada!"})

# ================== MAIN ==================
if __name__ == "__main__":
    app.run(debug=True)