import sqlite3

def crear_bd():
    conn = sqlite3.connect("dlustore.db")
    cursor = conn.cursor()

    # Tabla 1: Inventario y precios en tiempo real
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS productos (
        sku TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        categoria TEXT NOT NULL,
        precio_soles REAL NOT NULL,
        stock INTEGER NOT NULL,
        ubicacion TEXT NOT NULL
    )
    """)

    # Tabla 2: Estado de garantías y soporte técnico (RMA)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS garantias (
        ticket_rma TEXT PRIMARY KEY,
        cliente TEXT NOT NULL,
        producto TEXT NOT NULL,
        estado TEXT NOT NULL,
        observacion TEXT NOT NULL
    )
    """)

    productos = [
        ("GPU-4060-ASUS", "Tarjeta de Video ASUS Dual RTX 4060 8GB GDDR6", "Tarjetas de Video", 1420.00, 6, "Tienda C.C 175 Huancayo"),
        ("GPU-4060TI-MSI", "Tarjeta de Video MSI Ventus 2X RTX 4060 Ti 8GB", "Tarjetas de Video", 1850.00, 3, "Almacén Central"),
        ("GPU-3060-GIG", "Tarjeta de Video Gigabyte RTX 3060 Windforce 12GB", "Tarjetas de Video", 1240.00, 0, "Agotado - En tránsito"),
        ("CPU-R5-5600", "Procesador AMD Ryzen 5 5600 3.5GHz AM4", "Procesadores", 520.00, 14, "Tienda C.C 175 Huancayo"),
        ("CPU-R7-7700X", "Procesador AMD Ryzen 7 7700X 4.5GHz AM5", "Procesadores", 1380.00, 4, "Tienda C.C 175 Huancayo"),
        ("CPU-I5-13400F", "Procesador Intel Core i5-13400F LGA1700", "Procesadores", 890.00, 9, "Almacén Central"),
        ("CPU-I7-14700K", "Procesador Intel Core i7-14700K LGA1700", "Procesadores", 1790.00, 2, "Tienda C.C 175 Huancayo"),
        ("RAM-DDR4-16", "Memoria RAM Kingston Fury Beast 16GB (2x8) DDR4 3200MHz", "Memorias RAM", 195.00, 22, "Tienda C.C 175 Huancayo"),
        ("RAM-DDR5-32", "Memoria RAM Corsair Vengeance 32GB (2x16) DDR5 5600MHz", "Memorias RAM", 480.00, 7, "Tienda C.C 175 Huancayo"),
        ("MB-B550M-AORUS", "Placa Madre Gigabyte B550M AORUS Elite AM4 DDR4", "Placas Madre", 460.00, 8, "Tienda C.C 175 Huancayo"),
        ("MB-B650-TUF", "Placa Madre ASUS TUF Gaming B650-PLUS WiFi AM5 DDR5", "Placas Madre", 890.00, 5, "Almacén Central"),
        ("SSD-1TB-NV2", "SSD Kingston NV2 1TB M.2 NVMe PCIe 4.0", "Almacenamiento", 265.00, 18, "Tienda C.C 175 Huancayo"),
        ("SSD-2TB-980PRO", "SSD Samsung 980 PRO 2TB M.2 NVMe PCIe 4.0", "Almacenamiento", 690.00, 4, "Almacén Central"),
        ("PSU-650W-MSI", "Fuente de Poder MSI MAG A650BN 650W 80+ Bronze", "Fuentes de Poder", 245.00, 11, "Tienda C.C 175 Huancayo"),
        ("PSU-850W-COR", "Fuente de Poder Corsair RM850e 850W 80+ Gold Modular", "Fuentes de Poder", 540.00, 3, "Tienda C.C 175 Huancayo"),
        ("CASE-NZXT-H5", "Case NZXT H5 Flow Negro Vidrio Templado", "Cases", 390.00, 5, "Tienda C.C 175 Huancayo"),
        ("MON-24-LG", "Monitor LG UltraGear 24GS60F 24'' IPS 180Hz 1ms", "Monitores", 680.00, 7, "Tienda C.C 175 Huancayo"),
        ("MON-27-ASUS", "Monitor ASUS TUF Gaming VG27AQ 27'' QHD 165Hz", "Monitores", 1290.00, 2, "Almacén Central")
    ]

    garantias = [
        ("RMA-2026-001", "Carlos Mendoza", "Tarjeta de Video RTX 4060", "Aprobado - Listo para recojo", "Cambio por unidad nueva en tienda C.C 175."),
        ("RMA-2026-002", "Valeria Quispe", "Monitor LG UltraGear 24''", "En evaluación técnica", "Prueba de píxeles muertos en laboratorio (48h)."),
        ("RMA-2026-003", "Jorge Huamán", "Fuente Corsair RM850e", "En tránsito a distribuidor", "Enviado a Lima para validación de fábrica."),
        ("RMA-2026-004", "Sofía Paredes", "SSD Kingston NV2 1TB", "Rechazado por daño físico", "Pines quebrados por mala instalación; no cubre garantía.")
    ]

    cursor.executemany("INSERT OR REPLACE INTO productos VALUES (?, ?, ?, ?, ?, ?)", productos)
    cursor.executemany("INSERT OR REPLACE INTO garantias VALUES (?, ?, ?, ?, ?)", garantias)

    conn.commit()
    conn.close()
    print("Base de datos dlustore.db creada con 22 registros exitosamente.")

if __name__ == "__main__":
    crear_bd()