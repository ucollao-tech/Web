"""
database.py
------------
Crea y llena la base de datos 'dmiro.db' (SQLite) del proyecto D'MIRO,
con las 13 tablas y relaciones definidas en el Lab08 (Cliente, InicioSesion,
Producto, Oferta, ProductosVencidos, Correo, StockInventario, Carrito,
Pedido, DetallePedido, Despacho, ComprobantePago, Reporte).

Este script se ejecuta automáticamente la primera vez que se abre la
página web (app.py) si el archivo dmiro.db no existe todavía.
"""

import sqlite3
from datetime import date, datetime
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dmiro.db")

TABLES_ORDER = [
    "Reporte", "ComprobantePago", "Despacho", "DetallePedido", "Pedido",
    "Carrito", "StockInventario", "Correo", "ProductosVencidos",
    "Oferta", "Producto", "InicioSesion", "Cliente",
]


def crear_esquema(cur: sqlite3.Cursor) -> None:
    """Crea las 13 tablas con sus llaves primarias y foráneas."""
    for t in TABLES_ORDER:
        cur.execute(f"DROP TABLE IF EXISTS {t}")

    cur.execute("""
        CREATE TABLE Cliente (
            id_cliente INTEGER PRIMARY KEY,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            empresa TEXT NOT NULL,
            tipo_cliente TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            telefono TEXT,
            direccion TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE InicioSesion (
            id_usuario TEXT PRIMARY KEY,
            contrasena TEXT NOT NULL,
            fecha_act TEXT NOT NULL,
            tipo TEXT NOT NULL,
            id_cliente INTEGER NOT NULL,
            FOREIGN KEY (id_cliente) REFERENCES Cliente(id_cliente)
        )
    """)

    cur.execute("""
        CREATE TABLE Producto (
            id_producto INTEGER PRIMARY KEY,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            categoria TEXT,
            precio_unitario REAL NOT NULL,
            lote TEXT,
            fecha_vencimiento TEXT,
            estado TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE Oferta (
            id_oferta INTEGER PRIMARY KEY,
            descripcion TEXT,
            descuento REAL,
            fecha_inicio TEXT,
            fecha_fin TEXT,
            id_producto INTEGER NOT NULL,
            FOREIGN KEY (id_producto) REFERENCES Producto(id_producto)
        )
    """)

    cur.execute("""
        CREATE TABLE ProductosVencidos (
            id_vencimiento INTEGER PRIMARY KEY,
            id_producto INTEGER NOT NULL,
            lote TEXT,
            fecha_vencimiento TEXT NOT NULL,
            dias_x_vencer INTEGER,
            estado_notificacion TEXT,
            FOREIGN KEY (id_producto) REFERENCES Producto(id_producto)
        )
    """)

    cur.execute("""
        CREATE TABLE Correo (
            id_correo INTEGER PRIMARY KEY,
            destinatario TEXT NOT NULL,
            asunto TEXT NOT NULL,
            mensaje TEXT,
            fecha_envio TEXT NOT NULL,
            estado_envio TEXT,
            id_vencimiento INTEGER,
            FOREIGN KEY (id_vencimiento) REFERENCES ProductosVencidos(id_vencimiento)
        )
    """)

    cur.execute("""
        CREATE TABLE StockInventario (
            id_stock INTEGER PRIMARY KEY,
            id_producto INTEGER NOT NULL,
            cantidad_disponible INTEGER NOT NULL,
            minimo_requerido INTEGER,
            almacen TEXT,
            fecha_actualizacion TEXT,
            tipo_movimiento TEXT,
            costo_unitario REAL,
            FOREIGN KEY (id_producto) REFERENCES Producto(id_producto)
        )
    """)

    cur.execute("""
        CREATE TABLE Carrito (
            id_carrito INTEGER PRIMARY KEY,
            id_cliente INTEGER NOT NULL,
            fecha_creacion TEXT NOT NULL,
            fecha_actualizacion TEXT,
            monto_estimado REAL,
            FOREIGN KEY (id_cliente) REFERENCES Cliente(id_cliente)
        )
    """)

    cur.execute("""
        CREATE TABLE Pedido (
            id_pedido INTEGER PRIMARY KEY,
            id_cliente INTEGER NOT NULL,
            fecha_pedido TEXT NOT NULL,
            estado TEXT,
            monto_total REAL,
            id_metodo_pago INTEGER,
            FOREIGN KEY (id_cliente) REFERENCES Cliente(id_cliente)
        )
    """)

    cur.execute("""
        CREATE TABLE DetallePedido (
            id_detalle_pedido INTEGER PRIMARY KEY,
            id_pedido INTEGER NOT NULL,
            id_producto INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_unitario_venta REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (id_pedido) REFERENCES Pedido(id_pedido),
            FOREIGN KEY (id_producto) REFERENCES Producto(id_producto)
        )
    """)

    cur.execute("""
        CREATE TABLE Despacho (
            id_trazabilidad INTEGER PRIMARY KEY,
            id_pedido INTEGER NOT NULL,
            estado TEXT,
            fecha_cambio_estado TEXT,
            responsable TEXT,
            codigo_seguimiento TEXT,
            FOREIGN KEY (id_pedido) REFERENCES Pedido(id_pedido)
        )
    """)

    cur.execute("""
        CREATE TABLE ComprobantePago (
            id_comprobante INTEGER PRIMARY KEY,
            id_pedido INTEGER NOT NULL,
            tipo_comprobante TEXT,
            serie TEXT,
            numero_correlativo TEXT,
            fecha_emision TEXT,
            igv REAL,
            monto_neto REAL,
            monto_total REAL,
            FOREIGN KEY (id_pedido) REFERENCES Pedido(id_pedido)
        )
    """)

    cur.execute("""
        CREATE TABLE Reporte (
            id_reporte INTEGER PRIMARY KEY,
            tipo TEXT,
            fecha TEXT,
            id_usuario TEXT,
            filtro TEXT
        )
    """)


def insertar_datos_iniciales(cur: sqlite3.Cursor) -> None:
    """Inserta los mismos datos de ejemplo usados en el Lab08."""

    clientes = [
        (1, 'Marco', 'Huamán', 'Restaurante El Fogón Criollo', 'Restaurante',
         'compras@elfogon.pe', '987654321', 'Av. Larco 450, Miraflores'),
        (2, 'Rosa', 'Mendoza', 'Minimarket San Pedro', 'Minimarket',
         'ventas@minisanpedro.pe', '956781234', 'Jr. Las Begonias 220, San Isidro'),
        (3, 'Jorge', 'Salazar', 'Tienda Natural Vida Sana', 'Tienda Natural',
         'pedidos@vidasana.pe', '912345678', 'Av. Salaverry 1980, Jesús María'),
        (4, 'Lucía', 'Fernández', 'Distribuidora Santa Elena', 'Mayorista',
         'logistica@santaelena.pe', '999888777', 'Av. Argentina 3450, Callao'),
        (5, 'Diego', 'Ramos', 'Restaurante La Parrilla Criolla', 'Restaurante',
         'compras@laparrilla.pe', '944555666', 'Av. Brasil 1200, Magdalena'),
    ]
    cur.executemany("INSERT INTO Cliente VALUES (?,?,?,?,?,?,?,?)", clientes)

    inicio_sesion = [
        ('elfogon01', 'Fogon#2026', '2026-06-01', 'cliente', 1),
        ('sanpedro01', 'SanPedro#26', '2026-06-01', 'cliente', 2),
        ('vidasana01', 'VidaSana#26', '2026-06-01', 'cliente', 3),
        ('santaelena01', 'Elena#2026', '2026-06-01', 'cliente', 4),
        ('parrilla01', 'Parrilla#26', '2026-06-01', 'cliente', 5),
        ('admin', 'Admin#2026', '2026-06-01', 'administrador', 1),
    ]
    cur.executemany("INSERT INTO InicioSesion VALUES (?,?,?,?,?)", inicio_sesion)

    productos = [
        (101, 'Yogurt Frutado de Fresa', '1L', 'Yogures', 8.50, 'LAC-1091', '2026-07-05', 'Disponible'),
        (102, 'Queso Paria', '500g', 'Quesos', 14.90, 'LAC-1092', '2026-07-20', 'Disponible'),
        (103, 'Manjar Blanco Artesanal', '250g', 'Dulces', 9.00, 'LAC-1093', '2026-08-15', 'Disponible'),
        (104, 'Mantequilla Artesanal', '200g', 'Lácteos', 16.00, 'LAC-1094', '2026-07-01', 'Disponible'),
        (105, 'Leche Fresca Entera', '1L', 'Lácteos', 5.90, 'LAC-1095', '2026-06-28', 'Disponible'),
    ]
    cur.executemany("INSERT INTO Producto VALUES (?,?,?,?,?,?,?,?)", productos)

    ofertas = [
        (1, 'Descuento por volumen - Yogurt', 0.10, '2026-06-01', '2026-06-30', 101),
        (2, 'Lanzamiento Queso Paria', 0.15, '2026-06-10', '2026-06-25', 102),
        (3, '2x1 en Manjar Blanco', 0.50, '2026-06-15', '2026-07-15', 103),
        (4, 'Descuento clientes mayoristas - Mantequilla', 0.12, '2026-06-01', '2026-12-31', 104),
        (5, 'Promoción Día de la Leche', 0.20, '2026-06-01', '2026-06-30', 105),
    ]
    cur.executemany("INSERT INTO Oferta VALUES (?,?,?,?,?,?)", ofertas)

    stock = [
        (1, 101, 120, 20, 'A1', '2026-06-01', 'Entrada', 5.00),
        (2, 102, 85, 15, 'A1', '2026-06-01', 'Entrada', 9.50),
        (3, 103, 60, 15, 'A2', '2026-06-02', 'Entrada', 4.00),
        (4, 104, 40, 10, 'A1', '2026-06-02', 'Entrada', 10.00),
        (5, 105, 90, 20, 'A2', '2026-06-03', 'Entrada', 3.50),
        (6, 101, 100, 20, 'A1', '2026-06-10', 'Salida', 5.00),
        (7, 102, 70, 15, 'A1', '2026-06-12', 'Salida', 9.50),
        (8, 103, 45, 15, 'A2', '2026-06-15', 'Salida', 4.00),
        (9, 104, 18, 20, 'A1', '2026-06-18', 'Salida', 10.00),
        (10, 105, 35, 20, 'A2', '2026-06-20', 'Salida', 3.50),
    ]
    cur.executemany("INSERT INTO StockInventario VALUES (?,?,?,?,?,?,?,?)", stock)

    carritos = [
        (1, 1, '2026-06-05', '2026-06-05', 25.40),
        (2, 1, '2026-06-18', '2026-06-19', 14.90),
        (3, 2, '2026-06-06', '2026-06-06', 30.00),
        (4, 2, '2026-06-20', '2026-06-20', 8.50),
        (5, 3, '2026-06-07', '2026-06-08', 18.00),
        (6, 3, '2026-06-21', '2026-06-21', 9.00),
        (7, 4, '2026-06-09', '2026-06-10', 56.00),
        (8, 4, '2026-06-22', '2026-06-22', 16.00),
        (9, 5, '2026-06-11', '2026-06-11', 11.80),
        (10, 5, '2026-06-23', '2026-06-23', 5.90),
    ]
    cur.executemany("INSERT INTO Carrito VALUES (?,?,?,?,?)", carritos)

    # Pedido + DetallePedido (id_metodo_pago: 1=Tarjeta, 2=Transferencia, 3=Yape/Plin)
    precios = {101: 8.50, 102: 14.90, 103: 9.00, 104: 16.00, 105: 5.90}
    pedidos_detalle = [
        (1, 1, '2026-06-01', 101, 4, 'Entregado', 1),
        (2, 2, '2026-06-03', 102, 2, 'Entregado', 2),
        (3, 3, '2026-06-05', 103, 5, 'Entregado', 1),
        (4, 4, '2026-06-08', 104, 3, 'Entregado', 3),
        (5, 5, '2026-06-10', 105, 6, 'Entregado', 1),
        (6, 1, '2026-06-13', 102, 3, 'En tránsito', 2),
        (7, 2, '2026-06-15', 105, 4, 'En tránsito', 1),
        (8, 3, '2026-06-17', 101, 6, 'En preparación', 3),
        (9, 4, '2026-06-19', 103, 2, 'En preparación', 1),
        (10, 5, '2026-06-21', 104, 2, 'Registrado', 2),
    ]
    pedidos_rows, detalle_rows = [], []
    for i, (pid, cid, fecha, prod_id, cant, estado, metodo) in enumerate(pedidos_detalle, start=1):
        precio = precios[prod_id]
        subtotal = round(cant * precio, 2)
        pedidos_rows.append((pid, cid, fecha, estado, subtotal, metodo))
        detalle_rows.append((i, pid, prod_id, cant, precio, subtotal))
    cur.executemany("INSERT INTO Pedido VALUES (?,?,?,?,?,?)", pedidos_rows)
    cur.executemany("INSERT INTO DetallePedido VALUES (?,?,?,?,?,?)", detalle_rows)

    estado_despacho_map = {
        'Entregado': 'Entregado', 'En tránsito': 'En tránsito',
        'En preparación': 'En preparación', 'Registrado': 'Pedido registrado',
    }
    pedidos_estado = {p[0]: p[3] for p in pedidos_rows}
    despachos_raw = [
        (1, 1, '2026-06-02 14:00', 'Repartidor 1', 'DM-2026-0001'),
        (2, 2, '2026-06-04 11:30', 'Repartidor 2', 'DM-2026-0002'),
        (3, 3, '2026-06-06 09:15', 'Repartidor 1', 'DM-2026-0003'),
        (4, 4, '2026-06-09 16:00', 'Courier Olva', 'DM-2026-0004'),
        (5, 5, '2026-06-11 10:00', 'Repartidor 3', 'DM-2026-0005'),
        (6, 6, '2026-06-14 08:45', 'Repartidor 2', 'DM-2026-0006'),
        (7, 7, '2026-06-16 13:00', 'Repartidor 1', 'DM-2026-0007'),
        (8, 8, '2026-06-17 09:00', 'Almacén', 'DM-2026-0008'),
        (9, 9, '2026-06-19 10:30', 'Almacén', 'DM-2026-0009'),
        (10, 10, '2026-06-21 09:00', 'Almacén', 'DM-2026-0010'),
    ]
    despachos = [
        (d[0], d[1], estado_despacho_map[pedidos_estado[d[1]]], d[2], d[3], d[4])
        for d in despachos_raw
    ]
    cur.executemany("INSERT INTO Despacho VALUES (?,?,?,?,?,?)", despachos)

    tipo_comprobante_map = {1: 'Factura', 2: 'Boleta', 3: 'Boleta', 4: 'Factura', 5: 'Factura',
                             6: 'Factura', 7: 'Boleta', 8: 'Boleta', 9: 'Factura', 10: 'Factura'}
    correlativos = {'Factura': 0, 'Boleta': 0}
    comprobantes = []
    for pid, cid, fecha, estado, monto_total, metodo in pedidos_rows:
        tipo = tipo_comprobante_map[pid]
        serie = 'F001' if tipo == 'Factura' else 'B001'
        correlativos[tipo] += 1
        numero = str(correlativos[tipo]).zfill(6)
        monto_neto = round(monto_total / 1.18, 2)
        igv = round(monto_total - monto_neto, 2)
        comprobantes.append((pid, pid, tipo, serie, numero, fecha, igv, monto_neto, monto_total))
    cur.executemany("INSERT INTO ComprobantePago VALUES (?,?,?,?,?,?,?,?,?)", comprobantes)

    reportes = [
        (1, 'Ventas', '2026-06-05', 'admin', 'Del 01/06/2026 al 05/06/2026'),
        (2, 'Inventario', '2026-06-06', 'admin', 'Todos los productos'),
        (3, 'Pedidos', '2026-06-08', 'admin', 'Estado: Entregado'),
        (4, 'Despachos', '2026-06-10', 'admin', 'Responsable: Repartidor 1'),
        (5, 'Productos por vencer', '2026-06-12', 'admin', 'Próximos 7 días'),
        (6, 'Ventas', '2026-06-15', 'admin', "Cliente: Restaurante El Fogón Criollo"),
        (7, 'Inventario', '2026-06-16', 'admin', 'Stock bajo el mínimo'),
        (8, 'Pedidos', '2026-06-18', 'admin', 'Estado: En tránsito'),
        (9, 'Despachos', '2026-06-20', 'admin', 'Del 15/06/2026 al 20/06/2026'),
        (10, 'Productos por vencer', '2026-06-22', 'admin', 'Próximos 30 días'),
    ]
    cur.executemany("INSERT INTO Reporte VALUES (?,?,?,?,?)", reportes)

    vencimientos_raw = [
        (1, 101, 'LAC-1101', '2026-06-28', 'Enviada'),
        (2, 101, 'LAC-1102', '2026-07-15', 'Pendiente'),
        (3, 102, 'LAC-1201', '2026-06-30', 'Enviada'),
        (4, 102, 'LAC-1202', '2026-07-20', 'Pendiente'),
        (5, 103, 'LAC-1301', '2026-07-05', 'Pendiente'),
        (6, 103, 'LAC-1302', '2026-08-01', 'Pendiente'),
        (7, 104, 'LAC-1401', '2026-06-25', 'Enviada'),
        (8, 104, 'LAC-1402', '2026-07-10', 'Pendiente'),
        (9, 105, 'LAC-1501', '2026-06-24', 'Enviada'),
        (10, 105, 'LAC-1502', '2026-07-02', 'Pendiente'),
    ]
    referencia_hoy = date(2026, 6, 23)
    vencimientos = []
    for vid, prod_id, lote, fecha_venc, estado_not in vencimientos_raw:
        dias = (date.fromisoformat(fecha_venc) - referencia_hoy).days
        vencimientos.append((vid, prod_id, lote, fecha_venc, dias, estado_not))
    cur.executemany("INSERT INTO ProductosVencidos VALUES (?,?,?,?,?,?)", vencimientos)

    correos = []
    for vid, prod_id, lote, fecha_venc, dias, estado_not in vencimientos:
        critico = dias <= 7
        destinatario = 'almacen@dmiro.pe' if critico else 'gerencia@dmiro.pe'
        nombre_prod = next(p[1] for p in productos if p[0] == prod_id)
        asunto = f"Alerta de vencimiento - {nombre_prod} (Lote {lote})"
        mensaje = f"El producto {nombre_prod}, lote {lote}, vence el {fecha_venc} ({dias} días restantes)."
        estado_envio = 'Enviado' if estado_not == 'Enviada' else 'Pendiente'
        fecha_envio = '2026-06-23 08:00'
        correos.append((vid, destinatario, asunto, mensaje, fecha_envio, estado_envio, vid))
    cur.executemany("INSERT INTO Correo VALUES (?,?,?,?,?,?,?)", correos)


def construir_base_datos(forzar: bool = False) -> str:
    """
    Crea dmiro.db si no existe (o si forzar=True). Devuelve la ruta del archivo.
    Se llama automáticamente desde app.py al iniciar la página web.
    """
    existe = os.path.exists(DB_PATH)
    if existe and not forzar:
        return DB_PATH

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    crear_esquema(cur)
    insertar_datos_iniciales(cur)
    conn.commit()
    conn.close()
    return DB_PATH


if __name__ == "__main__":
    ruta = construir_base_datos(forzar=True)
    print(f"Base de datos creada en: {ruta}")
