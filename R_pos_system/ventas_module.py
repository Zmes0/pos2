import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from sqlite3 import Error
from database import create_connection
from export import exportar_ventas_excel, importar_ventas_desde_excel

class VentasWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Historial de Ventas")
        self.window.geometry("1000x700")
        
        self.create_widgets()
        self.load_ventas()
    
    def create_widgets(self):
        # Frame principal
        main_frame = tk.Frame(self.window)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame de filtros
        filter_frame = tk.Frame(main_frame)
        filter_frame.pack(fill='x', pady=5)
        
        tk.Label(filter_frame, text="Filtrar por:").pack(side='left')
        
        self.filter_var = tk.StringVar()
        self.filter_entry = tk.Entry(filter_frame, textvariable=self.filter_var, width=30)
        self.filter_entry.pack(side='left', padx=5)
        
        btn_buscar = tk.Button(filter_frame, text="Buscar", command=self.load_ventas)
        btn_buscar.pack(side='left', padx=5)
        
        btn_limpiar = tk.Button(filter_frame, text="Limpiar", command=self.clear_filters)
        btn_limpiar.pack(side='left')
        
        # Treeview para mostrar las ventas
        self.tree = ttk.Treeview(main_frame, 
                               columns=('no', 'fecha', 'producto', 'cantidad', 'costo', 'total', 'cliente'), 
                               show='headings')
        
        # Configurar columnas
        self.tree.heading('no', text='No. Venta')
        self.tree.heading('fecha', text='Fecha')
        self.tree.heading('producto', text='Producto')
        self.tree.heading('cantidad', text='Cantidad')
        self.tree.heading('costo', text='Costo')
        self.tree.heading('total', text='Total')
        self.tree.heading('cliente', text='Cliente')
        
        self.tree.column('no', width=80, anchor='center')
        self.tree.column('fecha', width=120)
        self.tree.column('producto', width=200)
        self.tree.column('cantidad', width=80, anchor='center')
        self.tree.column('costo', width=80, anchor='e')
        self.tree.column('total', width=80, anchor='e')
        self.tree.column('cliente', width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(fill='both', expand=True)
        
        # Frame para botones
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=10)
        
        # Botones
        btn_exportar = tk.Button(btn_frame, text="Exportar a Excel", command=self.exportar_excel)
        btn_exportar.pack(side='left', padx=5)
        
        btn_importar = tk.Button(btn_frame, text="Importar Excel", command=self.agregar_importar_ventas)
        btn_importar.pack(side='left', padx=5)
        
        btn_actualizar = tk.Button(btn_frame, text="Actualizar", command=self.load_ventas)
        btn_actualizar.pack(side='left', padx=5)
        
        btn_volver = tk.Button(btn_frame, text="Volver", command=self.window.destroy)
        btn_volver.pack(side='right', padx=5)
    
    def load_ventas(self):
        # Limpiar treeview
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        # Obtener filtro
        filtro = self.filter_var.get()
        
        # Cargar datos de la base de datos
        conn = create_connection()
        if conn is not None:
            try:
                cursor = conn.cursor()
                
                if filtro:
                    cursor.execute('''
                        SELECT v.no_venta, v.fecha, v.producto, v.cantidad, v.costo, v.total, 
                               COALESCE(c.nombre, 'General') as cliente_nombre
                        FROM ventas v
                        LEFT JOIN clientes c ON v.cliente_id = c.id
                        WHERE v.producto LIKE ? OR c.nombre LIKE ? OR v.no_venta = ?
                        ORDER BY v.fecha DESC
                    ''', (f'%{filtro}%', f'%{filtro}%', filtro if filtro.isdigit() else -1))
                else:
                    cursor.execute('''
                        SELECT v.no_venta, v.fecha, v.producto, v.cantidad, v.costo, v.total, 
                               COALESCE(c.nombre, 'General') as cliente_nombre
                        FROM ventas v
                        LEFT JOIN clientes c ON v.cliente_id = c.id
                        ORDER BY v.fecha DESC
                    ''')
                
                ventas = cursor.fetchall()
                
                for venta in ventas:
                    no_venta, fecha, producto, cantidad, costo, total, cliente = venta
                    fecha_formateada = datetime.strptime(fecha, '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y %H:%M')
                    self.tree.insert('', 'end', values=(
                        no_venta,
                        fecha_formateada,
                        producto,
                        cantidad,
                        f"${costo:.2f}",
                        f"${total:.2f}",
                        cliente
                    ))
                
            except Error as e:
                messagebox.showerror("Error", f"Error al cargar ventas: {e}")
            finally:
                conn.close()
    
    def clear_filters(self):
        self.filter_var.set("")
        self.load_ventas()
    
    def exportar_excel(self):
        success, message = exportar_ventas_excel()
        if success:
            messagebox.showinfo("Éxito", message)
        else:
            messagebox.showerror("Error", message)
    
    def agregar_importar_ventas(self):
        """Abre ventana para importar ventas desde Excel"""
        import_window = tk.Toplevel(self.window)
        import_window.title("Importar Ventas desde Excel")
        
        tk.Label(import_window, 
                text="Seleccione archivo Excel con historial de ventas:",
                font=('Arial', 10)).pack(pady=10)
        
        btn_frame = tk.Frame(import_window)
        btn_frame.pack(pady=10)
        
        btn_seleccionar = tk.Button(btn_frame, text="Seleccionar Archivo", 
                                  command=lambda: self.seleccionar_excel_ventas(import_window))
        btn_seleccionar.pack(side='left', padx=10)
        
        btn_cancelar = tk.Button(btn_frame, text="Cancelar", 
                               command=import_window.destroy)
        btn_cancelar.pack(side='left', padx=10)
    
    def seleccionar_excel_ventas(self, window):
        """Procesa el archivo Excel seleccionado"""
        archivo = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx *.xls"), ("Todos los archivos", "*.*")]
        )
        
        if archivo:
            success, message = importar_ventas_desde_excel(archivo)
            
            if success:
                messagebox.showinfo("Éxito", message)
                self.load_ventas()
                window.destroy()
            else:
                messagebox.showerror("Error", message)