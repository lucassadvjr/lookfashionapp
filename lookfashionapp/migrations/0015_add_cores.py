from django.db import migrations

def add_cores(apps, schema_editor):
    Cor = apps.get_model('lookfashionapp', 'Cor')  # Obtém o modelo
    cores = [
        {"nome": "Vermelho", "codigo_hex": "#FF0000"},
        {"nome": "Azul", "codigo_hex": "#0000FF"},
        {"nome": "Verde", "codigo_hex": "#008000"},
        {"nome": "Amarelo", "codigo_hex": "#FFFF00"},
        {"nome": "Preto", "codigo_hex": "#000000"},
        {"nome": "Branco", "codigo_hex": "#FFFFFF"},
    ]

    for cor in cores:
        Cor.objects.using(schema_editor.connection.alias).get_or_create(**cor)

class Migration(migrations.Migration):
    dependencies = [
        ('lookfashionapp', '0014_cor_codigo_hex_alter_cor_nome'),  # Ajuste o nome conforme necessário
    ]

    operations = [
        migrations.RunPython(add_cores, migrations.RunPython.noop),
    ]