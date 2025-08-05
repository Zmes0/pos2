from datetime import datetime
import os
from reportlab.lib.pagesizes import letter, mm
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from database import create_connection

def generar_ticket(no_venta, productos, total, recibido, cambio, cliente_id=None):
    # Crear directorio de tickets si no existe
    if not os.path.exists("tickets"):
        os.makedirs("tickets")
    
    # Nombre del archivo con fecha y número de venta
    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"tickets/ticket_{fecha}_{no_venta}.pdf"
    
    # Crear PDF
    c = canvas.Canvas(filename, pagesize=(70*mm, 297*mm))  # Tamaño ticket (70mm ancho)
    width, height = 70*mm, 297*mm
    
    # Configuraciones
    c.setFont("Helvetica-Bold", 10)
    
    # Encabezado
    c.drawCentredString(width/2, height-20, "Punto de Venta")  # Cambia por tu nombre de tienda
    c.setFont("Helvetica", 8)
    c.drawCentredString(width/2, height-30, "Dirección: ")  # Cambia por tu dirección
    c.drawCentredString(width/2, height-40, "Tel: ")  # Cambia por tu teléfono
    
    # Línea divisoria
    c.line(10, height-45, width-10, height-45)
    
    # Información de la venta
    c.setFont("Helvetica-Bold", 9)
    c.drawString(10, height-60, f"Ticket #: {no_venta}")
    c.drawString(10, height-75, f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
    # Información del cliente si existe
    if cliente_id:
        conn = create_connection()
        if conn is not None:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT nombre, rfc FROM clientes WHERE id = ?", (cliente_id,))
                cliente = cursor.fetchone()
                
                if cliente:
                    nombre, rfc = cliente
                    c.drawString(10, height-90, f"Cliente: {nombre}")
                    if rfc:
                        c.drawString(10, height-105, f"RFC: {rfc}")
            except Error as e:
                print(f"Error al obtener cliente: {e}")
            finally:
                conn.close()
    
    # Línea divisoria
    y_position = height-120 if not cliente_id else height-140
    c.line(10, y_position, width-10, y_position)
    
    # Encabezados de productos
    c.setFont("Helvetica-Bold", 8)
    c.drawString(10, y_position-15, "Cant.")
    c.drawString(30, y_position-15, "Descripción")
    c.drawString(width-40, y_position-15, "Total")
    
    # Detalle de productos
    y_position -= 30
    c.setFont("Helvetica", 8)
    for producto in productos:
        # Nombre del producto (puede requerir múltiples líneas)
        nombre = producto['producto']
        if len(nombre) > 20:
            nombre = nombre[:17] + "..."
        
        c.drawString(10, y_position, str(producto['cantidad']))
        c.drawString(30, y_position, nombre)
        c.drawString(width-40, y_position, f"${producto['total']:.2f}")
        y_position -= 15
    
    # Línea divisoria
    c.line(10, y_position-5, width-10, y_position-5)
    y_position -= 15
    
    # Totales
    c.setFont("Helvetica-Bold", 9)
    c.drawString(width-70, y_position, "Subtotal:")
    c.drawString(width-40, y_position, f"${total:.2f}")
    y_position -= 15
    
    c.drawString(width-70, y_position, "Recibido:")
    c.drawString(width-40, y_position, f"${recibido:.2f}")
    y_position -= 15
    
    c.drawString(width-70, y_position, "Cambio:")
    c.drawString(width-40, y_position, f"${cambio:.2f}")
    y_position -= 20
    
    # Mensaje final
    c.setFont("Helvetica-Oblique", 8)
    c.drawCentredString(width/2, y_position, "¡Gracias por su compra!")
    y_position -= 15
    c.drawCentredString(width/2, y_position, "Vuelva pronto")
    
    # Guardar PDF
    c.save()
    
    # Opcional: Abrir el ticket automáticamente
    try:
        os.startfile(filename)
    except:
        pass