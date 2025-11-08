from wtforms import StringField, FloatField, EmailField, PasswordField, IntegerField, SelectField, RadioField, TextAreaField, SelectMultipleField, widgets
from wtforms.validators import InputRequired, NumberRange, Email
from wtforms import validators
from wtforms import Form
from flask_wtf import FlaskForm 

class ClienteForm(Form):
    nombre = StringField('Nombre',
        [validators.DataRequired(message="El nombre es obligatorio")])
    
    direccion = StringField('Dirección',
        [validators.DataRequired(message="La dirección es obligatoria")])
    
    telefono = StringField('Teléfono',
        [validators.DataRequired(message="El teléfono es obligatorio")])

class PizzaForm(Form):
    tamaño = RadioField('Tamaño', choices=[
        ('chica', 'Chica ($40)'), 
        ('mediana', 'Mediana ($80)'), 
        ('grande', 'Grande ($120)')
    ], validators=[validators.DataRequired()])
    
    ingredientes = SelectMultipleField('Ingredientes', choices=[
        ('jamon', 'Jamón ($10)'),
        ('piña', 'Piña ($10)'),
        ('champinones', 'Champiñones ($10)')
    ], option_widget=widgets.CheckboxInput(), 
       widget=widgets.ListWidget(prefix_label=False))
    
    cantidad = IntegerField('Número de pizzas',
        [validators.DataRequired(message="La cantidad es obligatoria"),
         validators.NumberRange(min=1, message="Debe ser al menos 1")])