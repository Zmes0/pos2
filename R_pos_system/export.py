import openpyxl
from openpyxl.styles import Font
from datetime import datetime
from sqlite3 import Error
from database import create_connection

def exportar_ventas_excel():
    """Exportar historial de ventas a Excel"""
    conn = create_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT v.no_venta, v.fecha, v.producto, v.cantidad, v.costo, v.total, 
                   COALESCE(c.nombre, 'General') as cliente_nombre
            FROM ventas v
            LEFT JOIN clientes c ON v.cliente_id = c.id
            ORDER BY v.fecha DESC
        ''')
        ventas = cursor.fetchall()

        if not ventas:
            return False, "No hay ventas para exportar"

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Ventas"

        headers = ["No. Venta", "Fecha", "Producto", "Cantidad", "Costo Unitario", "Total", "Cliente"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = openpyxl.styles.Font(bold=True)

        for row, venta in enumerate(ventas, 2):
            no_venta, fecha, producto, cantidad, costo, total, cliente = venta
            fecha_formateada = datetime.strptime(fecha, '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y %H:%M')
            
            ws.cell(row=row, column=1, value=no_venta)
            ws.cell(row=row, column=2, value=fecha_formateada)
            ws.cell(row=row, column=3, value=producto)
            ws.cell(row=row, column=4, value=cantidad)
            ws.cell(row=row, column=5, value=costo)
            ws.cell(row=row, column=6, value=total)
            ws.cell(row=row, column=7, value=cliente)

        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2)
            ws.column_dimensions[column_letter].width = adjusted_width

        filename = f"ventas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        wb.save(filename)
        return True, f"Datos exportados correctamente en {filename}"

    except Exception as e:
        return False, f"Error al exportar datos: {e}"
    finally:
        if conn:
            conn.close()

def exportar_clientes_excel():
    """Exportar lista de clientes a Excel"""
    conn = create_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT nombre, direccion, telefono, email, rfc, fecha_registro 
            FROM clientes 
            ORDER BY nombre
        ''')
        clientes = cursor.fetchall()

        if not clientes:
            return False, "No hay clientes para exportar"

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Clientes"

        headers = ["Nombre", "Dirección", "Teléfono", "Email", "RFC", "Fecha de Registro"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = openpyxl.styles.Font(bold=True)

        for row, cliente in enumerate(clientes, 2):
            nombre, direccion, telefono, email, rfc, fecha = cliente
            fecha_formateada = datetime.strptime(fecha, '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y')
            
            ws.cell(row=row, column=1, value=nombre)
            ws.cell(row=row, column=2, value=direccion if direccion else '')
            ws.cell(row=row, column=3, value=telefono if telefono else '')
            ws.cell(row=row, column=4, value=email if email else '')
            ws.cell(row=row, column=5, value=rfc if rfc else '')
            ws.cell(row=row, column=6, value=fecha_formateada)

        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2)
            ws.column_dimensions[column_letter].width = adjusted_width

        filename = f"clientes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        wb.save(filename)
        return True, f"Datos exportados correctamente en {filename}"

    except Exception as e:
        return False, f"Error al exportar datos: {e}"
    finally:
        if conn:
            conn.close()

def importar_ventas_desde_excel(archivo_excel):
    """Importa ventas desde un archivo Excel a la base de datos"""
    conn = create_connection()
    try:
        wb = openpyxl.load_workbook(archivo_excel)
        ws = wb.active
        cursor = conn.cursor()
        
        cursor.execute("SELECT MAX(no_venta) FROM ventas")
        max_no = cursor.fetchone()[0] or 0
        
        for row in ws.iter_rows(min_row=2, values_only=True):
            no_venta, fecha_str, producto, cantidad, costo, total, cliente_nombre = row
            
            if no_venta <= max_no:
                no_venta = max_no + 1
                max_no += 1
            
            fecha = datetime.strptime(fecha_str, '%d/%m/%Y %H:%M').strftime('%Y-%m-%d %H:%M:%S')
            
            cliente_id = None
            if cliente_nombre and cliente_nombre != 'General':
                cursor.execute("SELECT id FROM clientes WHERE nombre = ?", (cliente_nombre,))
                result = cursor.fetchone()
                if result:
                    cliente_id = result[0]
            
            cursor.execute('''
                INSERT INTO ventas (no_venta, fecha, producto, cantidad, costo, total, cliente_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (no_venta, fecha, producto, cantidad, costo, total, cliente_id))
        
        conn.commit()
        return True, "Ventas importadas correctamente"
    
    except Exception as e:
        return False, f"Error al importar ventas: {str(e)}"
    finally:
        if conn:
            conn.close()