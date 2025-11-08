from flask import Flask, make_response, render_template, request, jsonify
import json
import forms
from datetime import datetime

app = Flask(__name__)

# Ruta principal para registrar pedidos de pizza
@app.route('/', methods=['GET', 'POST'])
@app.route('/pedidos', methods=['GET', 'POST'])
def pedidos():
    # Inicializar variables
    nombre = ""
    direccion = ""
    telefono = ""
    fecha = datetime.now().strftime("%d-%m-%Y")
    total = 0
    mensaje_confirmacion = ""
    
    # Obtener datos de la cookie de ventas
    ventas_str = request.cookies.get('cookie_ventas')
    ventas = json.loads(ventas_str) if ventas_str else []
    
    # Obtener pizzas temporales de la cookie
    pizzas_temp_str = request.cookies.get('pizzas_temp')
    pizzas_temp = json.loads(pizzas_temp_str) if pizzas_temp_str else []
    
    # Formulario de cliente
    cliente_form = forms.ClienteForm(request.form)
    pizza_form = forms.PizzaForm(request.form)
    
    # Calcular ventas acumuladas por cliente
    ventas_acumuladas = {}
    for venta in ventas:
        nombre_cliente = venta['nombre']
        if nombre_cliente in ventas_acumuladas:
            ventas_acumuladas[nombre_cliente] += venta['total']
        else:
            ventas_acumuladas[nombre_cliente] = venta['total']
    
    # Calcular ventas totales del día
    ventas_del_dia = 0
    for venta in ventas:
        if venta['fecha'] == fecha:  # Solo ventas de hoy
            ventas_del_dia += venta['total']
    
    if request.method == 'POST':
        # Procesar agregar pizza
        if 'agregar' in request.form and pizza_form.validate():
            tamaño = pizza_form.tamaño.data
            ingredientes = pizza_form.ingredientes.data
            cantidad = pizza_form.cantidad.data
            
            # Calcular subtotal base por tamaño
            precios_tamaño = {'chica': 40, 'mediana': 80, 'grande': 120}
            subtotal_base = precios_tamaño[tamaño] * cantidad
            
            # Calcular costo adicional por ingredientes ($10 por cada ingrediente)
            costo_ingredientes = len(ingredientes) * 10 * cantidad
            subtotal_total = subtotal_base + costo_ingredientes
            
            # Formatear nombres de ingredientes para mostrar
            nombres_ingredientes = {
                'jamon': 'Jamón',
                'piña': 'Piña', 
                'champinones': 'Champiñones'
            }
            ingredientes_texto = ", ".join([nombres_ingredientes[i] for i in ingredientes]) if ingredientes else "Ninguno"
            
            # Agregar pizza a la lista temporal
            pizza = {
                'tamaño': tamaño,
                'ingredientes': ingredientes_texto,
                'cantidad_ingredientes': len(ingredientes),
                'cantidad_pizzas': cantidad,
                'subtotal_base': subtotal_base,
                'costo_ingredientes': costo_ingredientes,
                'subtotal': subtotal_total
            }
            pizzas_temp.append(pizza)
            
        # Procesar quitar pizza
        elif 'quitar' in request.form:
            indice = int(request.form.get('quitar'))
            if 0 <= indice < len(pizzas_temp):
                pizzas_temp.pop(indice)
        
        # Procesar terminar pedido
        elif 'terminar' in request.form and cliente_form.validate():
            nombre = cliente_form.nombre.data
            direccion = cliente_form.direccion.data
            telefono = cliente_form.telefono.data
            
            # Calcular total
            total = sum(pizza['subtotal'] for pizza in pizzas_temp)
            
            # Guardar en cookie de ventas
            venta = {
                'nombre': nombre,
                'direccion': direccion,
                'telefono': telefono,
                'fecha': fecha,
                'total': total,
                'pizzas': pizzas_temp.copy()
            }
            ventas.append(venta)
            
            # Mensaje de confirmación
            mensaje_confirmacion = f"¡Pedido Confirmado! Total a pagar: ${total}"
            
            # Limpiar pizzas temporales
            pizzas_temp.clear()
            
            # Actualizar ventas acumuladas
            if nombre in ventas_acumuladas:
                ventas_acumuladas[nombre] += total
            else:
                ventas_acumuladas[nombre] = total
            
            # Actualizar ventas del día
            ventas_del_dia += total
    
    # Calcular total actual
    total_actual = sum(pizza['subtotal'] for pizza in pizzas_temp)
    
    response = make_response(render_template(
        'pedidos.html', 
        cliente_form=cliente_form,
        pizza_form=pizza_form,
        pizzas=pizzas_temp,
        total=total_actual,
        nombre=nombre,
        direccion=direccion,
        telefono=telefono,
        fecha=fecha,
        mensaje_confirmacion=mensaje_confirmacion,
        ventas_acumuladas=ventas_acumuladas,
        ventas_del_dia=ventas_del_dia
    ))
    
    # Guardar en cookies
    response.set_cookie('pizzas_temp', json.dumps(pizzas_temp))
    response.set_cookie('cookie_ventas', json.dumps(ventas))
    
    return response

if __name__ == '__main__':
    app.run(debug=True)

app.secret_key = "dev-secret-key"