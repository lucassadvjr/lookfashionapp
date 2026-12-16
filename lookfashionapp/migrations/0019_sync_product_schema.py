from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("lookfashionapp", "0018_decimal_money")]
    operations = [
        migrations.AlterModelOptions(name="produto", options={}),
        migrations.AlterField(model_name="produto", name="imagem",
            field=models.ImageField(blank=True, null=True, upload_to="produtos/")),
        migrations.AlterField(model_name="produto", name="slug",
            field=models.SlugField(blank=True, unique=True)),
    ]
