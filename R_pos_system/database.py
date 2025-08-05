import sqlite3
from sqlite3 import Error

def create_connection():
    """Crear conexión a la base de datos SQLite"""
    conn = None
    try:
        conn = sqlite3.connect('pos_database.db')
        return conn
    except Error as e:
        print(e)
    
    return conn

def create_tables(conn):
    """Crear tablas necesarias en la base de datos"""
    try:
        c = conn.cursor()
        
        # Tabla de clientes
        c.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            direccion TEXT,
            telefono TEXT,
            email TEXT,
            rfc TEXT,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Tabla de ventas
        c.execute('''
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            no_venta INTEGER NOT NULL,
            producto TEXT NOT NULL,
            cantidad REAL NOT NULL,
            costo REAL NOT NULL,
            total REAL NOT NULL,
            cliente_id INTEGER,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        )
        ''')
        
        conn.commit()
    except Error as e:
        print(e)