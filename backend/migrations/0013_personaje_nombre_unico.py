from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('backend', '0012_personajeseleccionado_capitulo_actual'),
    ]

    operations = [
        migrations.AlterField(
            model_name='personaje',
            name='nombre',
            field=models.CharField(max_length=50, unique=True),
        ),
    ]
