"""
app.py
------
Página web interactiva del sistema D'MIRO (ventas, inventario y despacho
de productos lácteos artesanales), construida 100% en Python con Streamlit.

Para correrla:
    pip install -r requirements.txt
    streamlit run app.py

Cubre los casos de uso definidos en el informe:
    CU01 Gestionar Cliente
    CU02 Navegar - Historial de pedidos
    CU03 Navegar - Administrar Carro de compras
    CU04 Mostrar reportería
    CU05 Gestionar maestro de PT (Productos Terminados)
    CU06 Notificar productos por vencer
    CU07 Gestionar inventario
"""

import sqlite3
from datetime import date, datetime

import pandas as pd
import streamlit as st

from database import DB_PATH, construir_base_datos

# ──────────────────────────────────────────────────────────────────────────
# Configuración general
# ──────────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="D'MIRO | Sistema de Ventas y Despacho", page_icon="🧀", layout="wide")

construir_base_datos()  # crea dmiro.db la primera vez que se ejecuta


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def run_query(sql: str, params: tuple = ()) -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query(sql, conn, params=params)


def run_execute(sql: str, params: tuple = ()) -> int:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid


def next_id(tabla: str, columna: str) -> int:
    df = run_query(f"SELECT COALESCE(MAX({columna}), 0) + 1 AS siguiente FROM {tabla}")
    return int(df["siguiente"].iloc[0])


# ──────────────────────────────────────────────────────────────────────────
# Barra lateral de navegación
# ──────────────────────────────────────────────────────────────────────────
st.sidebar.title("🧀 D'MIRO")
st.sidebar.caption("Sistema de ventas, inventario y despacho")

pagina = st.sidebar.radio(
    "Ir a:",
    [
        "📊 Dashboard / Reportería",
        "👥 Clientes",
        "📦 Productos (Maestro PT)",
        "🛒 Nuevo Pedido",
        "📋 Historial de Pedidos",
        "🚚 Despacho y Trazabilidad",
        "📥 Inventario",
        "⏰ Productos por Vencer",
        "🧾 Comprobantes de Pago",
    ],
)

st.sidebar.divider()
if st.sidebar.button("🔄 Reiniciar datos de ejemplo"):
    construir_base_datos(forzar=True)
    st.sidebar.success("Base de datos reiniciada con los datos originales.")
    st.rerun()

ESTADOS_PEDIDO = ["Registrado", "En preparación", "En tránsito", "Entregado", "Cancelado"]

# ──────────────────────────────────────────────────────────────────────────
# 📊 DASHBOARD / REPORTERÍA  (CU04)
# ──────────────────────────────────────────────────────────────────────────
if pagina == "📊 Dashboard / Reportería":
    st.title("📊 Dashboard general")
    st.caption("Resumen de ventas, pedidos pendientes e inventario en riesgo.")

    pedidos = run_query("SELECT * FROM Pedido")
    productos = run_query("SELECT * FROM Producto")
    vencimientos = run_query("SELECT * FROM ProductosVencidos")
    stock = run_query("""
        SELECT p.nombre, s.cantidad_disponible, s.minimo_requerido
        FROM StockInventario s JOIN Producto p ON p.id_producto = s.id_producto
    """)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Pedidos totales", len(pedidos))
    pendientes = pedidos[pedidos["estado"] != "Entregado"]
    col2.metric("Pedidos pendientes", len(pendientes))
    col3.metric("Ventas acumuladas (S/.)", f"{pedidos['monto_total'].sum():,.2f}")
    criticos = vencimientos[vencimientos["dias_x_vencer"] <= 7]
    col4.metric("Lotes por vencer (≤7 días)", len(criticos))

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Pedidos por estado")
        st.bar_chart(pedidos["estado"].value_counts())
    with c2:
        st.subheader("Stock disponible por producto")
        st.bar_chart(stock.set_index("nombre")["cantidad_disponible"])

    st.divider()
    st.subheader("⚠️ Productos con stock bajo el mínimo")
    bajo_stock = stock[stock["cantidad_disponible"] < stock["minimo_requerido"]]
    if bajo_stock.empty:
        st.success("Todos los productos están sobre su nivel mínimo de stock.")
    else:
        st.dataframe(bajo_stock, width='stretch', hide_index=True)

    st.subheader("📑 Reportes generados (histórico)")
    st.dataframe(run_query("SELECT * FROM Reporte ORDER BY fecha DESC"), width='stretch', hide_index=True)

# ──────────────────────────────────────────────────────────────────────────
# 👥 CLIENTES (CU01)
# ──────────────────────────────────────────────────────────────────────────
elif pagina == "👥 Clientes":
    st.title("👥 Gestión de clientes")

    tab_listar, tab_nuevo, tab_editar = st.tabs(["📋 Listar", "➕ Registrar", "✏️ Editar / Eliminar"])

    with tab_listar:
        st.dataframe(run_query("SELECT * FROM Cliente ORDER BY id_cliente"), width='stretch', hide_index=True)

    with tab_nuevo:
        with st.form("form_nuevo_cliente", clear_on_submit=True):
            c1, c2 = st.columns(2)
            nombre = c1.text_input("Nombre *")
            apellido = c2.text_input("Apellido *")
            empresa = st.text_input("Empresa *")
            tipo_cliente = st.selectbox("Tipo de cliente", ["Restaurante", "Minimarket", "Tienda Natural", "Mayorista", "Otro"])
            email = st.text_input("Email *")
            telefono = st.text_input("Teléfono")
            direccion = st.text_input("Dirección")
            enviado = st.form_submit_button("Guardar cliente")

            if enviado:
                if not (nombre and apellido and empresa and email):
                    st.error("Completa los campos obligatorios (*).")
                else:
                    try:
                        nuevo_id = next_id("Cliente", "id_cliente")
                        run_execute(
                            "INSERT INTO Cliente VALUES (?,?,?,?,?,?,?,?)",
                            (nuevo_id, nombre, apellido, empresa, tipo_cliente, email, telefono, direccion),
                        )
                        st.success(f"Cliente '{empresa}' registrado con ID {nuevo_id}.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("Ya existe un cliente con ese correo electrónico.")

    with tab_editar:
        clientes = run_query("SELECT * FROM Cliente ORDER BY id_cliente")
        if clientes.empty:
            st.info("No hay clientes registrados.")
        else:
            opciones = {f"{r.id_cliente} - {r.empresa}": r.id_cliente for r in clientes.itertuples()}
            seleccion = st.selectbox("Selecciona un cliente", list(opciones.keys()))
            cid = opciones[seleccion]
            row = clientes[clientes["id_cliente"] == cid].iloc[0]

            with st.form("form_editar_cliente"):
                c1, c2 = st.columns(2)
                nombre = c1.text_input("Nombre", row["nombre"])
                apellido = c2.text_input("Apellido", row["apellido"])
                empresa = st.text_input("Empresa", row["empresa"])
                telefono = st.text_input("Teléfono", row["telefono"] or "")
                direccion = st.text_input("Dirección", row["direccion"] or "")
                b1, b2 = st.columns(2)
                actualizar = b1.form_submit_button("💾 Actualizar")
                eliminar = b2.form_submit_button("🗑️ Eliminar cliente")

                if actualizar:
                    run_execute(
                        "UPDATE Cliente SET nombre=?, apellido=?, empresa=?, telefono=?, direccion=? WHERE id_cliente=?",
                        (nombre, apellido, empresa, telefono, direccion, cid),
                    )
                    st.success("Cliente actualizado.")
                    st.rerun()

                if eliminar:
                    try:
                        run_execute("DELETE FROM Cliente WHERE id_cliente=?", (cid,))
                        st.success("Cliente eliminado.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("No se puede eliminar: el cliente tiene pedidos o carritos asociados.")

# ──────────────────────────────────────────────────────────────────────────
# 📦 PRODUCTOS / MAESTRO PT (CU05)
# ──────────────────────────────────────────────────────────────────────────
elif pagina == "📦 Productos (Maestro PT)":
    st.title("📦 Maestro de productos terminados")

    tab_listar, tab_nuevo, tab_editar = st.tabs(["📋 Catálogo", "➕ Registrar", "✏️ Editar / Eliminar"])

    with tab_listar:
        st.dataframe(run_query("SELECT * FROM Producto ORDER BY id_producto"), width='stretch', hide_index=True)
        st.subheader("Ofertas vigentes")
        st.dataframe(
            run_query("""
                SELECT o.descripcion, p.nombre AS producto, o.descuento, o.fecha_inicio, o.fecha_fin
                FROM Oferta o JOIN Producto p ON p.id_producto = o.id_producto
            """),
            width='stretch', hide_index=True,
        )

    with tab_nuevo:
        with st.form("form_nuevo_producto", clear_on_submit=True):
            nombre = st.text_input("Nombre del producto *")
            descripcion = st.text_input("Descripción (ej. 1L, 500g)")
            categoria = st.selectbox("Categoría", ["Yogures", "Quesos", "Dulces", "Lácteos", "Otro"])
            precio = st.number_input("Precio unitario (S/.) *", min_value=0.0, step=0.10)
            lote = st.text_input("Lote")
            fecha_venc = st.date_input("Fecha de vencimiento", value=date.today())
            estado = st.selectbox("Estado", ["Disponible", "Agotado", "Descontinuado"])
            enviado = st.form_submit_button("Guardar producto")

            if enviado:
                if not nombre or precio <= 0:
                    st.error("Completa nombre y precio unitario.")
                else:
                    nuevo_id = next_id("Producto", "id_producto")
                    run_execute(
                        "INSERT INTO Producto VALUES (?,?,?,?,?,?,?,?)",
                        (nuevo_id, nombre, descripcion, categoria, precio, lote, str(fecha_venc), estado),
                    )
                    st.success(f"Producto '{nombre}' registrado con ID {nuevo_id}.")
                    st.rerun()

    with tab_editar:
        productos = run_query("SELECT * FROM Producto ORDER BY id_producto")
        if productos.empty:
            st.info("No hay productos registrados.")
        else:
            opciones = {f"{r.id_producto} - {r.nombre}": r.id_producto for r in productos.itertuples()}
            seleccion = st.selectbox("Selecciona un producto", list(opciones.keys()))
            pid = opciones[seleccion]
            row = productos[productos["id_producto"] == pid].iloc[0]

            with st.form("form_editar_producto"):
                nombre = st.text_input("Nombre", row["nombre"])
                precio = st.number_input("Precio unitario (S/.)", min_value=0.0, step=0.10, value=float(row["precio_unitario"]))
                estado = st.selectbox("Estado", ["Disponible", "Agotado", "Descontinuado"],
                                       index=["Disponible", "Agotado", "Descontinuado"].index(row["estado"]) if row["estado"] in ["Disponible", "Agotado", "Descontinuado"] else 0)
                b1, b2 = st.columns(2)
                actualizar = b1.form_submit_button("💾 Actualizar")
                eliminar = b2.form_submit_button("🗑️ Eliminar producto")

                if actualizar:
                    run_execute(
                        "UPDATE Producto SET nombre=?, precio_unitario=?, estado=? WHERE id_producto=?",
                        (nombre, precio, estado, pid),
                    )
                    st.success("Producto actualizado.")
                    st.rerun()

                if eliminar:
                    try:
                        run_execute("DELETE FROM Producto WHERE id_producto=?", (pid,))
                        st.success("Producto eliminado.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("No se puede eliminar: el producto tiene pedidos, stock u ofertas asociadas.")

# ──────────────────────────────────────────────────────────────────────────
# 🛒 NUEVO PEDIDO  (CU03 carrito + validación de stock RF08/RF09)
# ──────────────────────────────────────────────────────────────────────────
elif pagina == "🛒 Nuevo Pedido":
    st.title("🛒 Registrar nuevo pedido")

    clientes = run_query("SELECT * FROM Cliente ORDER BY empresa")
    productos = run_query("SELECT * FROM Producto WHERE estado = 'Disponible' ORDER BY nombre")

    if clientes.empty or productos.empty:
        st.warning("Necesitas al menos un cliente y un producto disponible para crear un pedido.")
    else:
        cliente_opciones = {f"{r.empresa} ({r.tipo_cliente})": r.id_cliente for r in clientes.itertuples()}
        cliente_label = st.selectbox("Cliente", list(cliente_opciones.keys()))
        id_cliente = cliente_opciones[cliente_label]

        metodo_pago = st.selectbox("Método de pago", ["Tarjeta", "Transferencia", "Yape/Plin"])
        metodo_map = {"Tarjeta": 1, "Transferencia": 2, "Yape/Plin": 3}

        if "carrito_temp" not in st.session_state:
            st.session_state.carrito_temp = []

        st.subheader("Agregar productos al carrito")
        c1, c2, c3 = st.columns([3, 1, 1])
        producto_opciones = {f"{r.nombre} - S/. {r.precio_unitario:.2f}": r.id_producto for r in productos.itertuples()}
        producto_label = c1.selectbox("Producto", list(producto_opciones.keys()))
        cantidad = c2.number_input("Cantidad", min_value=1, value=1, step=1)
        if c3.button("➕ Agregar al carrito"):
            id_producto = producto_opciones[producto_label]
            fila_prod = productos[productos["id_producto"] == id_producto].iloc[0]
            st.session_state.carrito_temp.append({
                "id_producto": int(id_producto),
                "nombre": fila_prod["nombre"],
                "precio_unitario": float(fila_prod["precio_unitario"]),
                "cantidad": int(cantidad),
            })

        if st.session_state.carrito_temp:
            st.subheader("🧺 Carrito actual")
            carrito_df = pd.DataFrame(st.session_state.carrito_temp)
            carrito_df["subtotal"] = carrito_df["precio_unitario"] * carrito_df["cantidad"]
            st.dataframe(carrito_df, width='stretch', hide_index=True)
            total = carrito_df["subtotal"].sum()
            st.metric("Total estimado", f"S/. {total:,.2f}")

            colA, colB = st.columns(2)
            if colA.button("🗑️ Vaciar carrito"):
                st.session_state.carrito_temp = []
                st.rerun()

            if colB.button("✅ Confirmar pedido"):
                # RF08: validar stock disponible antes de confirmar
                stock_actual = run_query("""
                    SELECT id_producto, SUM(CASE WHEN tipo_movimiento='Entrada' THEN cantidad_disponible
                                                  ELSE -cantidad_disponible END) AS disponible
                    FROM StockInventario GROUP BY id_producto
                """).set_index("id_producto")["disponible"].to_dict()

                errores = []
                for item in st.session_state.carrito_temp:
                    disponible = stock_actual.get(item["id_producto"], 0)
                    if item["cantidad"] > disponible:
                        errores.append(f"{item['nombre']}: stock disponible {disponible}, solicitado {item['cantidad']}")

                if errores:
                    st.error("No se pudo confirmar el pedido por falta de stock:\n- " + "\n- ".join(errores))
                else:
                    nuevo_pedido_id = next_id("Pedido", "id_pedido")
                    total_pedido = round(float(carrito_df["subtotal"].sum()), 2)
                    run_execute(
                        "INSERT INTO Pedido VALUES (?,?,?,?,?,?)",
                        (nuevo_pedido_id, int(id_cliente), str(date.today()), "Registrado",
                         total_pedido, metodo_map[metodo_pago]),
                    )
                    for item in st.session_state.carrito_temp:
                        nuevo_detalle_id = next_id("DetallePedido", "id_detalle_pedido")
                        subtotal = round(item["precio_unitario"] * item["cantidad"], 2)
                        run_execute(
                            "INSERT INTO DetallePedido VALUES (?,?,?,?,?,?)",
                            (nuevo_detalle_id, nuevo_pedido_id, item["id_producto"],
                             item["cantidad"], item["precio_unitario"], subtotal),
                        )
                        # RF09: descontar stock automáticamente (registrar salida)
                        nuevo_stock_id = next_id("StockInventario", "id_stock")
                        run_execute(
                            "INSERT INTO StockInventario VALUES (?,?,?,?,?,?,?,?)",
                            (nuevo_stock_id, item["id_producto"], item["cantidad"], 0, "A1",
                             str(date.today()), "Salida", item["precio_unitario"]),
                        )
                    # Despacho inicial (trazabilidad RF11-RF13)
                    nuevo_despacho_id = next_id("Despacho", "id_trazabilidad")
                    codigo = f"DM-2026-{nuevo_despacho_id:04d}"
                    run_execute(
                        "INSERT INTO Despacho VALUES (?,?,?,?,?,?)",
                        (nuevo_despacho_id, nuevo_pedido_id, "Pedido registrado",
                         str(datetime.now()), "Por asignar", codigo),
                    )
                    # Comprobante de pago automático (RF15)
                    monto_neto = round(total_pedido / 1.18, 2)
                    igv = round(total_pedido - monto_neto, 2)
                    nuevo_comp_id = next_id("ComprobantePago", "id_comprobante")
                    run_execute(
                        "INSERT INTO ComprobantePago VALUES (?,?,?,?,?,?,?,?,?)",
                        (nuevo_comp_id, nuevo_pedido_id, "Boleta", "B001", str(nuevo_comp_id).zfill(6),
                         str(date.today()), igv, monto_neto, total_pedido),
                    )
                    st.session_state.carrito_temp = []
                    st.success(
                        f"✅ Pedido #{nuevo_pedido_id} confirmado por S/. {total_pedido:,.2f}. "
                        f"Código de seguimiento: {codigo}."
                    )
                    st.balloons()

# ──────────────────────────────────────────────────────────────────────────
# 📋 HISTORIAL DE PEDIDOS  (CU02)
# ──────────────────────────────────────────────────────────────────────────
elif pagina == "📋 Historial de Pedidos":
    st.title("📋 Historial de pedidos")

    pedidos = run_query("""
        SELECT p.id_pedido, c.empresa, p.fecha_pedido, p.estado, p.monto_total
        FROM Pedido p JOIN Cliente c ON c.id_cliente = p.id_cliente
        ORDER BY p.fecha_pedido DESC
    """)

    c1, c2 = st.columns(2)
    filtro_cliente = c1.selectbox("Filtrar por cliente", ["Todos"] + sorted(pedidos["empresa"].unique().tolist()))
    filtro_estado = c2.selectbox("Filtrar por estado", ["Todos"] + ESTADOS_PEDIDO)

    filtrado = pedidos.copy()
    if filtro_cliente != "Todos":
        filtrado = filtrado[filtrado["empresa"] == filtro_cliente]
    if filtro_estado != "Todos":
        filtrado = filtrado[filtrado["estado"] == filtro_estado]

    st.dataframe(filtrado, width='stretch', hide_index=True)

    st.divider()
    st.subheader("🔎 Detalle de un pedido")
    if not pedidos.empty:
        id_pedido = st.selectbox("Selecciona el ID de pedido", pedidos["id_pedido"].tolist())
        detalle = run_query("""
            SELECT pr.nombre AS producto, dp.cantidad, dp.precio_unitario_venta, dp.subtotal
            FROM DetallePedido dp JOIN Producto pr ON pr.id_producto = dp.id_producto
            WHERE dp.id_pedido = ?
        """, (id_pedido,))
        st.dataframe(detalle, width='stretch', hide_index=True)

# ──────────────────────────────────────────────────────────────────────────
# 🚚 DESPACHO Y TRAZABILIDAD (RF11-RF13)
# ──────────────────────────────────────────────────────────────────────────
elif pagina == "🚚 Despacho y Trazabilidad":
    st.title("🚚 Despacho y trazabilidad de pedidos")

    despachos = run_query("""
        SELECT d.id_trazabilidad, p.id_pedido, c.empresa, d.estado, d.fecha_cambio_estado,
               d.responsable, d.codigo_seguimiento
        FROM Despacho d
        JOIN Pedido p ON p.id_pedido = d.id_pedido
        JOIN Cliente c ON c.id_cliente = p.id_cliente
        ORDER BY d.fecha_cambio_estado DESC
    """)
    st.dataframe(despachos, width='stretch', hide_index=True)

    st.divider()
    st.subheader("Actualizar estado de un despacho")
    if not despachos.empty:
        opciones = {
            f"#{r.id_trazabilidad} - Pedido {r.id_pedido} ({r.empresa})": r.id_trazabilidad
            for r in despachos.itertuples()
        }
        seleccion = st.selectbox("Selecciona el despacho", list(opciones.keys()))
        id_traz = opciones[seleccion]

        with st.form("form_estado_despacho"):
            nuevo_estado = st.selectbox(
                "Nuevo estado",
                ["Pedido registrado", "En preparación", "En tránsito", "Entregado"],
            )
            responsable = st.text_input("Responsable / repartidor")
            actualizar = st.form_submit_button("Actualizar estado")

            if actualizar:
                run_execute(
                    "UPDATE Despacho SET estado=?, fecha_cambio_estado=?, responsable=? WHERE id_trazabilidad=?",
                    (nuevo_estado, str(datetime.now()), responsable or "Por asignar", id_traz),
                )
                fila = despachos[despachos["id_trazabilidad"] == id_traz].iloc[0]
                estado_pedido_map = {
                    "Pedido registrado": "Registrado", "En preparación": "En preparación",
                    "En tránsito": "En tránsito", "Entregado": "Entregado",
                }
                run_execute(
                    "UPDATE Pedido SET estado=? WHERE id_pedido=?",
                    (estado_pedido_map[nuevo_estado], int(fila["id_pedido"])),
                )
                st.success("Estado de despacho actualizado.")
                st.rerun()

# ──────────────────────────────────────────────────────────────────────────
# 📥 INVENTARIO (CU07)
# ──────────────────────────────────────────────────────────────────────────
elif pagina == "📥 Inventario":
    st.title("📥 Control de inventario")

    tab_resumen, tab_movimiento = st.tabs(["📊 Resumen de stock", "➕ Registrar movimiento"])

    with tab_resumen:
        resumen = run_query("""
            SELECT pr.nombre AS producto,
                   SUM(CASE WHEN s.tipo_movimiento='Entrada' THEN s.cantidad_disponible ELSE -s.cantidad_disponible END) AS stock_actual,
                   MAX(s.minimo_requerido) AS minimo_requerido,
                   MAX(s.almacen) AS almacen
            FROM StockInventario s JOIN Producto pr ON pr.id_producto = s.id_producto
            GROUP BY pr.id_producto
        """)
        resumen["necesita_reposicion"] = resumen["stock_actual"] < resumen["minimo_requerido"]
        st.dataframe(resumen, width='stretch', hide_index=True)

        criticos = resumen[resumen["necesita_reposicion"]]
        if not criticos.empty:
            st.warning("⚠️ Productos que necesitan reposición: " + ", ".join(criticos["producto"]))

        st.subheader("Movimientos históricos")
        st.dataframe(
            run_query("""
                SELECT s.id_stock, pr.nombre AS producto, s.tipo_movimiento, s.cantidad_disponible,
                       s.almacen, s.fecha_actualizacion, s.costo_unitario
                FROM StockInventario s JOIN Producto pr ON pr.id_producto = s.id_producto
                ORDER BY s.fecha_actualizacion DESC
            """),
            width='stretch', hide_index=True,
        )

    with tab_movimiento:
        productos = run_query("SELECT * FROM Producto ORDER BY nombre")
        if productos.empty:
            st.info("Registra primero un producto.")
        else:
            with st.form("form_movimiento_stock", clear_on_submit=True):
                producto_opciones = {r.nombre: r.id_producto for r in productos.itertuples()}
                producto_label = st.selectbox("Producto", list(producto_opciones.keys()))
                tipo_mov = st.selectbox("Tipo de movimiento", ["Entrada", "Salida"])
                cantidad = st.number_input("Cantidad", min_value=1, value=1, step=1)
                minimo = st.number_input("Stock mínimo requerido", min_value=0, value=10, step=1)
                almacen = st.text_input("Almacén", value="A1")
                costo = st.number_input("Costo unitario (S/.)", min_value=0.0, step=0.10)
                enviado = st.form_submit_button("Registrar movimiento")

                if enviado:
                    nuevo_id = next_id("StockInventario", "id_stock")
                    run_execute(
                        "INSERT INTO StockInventario VALUES (?,?,?,?,?,?,?,?)",
                        (nuevo_id, producto_opciones[producto_label], int(cantidad), int(minimo),
                         almacen, str(date.today()), tipo_mov, costo),
                    )
                    st.success(f"Movimiento de {tipo_mov.lower()} registrado correctamente.")
                    st.rerun()

# ──────────────────────────────────────────────────────────────────────────
# ⏰ PRODUCTOS POR VENCER (CU06)
# ──────────────────────────────────────────────────────────────────────────
elif pagina == "⏰ Productos por Vencer":
    st.title("⏰ Notificación de productos por vencer")

    vencimientos = run_query("""
        SELECT pv.id_vencimiento, pr.nombre AS producto, pv.lote, pv.fecha_vencimiento,
               pv.dias_x_vencer, pv.estado_notificacion
        FROM ProductosVencidos pv JOIN Producto pr ON pr.id_producto = pv.id_producto
        ORDER BY pv.dias_x_vencer ASC
    """)

    def resaltar_criticos(fila):
        return ["background-color: #ffe0e0" if fila["dias_x_vencer"] <= 7 else "" for _ in fila]

    st.dataframe(vencimientos.style.apply(resaltar_criticos, axis=1), width='stretch', hide_index=True)

    criticos = vencimientos[vencimientos["dias_x_vencer"] <= 7]
    if not criticos.empty:
        st.error(f"🔴 {len(criticos)} lote(s) en estado crítico (vencen en 7 días o menos).")

    st.divider()
    st.subheader("📧 Correos de alerta generados")
    st.dataframe(
        run_query("SELECT destinatario, asunto, mensaje, estado_envio FROM Correo ORDER BY id_correo DESC"),
        width='stretch', hide_index=True,
    )

    st.subheader("Marcar notificación como enviada")
    pendientes = vencimientos[vencimientos["estado_notificacion"] == "Pendiente"]
    if pendientes.empty:
        st.info("No hay notificaciones pendientes.")
    else:
        opciones = {
            f"{r.producto} - Lote {r.lote} (vence {r.fecha_vencimiento})": r.id_vencimiento
            for r in pendientes.itertuples()
        }
        seleccion = st.selectbox("Lote pendiente", list(opciones.keys()))
        if st.button("✉️ Enviar notificación"):
            id_venc = opciones[seleccion]
            run_execute("UPDATE ProductosVencidos SET estado_notificacion='Enviada' WHERE id_vencimiento=?", (id_venc,))
            fila = vencimientos[vencimientos["id_vencimiento"] == id_venc].iloc[0]
            destinatario = "almacen@dmiro.pe" if fila["dias_x_vencer"] <= 7 else "gerencia@dmiro.pe"
            asunto = f"Alerta de vencimiento - {fila['producto']} (Lote {fila['lote']})"
            mensaje = f"El producto {fila['producto']}, lote {fila['lote']}, vence el {fila['fecha_vencimiento']} ({fila['dias_x_vencer']} días restantes)."
            run_execute(
                "INSERT INTO Correo VALUES (?,?,?,?,?,?,?)",
                (next_id("Correo", "id_correo"), destinatario, asunto, mensaje,
                 str(datetime.now()), "Enviado", id_venc),
            )
            st.success(f"Notificación enviada a {destinatario}.")
            st.rerun()

# ──────────────────────────────────────────────────────────────────────────
# 🧾 COMPROBANTES DE PAGO (RF15)
# ──────────────────────────────────────────────────────────────────────────
elif pagina == "🧾 Comprobantes de Pago":
    st.title("🧾 Comprobantes de pago emitidos")

    comprobantes = run_query("""
        SELECT cp.id_comprobante, c.empresa, cp.tipo_comprobante,
               cp.serie || '-' || cp.numero_correlativo AS numero,
               cp.fecha_emision, cp.monto_neto, cp.igv, cp.monto_total
        FROM ComprobantePago cp
        JOIN Pedido p ON p.id_pedido = cp.id_pedido
        JOIN Cliente c ON c.id_cliente = p.id_cliente
        ORDER BY cp.fecha_emision DESC
    """)
    st.dataframe(comprobantes, width='stretch', hide_index=True)

    if not comprobantes.empty:
        total_facturado = comprobantes["monto_total"].sum()
        st.metric("Total facturado", f"S/. {total_facturado:,.2f}")
