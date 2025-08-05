from datetime import datetime  # Para manejo de fechas
from sqlite3 import Error     # Para manejo de errores de SQLite
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from database import create_connection
from export import exportar_clientes_excel, importar_ventas_desde_excel
class ClientesWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Gestión de Clientes")
        self.window.geometry("1000x700")
        
        self.create_widgets()
        self.load_clientes()
    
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
        
        btn_buscar = tk.Button(filter_frame, text="Buscar", command=self.load_clientes)
        btn_buscar.pack(side='left', padx=5)
        
        btn_limpiar = tk.Button(filter_frame, text="Limpiar", command=self.clear_filters)
        btn_limpiar.pack(side='left')
        
        # Treeview para mostrar los clientes
        self.tree = ttk.Treeview(main_frame, columns=('id', 'nombre', 'telefono', 'email', 'rfc', 'fecha'), show='headings')
        
        # Configurar columnas
        self.tree.heading('id', text='ID')
        self.tree.heading('nombre', text='Nombre')
        self.tree.heading('telefono', text='Teléfono')
        self.tree.heading('email', text='Email')
        self.tree.heading('rfc', text='RFC')
        self.tree.heading('fecha', text='Fecha Registro')
        
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('nombre', width=200)
        self.tree.column('telefono', width=120)
        self.tree.column('email', width=200)
        self.tree.column('rfc', width=150)
        self.tree.column('fecha', width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(fill='both', expand=True)
        
        # Frame para botones
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=10)
        
        # Botones
        btn_agregar = tk.Button(btn_frame, text="Agregar Cliente", command=self.agregar_cliente)
        btn_agregar.pack(side='left', padx=5)
        
        btn_editar = tk.Button(btn_frame, text="Editar Cliente", command=self.editar_cliente)
        btn_editar.pack(side='left', padx=5)
        
        btn_eliminar = tk.Button(btn_frame, text="Eliminar Cliente", command=self.eliminar_cliente)
        btn_eliminar.pack(side='left', padx=5)
        
        btn_exportar = tk.Button(btn_frame, text="Exportar a Excel", command=self.exportar_excel)
        btn_exportar.pack(side='left', padx=5)
        
        btn_actualizar = tk.Button(btn_frame, text="Actualizar", command=self.load_clientes)
        btn_actualizar.pack(side='left', padx=5)
        
        btn_volver = tk.Button(btn_frame, text="Volver", command=self.window.destroy)
        btn_volver.pack(side='right', padx=5)
    
    def load_clientes(self):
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
                    # Búsqueda con filtro
                    cursor.execute('''
                        SELECT id, nombre, telefono, email, rfc, fecha_registro 
                        FROM clientes 
                        WHERE nombre LIKE ? OR telefono LIKE ? OR email LIKE ? OR rfc LIKE ?
                        ORDER BY nombre
                    ''', (f'%{filtro}%', f'%{filtro}%', f'%{filtro}%', f'%{filtro}%'))
                else:
                    # Todos los clientes
                    cursor.execute('''
                        SELECT id, nombre, telefono, email, rfc, fecha_registro 
                        FROM clientes 
                        ORDER BY nombre
                    ''')
                
                clientes = cursor.fetchall()
                
                for cliente in clientes:
                    id_cliente, nombre, telefono, email, rfc, fecha = cliente
                    fecha_formateada = datetime.strptime(fecha, '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y')
                    self.tree.insert('', 'end', values=(
                        id_cliente,
                        nombre,
                        telefono if telefono else '',
                        email if email else '',
                        rfc if rfc else '',
                        fecha_formateada
                    ))
                
            except Error as e:
                messagebox.showerror("Error", f"Error al cargar clientes: {e}")
            finally:
                conn.close()
    
    def clear_filters(self):
        self.filter_var.set("")
        self.load_clientes()
    
    def agregar_cliente(self):
        # Ventana para agregar cliente
        add_window = tk.Toplevel(self.window)
        add_window.title("Agregar Cliente")
        
        # Campos del formulario
        campos = [
            ("Nombre*:", "nombre"),
            ("Dirección:", "direccion"),
            ("Teléfono:", "telefono"),
            ("Email:", "email"),
            ("RFC:", "rfc")
        ]
        
        entries = {}
        for i, (label, field) in enumerate(campos):
            tk.Label(add_window, text=label).grid(row=i, column=0, padx=5, pady=5, sticky='e')
            entry = tk.Entry(add_window, width=40)
            entry.grid(row=i, column=1, padx=5, pady=5)
            entries[field] = entry
        
        # Botones
        btn_frame = tk.Frame(add_window)
        btn_frame.grid(row=len(campos), column=0, columnspan=2, pady=10)
        
        def guardar_cliente():
            # Validar datos
            if not entries['nombre'].get():
                messagebox.showerror("Error", "El nombre es obligatorio")
                return
            
            # Insertar en base de datos
            conn = create_connection()
            if conn is not None:
                try:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO clientes (nombre, direccion, telefono, email, rfc)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (
                        entries['nombre'].get(),
                        entries['direccion'].get(),
                        entries['telefono'].get(),
                        entries['email'].get(),
                        entries['rfc'].get()
                    ))
                    conn.commit()
                    self.load_clientes()
                    add_window.destroy()
                    messagebox.showinfo("Éxito", "Cliente agregado correctamente")
                except Error as e:
                    messagebox.showerror("Error", f"Error al agregar cliente: {e}")
                finally:
                    conn.close()
        
        btn_guardar = tk.Button(btn_frame, text="Guardar", command=guardar_cliente)
        btn_guardar.pack(side='left', padx=5)
        
        btn_cancelar = tk.Button(btn_frame, text="Cancelar", command=add_window.destroy)
        btn_cancelar.pack(side='left', padx=5)
    
    def editar_cliente(self):
        selected = self.tree.selection()
        if not selected or len(selected) > 1:
            messagebox.showwarning("Advertencia", "Seleccione un solo cliente para editar")
            return
        
        # Obtener datos del cliente seleccionado
        cliente_id = self.tree.item(selected[0], 'values')[0]
        conn = create_connection()
        if conn is not None:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
                cliente = cursor.fetchone()
                
                if cliente:
                    # Ventana de edición
                    edit_window = tk.Toplevel(self.window)
                    edit_window.title("Editar Cliente")
                    
                    # Campos del formulario
                    campos = [
                        ("ID:", "id", True),
                        ("Nombre*:", "nombre", False),
                        ("Dirección:", "direccion", False),
                        ("Teléfono:", "telefono", False),
                        ("Email:", "email", False),
                        ("RFC:", "rfc", False)
                    ]
                    
                    entries = {}
                    for i, (label, field, readonly) in enumerate(campos):
                        tk.Label(edit_window, text=label).grid(row=i, column=0, padx=5, pady=5, sticky='e')
                        entry = tk.Entry(add_window, width=40)
                        entry.grid(row=i, column=1, padx=5, pady=5)
                        entry.insert(0, cliente[i])
                        if readonly:
                            entry.config(state='readonly')
                        entries[field] = entry
                    
                    # Botones
                    btn_frame = tk.Frame(edit_window)
                    btn_frame.grid(row=len(campos), column=0, columnspan=2, pady=10)
                    
                    def actualizar_cliente():
                        # Validar datos
                        if not entries['nombre'].get():
                            messagebox.showerror("Error", "El nombre es obligatorio")
                            return
                        
                        # Actualizar en base de datos
                        try:
                            cursor.execute('''
                                UPDATE clientes SET
                                    nombre = ?,
                                    direccion = ?,
                                    telefono = ?,
                                    email = ?,
                                    rfc = ?
                                WHERE id = ?
                            ''', (
                                entries['nombre'].get(),
                                entries['direccion'].get(),
                                entries['telefono'].get(),
                                entries['email'].get(),
                                entries['rfc'].get(),
                                cliente_id
                            ))
                            conn.commit()
                            self.load_clientes()
                            edit_window.destroy()
                            messagebox.showinfo("Éxito", "Cliente actualizado correctamente")
                        except Error as e:
                            messagebox.showerror("Error", f"Error al actualizar cliente: {e}")
                    
                    btn_guardar = tk.Button(btn_frame, text="Guardar", command=actualizar_cliente)
                    btn_guardar.pack(side='left', padx=5)
                    
                    btn_cancelar = tk.Button(btn_frame, text="Cancelar", command=edit_window.destroy)
                    btn_cancelar.pack(side='left', padx=5)
                
            except Error as e:
                messagebox.showerror("Error", f"Error al cargar cliente: {e}")
            finally:
                conn.close()
    
    def eliminar_cliente(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione al menos un cliente para eliminar")
            return
        
        confirmar = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar los clientes seleccionados?")
        if confirmar:
            conn = create_connection()
            if conn is not None:
                try:
                    cursor = conn.cursor()
                    for item in selected:
                        cliente_id = self.tree.item(item, 'values')[0]
                        cursor.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
                    conn.commit()
                    self.load_clientes()
                    messagebox.showinfo("Éxito", "Clientes eliminados correctamente")
                except Error as e:
                    messagebox.showerror("Error", f"Error al eliminar clientes: {e}")
                finally:
                    conn.close()
    
    def exportar_excel(self):
        success, message = exportar_clientes_excel()
        if success:
            messagebox.showinfo("Éxito", message)
        else:
            messagebox.showerror("Error", message)