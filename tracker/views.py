from datetime import datetime

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from prediction import predict_weight_change
from prompt import get_calories_from_llm

from .models import AppUser, TimeEntry


def calculate_bmr(age, height, weight, gender):
	if gender == 'male':
		return round(88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age))
	if gender == 'female':
		return round(447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age))
	raise ValueError('Invalid gender')


def index(request):
	users = AppUser.objects.order_by('id')
	return render(request, 'index.html', {'users': users})


@require_POST
def create_user(request):
	try:
		name = request.POST.get('name', '').strip()
		age = int(request.POST.get('age'))
		height = float(request.POST.get('height'))
		weight = float(request.POST.get('weight'))
		gender = request.POST.get('gender', '').strip().lower()
		bmr_value = request.POST.get('bmr')

		if not name:
			raise ValueError('Missing required fields')

		if bmr_value:
			bmr = int(float(bmr_value))
		else:
			bmr = calculate_bmr(age, height, weight, gender)

		AppUser.objects.create(name=name, bmr=bmr)
		return redirect('index')
	except (TypeError, ValueError) as error:
		return JsonResponse({'error': str(error)}, status=400)


def diet(request, user_id):
	get_object_or_404(AppUser, pk=user_id)
	return render(request, 'diet.html', {'user_id': user_id})


@csrf_exempt
@require_POST
def get_calories(request):
	food_text = request.POST.get('food', '').strip()
	food_photo = request.FILES.get('food_photo')

	if not food_text and not food_photo:
		return JsonResponse({'error': 'Missing food item'}, status=400)

	try:
		calories = get_calories_from_llm(food_text, food_photo)
		return JsonResponse({'calories': calories})
	except RuntimeError as error:
		return JsonResponse({'error': str(error)}, status=503)


@require_POST
def add_diet(request):
	try:
		user_id = int(request.POST.get('user_id'))
		calories = float(request.POST.get('calories'))
		weight = float(request.POST.get('weight')) * 1000
		date_value = request.POST.get('date', '').strip()

		user = get_object_or_404(AppUser, pk=user_id)
		date = datetime.strptime(date_value, '%Y%m%d').date()
		formatted_date = int(date.strftime('%Y%m%d'))
		diff_calories = calories - user.bmr

		TimeEntry.objects.create(
			user=user,
			date=formatted_date,
			diff_calories=diff_calories,
			weight=round(weight),
		)

		return redirect('results', user_id=user_id)
	except (TypeError, ValueError) as error:
		return JsonResponse({'error': str(error)}, status=400)


def show_results(request, user_id):
	get_object_or_404(AppUser, pk=user_id)
	data = list(
		TimeEntry.objects.filter(user_id=user_id)
		.order_by('date', 'id')
		.values('user_id', 'id', 'date', 'diff_calories', 'weight')
	)

	try:
		prediction = predict_weight_change(data)
		error = None
	except ValueError as exc:
		prediction = []
		error = str(exc)

	historical_data = [
		{'date': str(entry['date']), 'weight': entry['weight']}
		for entry in data[-30:]
	]
	predicted_data = [
		{'date': entry['date'], 'weight': entry['predicted_weight']}
		for entry in prediction
	]

	return render(
		request,
		'results.html',
		{
			'user_id': user_id,
			'historical_data': historical_data,
			'predicted_data': predicted_data,
			'error': error,
		},
	)
