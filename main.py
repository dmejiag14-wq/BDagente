# main.py
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
import psycopg2, requests, os, json, re
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles

# Cargar variables de entorno
load_dotenv()

app = FastAPI(title="Agente Inteligente de Base de Datos")

# Configuración de base de datos
DB_CONFIG = {
    "host": "localhost",
    "database": "tienda",
    "user": "postgres",
    "password": "1234",
    "port": "5433"
}

# Configuración del modelo Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.1-8b-instant"


def conectar_db():
    """Conecta con la base de datos."""
    return psycopg2.connect(**DB_CONFIG)


@app.get("/", response_class=HTMLResponse)
def home():
    """Interfaz HTML con estilo personalizado."""
    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Agente Inteligente de Base de Datos</title>
      <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
      <style>
        body {
          margin: 0;
          background: linear-gradient(120deg, #0d6efd, #6610f2, #198754);
          background-size: 400% 400%;
          animation: moverFondo 10s ease infinite;
          color: #fff;
          font-family: 'Segoe UI', sans-serif;
        }
        @keyframes moverFondo {
          0% {background-position: 0% 50%;}
          50% {background-position: 100% 50%;}
          100% {background-position: 0% 50%;}
        }
        .container {
          max-width: 900px;
          padding-top: 40px;
        }
        .card {
          background: rgba(255, 255, 255, 0.10);
          border: 1px solid rgba(255, 255, 255, 0.25);
          border-radius: 20px;
          backdrop-filter: blur(8px);
          color: #fff;
        }
        input {
          background-color: #fff;
          border: none;
          border-radius: 10px;
          padding: 12px;
          font-size: 1rem;
        }
        #btnConsultar {
          background: linear-gradient(90deg, #0dcaf0, #0d6efd);
          border: none;
          font-weight: bold;
          transition: 0.3s;
        }
        #btnConsultar:hover {
          transform: scale(1.05);
          background: linear-gradient(90deg, #6610f2, #198754);
        }
        .historial {
          background-color: rgba(255,255,255,0.08);
          padding: 10px;
          border-radius: 15px;
          max-height: 250px;
          overflow-y: auto;
        }
        .historial-item {
          background-color: rgba(255,255,255,0.15);
          padding: 8px 10px;
          margin-bottom: 6px;
          border-radius: 10px;
          cursor: pointer;
          transition: all 0.2s ease;
        }
        .historial-item:hover {
          background-color: rgba(13,110,253,0.4);
        }
        .titulo {
          text-align: center;
          margin-bottom: 15px;
        }
        img.logo {
          display: block;
          margin: 0 auto 15px;
          width: 120px;
        }
      </style>
    </head>
    <body>
      <div class="container">
        <img src="/logo_umg.png" alt="Logo Universidad Mariano Gálvez" class="logo">
        <h1 class="titulo">Agente Inteligente de Base de Datos</h1>
        <div class="card p-4 shadow-lg">
          <div class="mb-3">
            <input id="pregunta" type="text" class="form-control" placeholder="Ejemplo: mostrar los clientes de ciudad Guatemala">
          </div>
          <button id="btnConsultar" class="btn btn-primary w-100 mb-3">Enviar</button>
          <div id="resultado" class="mt-3"></div>
        </div>

        <div class="mt-4">
          <h4>Historial de consultas</h4>
          <div id="historial" class="historial"></div>
        </div>
      </div>

      <script>
      let historial = [];

      const preguntaInput = document.getElementById("pregunta");
      const resultadoDiv = document.getElementById("resultado");
      const historialDiv = document.getElementById("historial");
      const btn = document.getElementById("btnConsultar");

      btn.addEventListener("click", hacerConsulta);
      preguntaInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") hacerConsulta();
      });

      async function hacerConsulta() {
        const q = preguntaInput.value.trim();
        if (!q) return;

        resultadoDiv.innerHTML = "<p><em>Procesando consulta...</em></p>";

        try {
          const res = await fetch(`/consultar?q=${encodeURIComponent(q)}`, { method: "POST" });
          const data = await res.json();

          if (!res.ok) throw new Error(data.detail || "Error en la consulta");

          historial.unshift(q);
          actualizarHistorial();

          let html = `<div class='alert alert-info'><strong>Consulta SQL generada:</strong><br>${data.consulta_sql}</div>`;
          if (data.explicacion) html += `<p>${data.explicacion}</p>`;

          if (data.resultados && data.resultados.length > 0) {
            const cols = Object.keys(data.resultados[0]);
            html += "<table class='table table-striped table-dark table-hover'><thead><tr>";
            cols.forEach(c => html += `<th>${c}</th>`);
            html += "</tr></thead><tbody>";
            data.resultados.forEach(row => {
              html += "<tr>";
              cols.forEach(c => html += `<td>${row[c]}</td>`);
              html += "</tr>";
            });
            html += "</tbody></table>";
          } else {
            html += "<p>✅ Operación realizada correctamente.</p>";
          }

          resultadoDiv.innerHTML = html;
        } catch (err) {
          resultadoDiv.innerHTML = `<div class='alert alert-danger'>❌ ${err.message}</div>`;
        }
      }

      function actualizarHistorial() {
        historialDiv.innerHTML = "";
        historial.slice(0, 10).forEach(item => {
          const div = document.createElement("div");
          div.className = "historial-item";
          div.textContent = item;
          div.onclick = () => {
            preguntaInput.value = item;
            hacerConsulta();
          };
          historialDiv.appendChild(div);
        });
      }
      </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html)


@app.post("/consultar")
def consultar(q: str):
    """Traduce lenguaje natural a SQL y ejecuta la consulta."""
    try:
        if not GROQ_API_KEY:
            raise HTTPException(status_code=500, detail="Falta la clave GROQ_API_KEY")

        prompt = f"""
Convierte esta instrucción en una consulta SQL válida para PostgreSQL.
Puede ser SELECT, INSERT, UPDATE o DELETE.

Tablas disponibles:
- productos(id, nombre, categoria, precio)
- clientes(id, nombre, ciudad)
- compras(id, cliente_id, producto_id, fecha)
- proveedores(id, nombre)
- empleados(id, nombre, puesto, salario)
- ventas(id, producto_id, cantidad, total, fecha)

Devuelve un JSON con este formato:
{{"sql":"<consulta_sql>", "explicacion":"<explicacion_humana>"}}

Instrucción: "{q}"
"""

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": MODEL_NAME,
            "messages": [
                {"role": "system", "content": "Eres un experto en SQL para PostgreSQL. Responde solo JSON válido."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3
        }

        resp = requests.post(GROQ_API_URL, headers=headers, json=payload)
        if resp.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Error Groq: {resp.text}")

        content = resp.json()["choices"][0]["message"]["content"]
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise HTTPException(status_code=500, detail="Groq no devolvió JSON válido")

        data = json.loads(match.group(0))
        sql_query = data.get("sql", "")
        explicacion = data.get("explicacion", "")

        conn = conectar_db()
        cur = conn.cursor()

        sql_lower = sql_query.strip().lower()
        if sql_lower.startswith("select"):
            cur.execute(sql_query)
            rows = cur.fetchall()
            cols = [desc[0] for desc in cur.description]
            resultados = [dict(zip(cols, r)) for r in rows]
        else:
            cur.execute(sql_query)
            conn.commit()
            resultados = [{"mensaje": "Operación ejecutada correctamente"}]

        cur.close()
        conn.close()

        return {
            "pregunta": q,
            "consulta_sql": sql_query,
            "explicacion": explicacion,
            "resultados": resultados
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Permite mostrar archivos estáticos (como logo_umg.png)
app.mount("/", StaticFiles(directory=".", html=True), name="static")
