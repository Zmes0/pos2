import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import create_connection
from ticket import generar_ticket

class POSWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Punto de Venta")
        self.window.geometry("900x700")
        
        self.current_sale = []
        self.sale_number = self.get_next_sale_number()
        self.cliente_id = None
        
        self.create_widgets()
    
    def get_next_sale_number(self):
        conn = create_connection()
        next_no = 1
        if conn is not None:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT MAX(no_venta) FROM ventas")
                max_no = cursor.fetchone()[0]
                if max_no is not None:
                    next_no = max_no + 1
            except Error as e:
                messagebox.showerror("Error", f"Error al obtener número de venta: {e}")
            finally:
                conn.close()
        return next_no
    
    def create_widgets(self):
        # Frame principal
        main_frame = tk.Frame(self.window)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Información de cliente
        cliente_frame = tk.Frame(main_frame)
        cliente_frame.pack(fill='x', pady=5)
        
        self.cliente_var = tk.StringVar(value="Cliente: General")
        tk.Label(cliente_frame, textvariable=self.cliente_var, font=('Arial', 10)).pack(side='left')
        
        btn_seleccionar = tk.Button(cliente_frame, text="Seleccionar Cliente", 
                                   command=self.seleccionar_cliente)
        btn_seleccionar.pack(side='left', padx=10)
        
        btn_limpiar = tk.Button(cliente_frame, text="Quitar Cliente", 
                               command=self.limpiar_cliente)
        btn_limpiar.pack(side='left')
        
        # Treeview para productos
        self.tree = ttk.Treeview(main_frame, columns=('no', 'producto', 'cantidad', 'costo', 'total'), show='headings')
        
        # Configurar columnas
        self.tree.heading('no', text='No.')
        self.tree.heading('producto', text='Producto')
        self.tree.heading('cantidad', text='Cantidad')
        self.tree.heading('costo', text='P. Unit.')
        self.tree.heading('total', text='Total')
        
        self.tree.column('no', width=50, anchor='center')
        self.tree.column('producto', width=250)
        self.tree.column('cantidad', width=100, anchor='center')
        self.tree.column('costo', width=100, anchor='e')
        self.tree.column('total', width=100, anchor='e')
        
        self.tree.pack(fill='both', expand=True)
        
        # Frame para total
        total_frame = tk.Frame(main_frame)
        total_frame.pack(fill='x', pady=10)
        
        tk.Label(total_frame, text="Total de la Venta:", font=('Arial', 12)).pack(side='left')
        self.total_var = tk.StringVar(value="$0.00")
        tk.Label(total_frame, textvariable=self.total_var, font=('Arial', 12, 'bold')).pack(side='left', padx=10)
        
        # Frame para botones
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=10)
        
        # Botones
        btn_agregar = tk.Button(btn_frame, text="Agregar Producto", command=self.agregar_producto)
        btn_agregar.pack(side='left', padx=5)
        
        btn_borrar = tk.Button(btn_frame, text="Borrar Producto", command=self.borrar_producto)
        btn_borrar.pack(side='left', padx=5)
        
        btn_cobrar = tk.Button(btn_frame, text="Cobrar Venta", command=self.cobrar_venta)
        btn_cobrar.pack(side='left', padx=5)
        
        btn_limpiar = tk.Button(btn_frame, text="Limpiar Todo", command=self.limpiar_venta)
        btn_limpiar.pack(side='left', padx=5)
        
        btn_volver = tk.Button(btn_frame, text="Volver", command=self.window.destroy)
        btn_volver.pack(side='right', padx=5)
    
    def seleccionar_cliente(self):
        from clientes_module import ClientesWindow
        
        def seleccionar(cliente_id, nombre):
            self.cliente_id = cliente_id
            self.cliente_var.set(f"Cliente: {nombre}")
            select_window.destroy()
        
        select_window = tk.Toplevel(self.window)
        select_window.title("Seleccionar Cliente")
        
        # Treeview para clientes
        tree = ttk.Treeview(select_window, columns=('id', 'nombre', 'telefono'), show='headings')
        tree.heading('id', text='ID')
        tree.heading('nombre', text='Nombre')
        tree.heading('telefono', text='Teléfono')
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Botón de selección
        btn_seleccionar = tk.Button(select_window, text="Seleccionar", 
                                  command=lambda: self.on_cliente_selected(tree, select_window))
        btn_seleccionar.pack(pady=10)
        
        # Cargar clientes
        conn = create_connection()
        if conn is not None:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT id, nombre, telefono FROM clientes ORDER BY nombre")
                clientes = cursor.fetchall()
                
                for cliente in clientes:
                    tree.insert('', 'end', values=cliente)
                
            except Error as e:
                messagebox.showerror("Error", f"Error al cargar clientes: {e}")
            finally:
                conn.close()
    
    def on_cliente_selected(self, tree, window):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un cliente")
            return
        
        cliente_id, nombre, _ = tree.item(selected[0], 'values')
        self.cliente_id = cliente_id
        self.cliente_var.set(f"Cliente: {nombre}")
        window.destroy()
    
    def limpiar_cliente(self):
        self.cliente_id = None
        self.cliente_var.set("Cliente: General")
    
    def agregar_producto(self):
        # Ventana para agregar producto
        add_window = tk.Toplevel(self.window)
        add_window.title("Agregar Producto")
        
        # Campos del formulario
        tk.Label(add_window, text="Producto:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        producto_entry = tk.Entry(add_window, width=30)
        producto_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(add_window, text="Cantidad:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        cantidad_entry = tk.Entry(add_window)
        cantidad_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(add_window, text="Precio Unitario:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        costo_entry = tk.Entry(add_window)
        costo_entry.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(add_window, text="Total:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        total_entry = tk.Entry(add_window)
        total_entry.grid(row=3, column=1, padx=5, pady=5)
        total_entry.config(state='readonly')
        
        # Función para calcular total
        def calcular_total():
            try:
                cantidad = float(cantidad_entry.get())
                costo = float(costo_entry.get())
                total = cantidad * costo
                total_entry.config(state='normal')
                total_entry.delete(0, tk.END)
                total_entry.insert(0, f"{total:.2f}")
                total_entry.config(state='readonly')
            except ValueError:
                pass
        
        # Vincular eventos para calcular automáticamente
        cantidad_entry.bind("<FocusOut>", lambda e: calcular_total())
        costo_entry.bind("<FocusOut>", lambda e: calcular_total())
        
        # Botones
        btn_frame = tk.Frame(add_window)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        def agregar_a_venta():
            # Validar datos
            try:
                cantidad = float(cantidad_entry.get())
                costo = float(costo_entry.get())
                total = float(total_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Cantidad, costo y total deben ser números válidos")
                return
            
            if not producto_entry.get():
                messagebox.showerror("Error", "El producto no puede estar vacío")
                return
            
            # Agregar a la venta actual
            item_no = len(self.current_sale) + 1
            producto = {
                'no': item_no,
                'producto': producto_entry.get(),
                'cantidad': cantidad,
                'costo': costo,
                'total': total
            }
            
            self.current_sale.append(producto)
            self.update_sale_display()
            add_window.destroy()
        
        btn_agregar = tk.Button(btn_frame, text="Agregar", command=agregar_a_venta)
        btn_agregar.pack(side='left', padx=5)
        
        btn_cancelar = tk.Button(btn_frame, text="Cancelar", command=add_window.destroy)
        btn_cancelar.pack(side='left', padx=5)
    
    def borrar_producto(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione al menos un producto para borrar")
            return
        
        confirmar = messagebox.askyesno("Confirmar", "¿Está seguro de borrar los productos seleccionados?")
        if confirmar:
            # Eliminar de la lista actual (hay que hacerlo en orden inverso)
            for item in reversed(selected):
                index = int(self.tree.item(item, 'values')[0]) - 1
                if 0 <= index < len(self.current_sale):
                    self.current_sale.pop(index)
            
            # Renumerar los items restantes
            for i, producto in enumerate(self.current_sale, 1):
                producto['no'] = i
            
            self.update_sale_display()
    
    def limpiar_venta(self):
        if not self.current_sale:
            return
            
        confirmar = messagebox.askyesno("Confirmar", "¿Está seguro de limpiar toda la venta actual?")
        if confirmar:
            self.current_sale = []
            self.update_sale_display()
    
    def cobrar_venta(self):
        if not self.current_sale:
            messagebox.showwarning("Advertencia", "No hay productos en la venta actual")
            return
        
        # Crear ventana de cobro
        cobro_window = tk.Toplevel(self.window)
        cobro_window.title("Cobrar Venta")
        
        # Calcular total
        total = sum(item['total'] for item in self.current_sale)
        
        tk.Label(cobro_window, text="Total a Pagar:", font=('Arial', 12)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        total_label = tk.Label(cobro_window, text=f"${total:.2f}", font=('Arial', 12, 'bold'))
        total_label.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        tk.Label(cobro_window, text="Dinero Recibido:", font=('Arial', 12)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        recibido_entry = tk.Entry(cobro_window, font=('Arial', 12))
        recibido_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(cobro_window, text="Cambio:", font=('Arial', 12)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        cambio_var = tk.StringVar(value="$0.00")
        cambio_label = tk.Label(cobro_window, textvariable=cambio_var, font=('Arial', 12))
        cambio_label.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Función para calcular cambio
        def calcular_cambio():
            try:
                recibido = float(recibido_entry.get())
                cambio = recibido - total
                if cambio < 0:
                    cambio_var.set("Falta dinero")
                else:
                    cambio_var.set(f"${cambio:.2f}")
            except ValueError:
                cambio_var.set("Ingrese cantidad válida")
        
        # Vincular evento para calcular automáticamente
        recibido_entry.bind("<FocusOut>", lambda e: calcular_cambio())
        
        # Botones
        btn_frame = tk.Frame(cobro_window)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        def finalizar_venta():
            try:
                recibido = float(recibido_entry.get())
                if recibido < total:
                    messagebox.showerror("Error", "El dinero recibido es menor al total")
                    return
                
                # Guardar venta en base de datos
                conn = create_connection()
                if conn is not None:
                    try:
                        cursor = conn.cursor()
                        for producto in self.current_sale:
                            cursor.execute('''
                                INSERT INTO ventas (no_venta, producto, cantidad, costo, total, cliente_id)
                                VALUES (?, ?, ?, ?, ?, ?)
                            ''', (
                                self.sale_number,
                                producto['producto'],
                                producto['cantidad'],
                                producto['costo'],
                                producto['total'],
                                self.cliente_id if self.cliente_id else None
                            ))
                        conn.commit()
                        
                        # Generar ticket
                        cambio = recibido - total
                        generar_ticket(
                            self.sale_number, 
                            self.current_sale, 
                            total, 
                            recibido, 
                            cambio,
                            self.cliente_id
                        )
                        
                        # Limpiar venta actual
                        self.current_sale = []
                        self.sale_number = self.get_next_sale_number()
                        self.cliente_id = None
                        self.cliente_var.set("Cliente: General")
                        self.update_sale_display()
                        
                        messagebox.showinfo("Éxito", "Venta registrada y ticket generado")
                        cobro_window.destroy()
                    except Error as e:
                        messagebox.showerror("Error", f"Error al guardar venta: {e}")
                    finally:
                        conn.close()
            except ValueError:
                messagebox.showerror("Error", "Ingrese una cantidad válida")
        
        btn_finalizar = tk.Button(btn_frame, text="Finalizar Venta", command=finalizar_venta)
        btn_finalizar.pack(side='left', padx=5)
        
        btn_cancelar = tk.Button(btn_frame, text="Cancelar", command=cobro_window.destroy)
        btn_cancelar.pack(side='left', padx=5)
    
    def update_sale_display(self):
        # Limpiar treeview
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        # Agregar items actuales
        for producto in self.current_sale:
            self.tree.insert('', 'end', values=(
                producto['no'],
                producto['producto'],
                producto['cantidad'],
                f"${producto['costo']:.2f}",
                f"${producto['total']:.2f}"
            ))
        
        # Actualizar total
        total = sum(item['total'] for item in self.current_sale)
        self.total_var.set(f"${total:.2f}")