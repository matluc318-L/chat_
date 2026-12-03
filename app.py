import os
import sqlite3
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from init_db import crear_bd

load_dotenv()

# Garantiza que la BD exista al desplegar en Render
if not os.path.exists("dlustore.db"):
    crear_bd()

app = Flask(__name__, static_folder="static")

project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

AGENTS = {
    "agente1": os.environ["AGENT_1_NAME"],
    "agente2": os.environ["AGENT_2_NAME"]
}

def get_db_connection():
    conn = sqlite3.connect("dlustore.db", timeout=5)
    conn.row_factory = sqlite3.Row
    return conn

# --- ENDPOINTS DE DATOS EXTERNOS (SOLO LECTURA + CONSULTAS PARAMETRIZADAS) ---

@app.get("/api/productos")
def consultar_productos():
    busqueda = request.args.get("q", "").strip()
    try:
        conn = get_db_connection()
        if busqueda:
            # Consulta SQL parametrizada (previene SQL Injection)
            patron = f"%{busqueda}%"
            filas = conn.execute(
                "SELECT sku, nombre, categoria, precio_soles, stock, ubicacion "
                "FROM productos WHERE nombre LIKE ? OR categoria LIKE ? OR sku LIKE ?",
                (patron, patron, patron)
            ).fetchall()
        else:
            filas = conn.execute(
                "SELECT sku, nombre, categoria, precio_soles, stock, ubicacion FROM productos"
            ).fetchall()
        conn.close()

        resultados = [dict(f) for f in filas]
        return jsonify({
            "total": len(resultados),
            "productos": resultados
        })
    except sqlite3.Error:
        app.logger.exception("Error de lectura en base de datos")
        return jsonify({
            "error": "Base de datos temporalmente no disponible. No inventar precios ni stock."
        }), 503

@app.get("/api/garantias/<ticket_rma>")
def consultar_garantia(ticket_rma):
    try:
        conn = get_db_connection()
        # Consulta SQL parametrizada
        fila = conn.execute(
            "SELECT ticket_rma, cliente, producto, estado, observacion "
            "FROM garantias WHERE UPPER(ticket_rma) = UPPER(?)",
            (ticket_rma.strip(),)
        ).fetchone()
        conn.close()

        if not fila:
            return jsonify({"encontrado": False, "mensaje": "Ticket RMA no encontrado en el sistema."}), 404
        return jsonify({"encontrado": True, "garantia": dict(fila)})
    except sqlite3.Error:
        app.logger.exception("Error al consultar garantía")
        return jsonify({
            "error": "Base de datos temporalmente no disponible."
        }), 503

# --- ENDPOINT PARA ACTUALIZAR UN REGISTRO (PARA LA ACTIVIDAD 9 DE DEMOSTRACIÓN) ---
# Nota: En producción real esto iría protegido; aquí sirve para probar el cambio en vivo
@app.post("/api/admin/actualizar-stock")
def actualizar_stock_demo():
    data = request.get_json(silent=True) or {}
    sku = data.get("sku", "").strip()
    nuevo_stock = data.get("stock")
    nuevo_precio = data.get("precio_soles")

    if not sku or nuevo_stock is None or nuevo_precio is None:
        return jsonify({"error": "Faltan parámetros: sku, stock, precio_soles"}), 400

    try:
        conn = get_db_connection()
        cur = conn.execute(
            "UPDATE productos SET stock = ?, precio_soles = ? WHERE sku = ?",
            (int(nuevo_stock), float(nuevo_precio), sku)
        )
        conn.commit()
        conn.close()
        if cur.rowcount == 0:
            return jsonify({"error": "SKU no encontrado"}), 404
        return jsonify({"mensaje": f"SKU {sku} actualizado: stock={nuevo_stock}, precio=S/ {nuevo_precio}"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- INTERFAZ Y CHAT CON MICROSOFT FOUNDRY ---

@app.get("/")
def inicio():
    return app.send_static_file("index.html")

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    agent_key = data.get("agent")
    message = data.get("message")

    if agent_key not in AGENTS:
        return jsonify({"error": "Agente no válido"}), 400
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Mensaje no válido"}), 400

    try:
        client = project.get_openai_client(
            agent_name=AGENTS[agent_key],
            default_headers={"Accept-Encoding": "identity"}
        )
        response = client.responses.create(
            input=message.strip()
        )
        return jsonify({
            "reply": response.output_text or "Sin respuesta"
        })
    except Exception:
        app.logger.exception("Error al consultar Foundry")
        return jsonify({
            "error": "No se pudo consultar el agente en Microsoft Foundry"
        }), 502

if __name__ == "__main__":
    app.run(debug=False)