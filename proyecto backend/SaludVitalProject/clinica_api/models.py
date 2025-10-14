from django.db import models

# clinica_api/models.py

# ==============================================================================
# Módulo de Modelos
# Define las entidades del sistema para la gestión de la clínica Salud Vital Ltda.
# Incluye las tablas base, relaciones y mejoras requeridas (CHOICES y tabla adicional).
# ==============================================================================

from django.db import models

# ------------------------------------------------------------------------------
# 1. Implementación de CHOICES (Mejora 1)
# Define opciones para el campo tipo_sangre en el modelo Paciente.
# ------------------------------------------------------------------------------
TIPO_SANGRE_CHOICES = (
    ('A+', 'A Positivo'),
    ('A-', 'A Negativo'),
    ('B+', 'B Positivo'),
    ('B-', 'B Negativo'),
    ('AB+', 'AB Positivo'),
    ('AB-', 'AB Negativo'),
    ('O+', 'O Positivo'),
    ('O-', 'O Negativo'),
)

# ------------------------------------------------------------------------------
# ENTIDADES BASE DEL DIAGRAMA
# ------------------------------------------------------------------------------

class Especialidad(models.Model):
    """
    Modelo para registrar las especialidades médicas disponibles en la clínica.
    """
    # id (PK) es creado automáticamente por Django
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nombre
    
    # Comentario: La relación 'tiene' con Medico se establece en la clase Medico.


class Medico(models.Model):
    """
    Modelo para registrar la información de los médicos.
    Relación de uno a muchos con Especialidad (FK).
    """
    # id (PK)
    nombre = models.CharField(max_length=50)
    apellido = models.CharField(max_length=50)
    rut = models.CharField(max_length=12, unique=True)
    correo = models.EmailField(max_length=100, unique=True)
    telefono = models.CharField(max_length=15, blank=True, null=True)
    activo = models.BooleanField(default=True)
    
    # especialidad_id (FK)
    especialidad = models.ForeignKey(Especialidad, on_delete=models.PROTECT)

    def __str__(self):
        return f'{self.nombre} {self.apellido}'
    
    # Comentario: La relación 'atiende' con Consulta_Medica se establece en la clase Consulta_Medica.


class Paciente(models.Model):
    """
    Modelo para registrar los datos personales de los pacientes.
    Incluye la implementación de CHOICES para el tipo_sangre.
    """
    # id (PK)
    rut = models.CharField(max_length=12, unique=True)
    nombre = models.CharField(max_length=50)
    apellido = models.CharField(max_length=50)
    fecha_nacimiento = models.DateField()
    
    # Uso de CHOICES (Mejora 1)
    tipo_sangre = models.CharField(max_length=3, choices=TIPO_SANGRE_CHOICES)
    
    correo = models.EmailField(max_length=100, blank=True, null=True)
    telefono = models.CharField(max_length=15, blank=True, null=True)
    direccion = models.CharField(max_length=255, blank=True, null=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.nombre} {self.apellido}'
    
    # Comentario: La relación 'realiza' con Consulta_Medica se establece en la clase Consulta_Medica.


class Consulta_Medica(models.Model):
    """
    Modelo central que registra una atención médica específica.
    Relaciona un paciente y un médico (ambos FK).
    """
    # id (PK)
    # paciente_id (FK) - Relación 'realiza'
    paciente = models.ForeignKey(Paciente, on_delete=models.PROTECT)
    
    # medico_id (FK) - Relación 'atiende'
    medico = models.ForeignKey(Medico, on_delete=models.PROTECT)
    
    fecha_consulta = models.DateTimeField()
    motivo = models.CharField(max_length=255)
    diagnostico = models.TextField()
    estado = models.CharField(max_length=50) # Ej: 'Pendiente', 'Finalizada'

    def __str__(self):
        return f'Consulta {self.id} de {self.paciente.nombre}'
    
    # Comentario: La relación 'genera' con Tratamiento se establece en la clase Tratamiento.

class Tratamiento(models.Model):
    """
    Modelo que detalla el tratamiento médico prescrito en una consulta.
    Relación de uno a uno con Consulta_Medica (FK).
    """
    # id (PK)
    # consulta_id (FK)
    consulta = models.OneToOneField(Consulta_Medica, on_delete=models.CASCADE)
    
    descripcion = models.TextField()
    duracion_dias = models.IntegerField()
    observaciones = models.TextField(blank=True, null=True)

    def __str__(self):
        return f'Tratamiento para consulta {self.consulta.id}'
    
    # Comentario: La relación 'incluye' con Receta_Medica se establece en la clase Receta_Medica.

class Medicamento(models.Model):
    """
    Modelo para registrar el stock de medicamentos disponibles en la clínica.
    """
    # id (PK)
    nombre = models.CharField(max_length=100)
    laboratorio = models.CharField(max_length=100)
    stock = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.nombre
    
    # Comentario: La relación 'se receta en' con Receta_Medica se establece en la clase Receta_Medica.

class Receta_Medica(models.Model):
    """
    Modelo intermedio que detalla la prescripción de un medicamento para un tratamiento.
    Relación de muchos a muchos a través de Tratamiento y Medicamento (ambos FK).
    """
    # id (PK)
    # tratamiento_id (FK)
    tratamiento = models.ForeignKey(Tratamiento, on_delete=models.CASCADE)
    
    # medicamento_id (FK)
    medicamento = models.ForeignKey(Medicamento, on_delete=models.PROTECT)
    
    dosis = models.CharField(max_length=100)
    frecuencia = models.CharField(max_length=100)
    duracion = models.CharField(max_length=100)

    def __str__(self):
        return f'Receta {self.id} - {self.medicamento.nombre}'

# ------------------------------------------------------------------------------
# NUEVA ENTIDAD ADICIONAL (Mejora 2)
# Permite categorizar consultas para facilitar reportes.
# ------------------------------------------------------------------------------

class CategoriaConsulta(models.Model):
    """
    Modelo para clasificar las consultas médicas por tipo (ej: Control, Urgencia, Examen).
    Esta es una mejora al modelo original, añadiendo una nueva tabla (Mejora 2).
    """
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nombre

# ------------------------------------------------------------------------------
# ACTUALIZACIÓN DE MODELO BASE PARA RELACIONAR LA MEJORA
# ------------------------------------------------------------------------------

# Añadir un FK a Consulta_Medica
Consulta_Medica.add_to_class('categoria', 
    models.ForeignKey(CategoriaConsulta, on_delete=models.PROTECT, null=True, blank=True)
)