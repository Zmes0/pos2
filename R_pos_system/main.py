import tkinter as tk
from tkinter import ttk
from ventas_module import VentasWindow
from pos_module import POSWindow
from clientes_module import ClientesWindow
from database import create_connection, create_tables

class MainApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Punto de Venta 1.0")
        self.root.geometry("400x400")
        
        # Inicializar base de datos
        self.init_db()
        
        # Frame principal
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Título
        tk.Label(main_frame, text="Sistema POS", font=('Arial', 16, 'bold')).pack(pady=10)
        
        # Botones del menú principal
        btn_pos = tk.Button(
            main_frame, 
            text="Punto de Venta", 
            command=self.abrir_pos,
            height=2,
            width=20
        )
        btn_pos.pack(pady=10)
        
        btn_ventas = tk.Button(
            main_frame, 
            text="Historial de Ventas", 
            command=self.abrir_ventas,
            height=2,
            width=20
        )
        btn_ventas.pack(pady=10)
        
        btn_clientes = tk.Button(
            main_frame, 
            text="Gestión de Clientes", 
            command=self.abrir_clientes,
            height=2,
            width=20
        )
        btn_clientes.pack(pady=10)
        
        btn_salir = tk.Button(
            main_frame, 
            text="Salir", 
            command=self.root.quit,
            height=2,
            width=20
        )
        btn_salir.pack(pady=10)
    
    def init_db(self):
        """Inicializar la base de datos"""
        conn = create_connection()
        if conn is not None:
            create_tables(conn)
            conn.close()
    
    def abrir_pos(self):
        POSWindow(self.root)
    
    def abrir_ventas(self):
        VentasWindow(self.root)
    
    def abrir_clientes(self):
        ClientesWindow(self.root)

if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()
    # Añade este método en la clase MainApp (main.py)
def centrar_ventana(self, ventana):
    ventana.update_idletasks()
    ancho = ventana.winfo_width()
    alto = ventana.winfo_height()
    x = (ventana.winfo_screenwidth() // 2) - (ancho // 2)
    y = (ventana.winfo_screenheight() // 2) - (alto // 2)
    ventana.geometry(f'+{x}+{y}')