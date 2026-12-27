import theatre.models
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('theatre', '0002_reservation_expires_at_reservation_status_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='reservation',
            name='expires_at',
            field=models.DateTimeField(default=theatre.models.default_reservation_expiration, help_text='The reservation is expired after this time.'),
        ),
    ]
