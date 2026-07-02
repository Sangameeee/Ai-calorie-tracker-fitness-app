from django.db import migrations, models
from django.db.models.deletion import CASCADE


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.CreateModel(
                    name='AppUser',
                    fields=[
                        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                        ('name', models.CharField(max_length=255)),
                        ('bmr', models.IntegerField()),
                    ],
                    options={
                        'db_table': 'users',
                    },
                ),
                migrations.CreateModel(
                    name='TimeEntry',
                    fields=[
                        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                        ('date', models.IntegerField()),
                        ('diff_calories', models.FloatField()),
                        ('weight', models.IntegerField()),
                        ('user', models.ForeignKey(db_column='user_id', on_delete=CASCADE, related_name='times', to='tracker.appuser')),
                    ],
                    options={
                        'db_table': 'time',
                    },
                ),
            ],
        ),
    ]