# Gerada pelo Django 6.1.2 em 02/11/2026 às 19:13.
"""Cria a estrutura inicial de itens simples no banco de dados."""

from django.db import migrations, models


class Migration(migrations.Migration):
    """Registra as operações que formam a migração inicial do aplicativo."""

    initial = True

    # Esta migração não depende de outras migrações do aplicativo.
    dependencies = [
    ]

    # Cria a tabela de itens e seus campos iniciais.
    operations = [
        migrations.CreateModel(
            name='Item',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=100)),
                ('descricao', models.TextField()),
                ('criado_em', models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
