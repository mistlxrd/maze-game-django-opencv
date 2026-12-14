from django.db import models

# Create your models here.
class Personaje(models.Model):
    # Cada personaje se identifica por su id (automático) y por su nombre, que no se puede repetir
    nombre = models.CharField(max_length=50, unique=True)
    x = models.IntegerField(default=50)
    y = models.IntegerField(default=50)
    velocidad = models.IntegerField(default=15)
    imagen = models.ImageField(upload_to='static') # En prod no hacer esto, usar un bucket
    
    def __str__(self):
        return self.nombre
    
class PersonajeSeleccionado(models.Model):
    seleccionado = models.ForeignKey('Personaje', on_delete=models.CASCADE)
    laberinto_completado = models.BooleanField(default=False)
    capitulo_actual = models.IntegerField(default=1)

class Pared(models.Model):
    x = models.IntegerField(default=50)
    y = models.IntegerField(default=50)
    ancho = models.IntegerField(default=50)
    alto = models.IntegerField(default=50)