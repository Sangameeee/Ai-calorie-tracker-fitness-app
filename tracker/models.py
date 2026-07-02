from django.db import models


class AppUser(models.Model):
	name = models.CharField(max_length=255)
	bmr = models.IntegerField()

	class Meta:
		db_table = 'users'

	def __str__(self):
		return f'{self.name} ({self.id})'


class TimeEntry(models.Model):
	date = models.IntegerField()
	diff_calories = models.FloatField()
	weight = models.IntegerField()
	user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name='times', db_column='user_id')

	class Meta:
		db_table = 'time'

	def __str__(self):
		return f'{self.user_id} - {self.date}'
