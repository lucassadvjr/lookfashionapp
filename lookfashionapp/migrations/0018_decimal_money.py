from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("lookfashionapp", "0017_alter_produto_options_alter_produto_cores_and_more"),
    ]
    operations = [
        migrations.AlterField(model_name=model, name=field,
            field=models.DecimalField(max_digits=12, decimal_places=2, **options))
        for model, field, options in [
            ("produto", "preco_mercado", {}),
            ("produto", "venda", {}),
            ("carro", "total", {"default": 0}),
            ("carroproduto", "subtotal", {"default": 0}),
            ("pedidoordem", "subtotal", {}),
            ("pedidoordem", "discount", {"default": 0}),
            ("pedidoordem", "total", {}),
        ]
    ]
