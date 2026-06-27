# Sistema D'MIRO — Página web interactiva (Python)

Aplicación web hecha 100% en Python con **Streamlit**, basada en el modelo de
negocio y la base de datos relacional definidos en tu informe (Lab07) y tu
notebook (Lab08): 13 tablas — Cliente, InicioSesion, Producto, Oferta,
ProductosVencidos, Correo, StockInventario, Carrito, Pedido, DetallePedido,
Despacho, ComprobantePago y Reporte.

## Archivos del proyecto

| Archivo            | Qué hace                                                              |
| ------------------- | ---------------------------------------------------------------------- |
| `database.py`       | Crea la base de datos SQLite `dmiro.db` con las 13 tablas y los datos de ejemplo de tu notebook. Se ejecuta sola la primera vez. |
| `app.py`             | La página web interactiva (todas las pantallas y la lógica). |
| `requirements.txt`  | Librerías necesarias (`streamlit`, `pandas`).                         |

## Funcionalidades incluidas (mapeadas a tus casos de uso)

- **Dashboard / Reportería** (CU04): KPIs de pedidos, ventas, stock bajo el mínimo, gráficos.
- **Clientes** (CU01): listar, registrar, editar y eliminar clientes.
- **Productos / Maestro PT** (CU05): catálogo, ofertas vigentes, alta/edición/eliminación.
- **Nuevo Pedido** (CU03 carrito): armar el carrito, validar stock automáticamente (RF08), descontar inventario (RF09), generar el despacho y el comprobante de pago (RF15) al confirmar.
- **Historial de Pedidos** (CU02): filtrar por cliente/estado y ver el detalle.
- **Despacho y Trazabilidad** (RF11-RF13): cambiar el estado del pedido (registrado → en preparación → en tránsito → entregado).
- **Inventario** (CU07): resumen de stock, alertas de reposición, registrar entradas/salidas.
- **Productos por Vencer** (CU06): lotes próximos a vencer, alerta crítica (≤7 días) y envío simulado de correos.
- **Comprobantes de Pago**: boletas/facturas generadas automáticamente.

## Cómo correrla en tu computadora (recomendado para probarla ya)

1. Instala Python 3.10 o superior (de [python.org](https://www.python.org/downloads/) si no lo tienes).
2. Descarga los 3 archivos (`app.py`, `database.py`, `requirements.txt`) en una misma carpeta, por ejemplo `dmiro-web/`.
3. Abre una terminal (CMD/PowerShell en Windows, Terminal en Mac) dentro de esa carpeta y ejecuta:

   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```

4. Se abrirá automáticamente tu navegador en `http://localhost:8501` con la página funcionando. La base de datos `dmiro.db` se crea sola la primera vez, en la misma carpeta.

> Tip: si `pip` no se reconoce, usa `python -m pip install -r requirements.txt` y `python -m streamlit run app.py`.

## Cómo publicarla en internet gratis (para que otros la vean sin instalar nada)

La opción más simple y gratuita para un proyecto de Streamlit es **Streamlit Community Cloud**:

1. Sube los 3 archivos a un repositorio en GitHub (puede ser público o privado).
2. Entra a [share.streamlit.io](https://share.streamlit.io) con tu cuenta de GitHub.
3. Click en "New app", selecciona tu repositorio, la rama y el archivo principal (`app.py`).
4. Streamlit Cloud instala automáticamente lo que está en `requirements.txt` y te da una URL pública (algo como `https://dmiro-app.streamlit.app`) que puedes compartir con tu profesor o tu grupo.

Otras alternativas si prefieres otro entorno:
- **Replit** o **Google Colab + ngrok**: útiles para una demo rápida sin instalar nada localmente.
- **Render** o **Railway**: si más adelante quieres usar Flask en vez de Streamlit y necesitas más control sobre el servidor.

## Reiniciar los datos de ejemplo

En la barra lateral de la app hay un botón **"🔄 Reiniciar datos de ejemplo"** que borra `dmiro.db` y la vuelve a crear con los datos originales de tu notebook, por si quieres empezar de cero después de hacer pruebas.

## Notas

- Usa **SQLite** (no necesitas instalar ni configurar ningún servidor de base de datos aparte; el archivo `dmiro.db` se crea solo en la carpeta del proyecto).
- Todo el código está comentado y relacionado con los RF/RNF y CU de tu informe, para que sea fácil explicarlo en la sustentación.
- Si más adelante necesitas autenticación real de usuarios (login con roles Administrador/Cliente/Personal de almacén), eso requeriría una capa adicional (por ejemplo `streamlit-authenticator`); avísame si quieres que lo agreguemos.
