# LLM Calories Tracker

## Project Description
LLM Calories Tracker is now a Django-based web application designed to help users track their daily caloric intake and forecast future weight changes. By utilizing a locally hosted open-source language model (LLM), this app provides a unique interface where users can input their meals, and the LLM estimates the calorie content. The app then logs the user's weight and calculates calorie balance using the Basal Metabolic Rate (BMR). With historical data, it predicts potential weight changes over the next 30 days.

## Features
- **Django Interface**: The app provides a simple web interface for managing users and logging daily food intake and weight.
- **LLM-Based Calorie Estimation**: The app uses a gemini model for now to estimate the calorie content of food based on user input.
- **SQLite Database**: All user data, including food intake and weight records, are stored using SQLite.
- **Weight Forecasting**: The app uses the last 30 days of caloric data, applies simple exponential scaling, and predicts the user's weight trend for the next 30 days.

## Workflow
1. **User Management**: The app allows for the creation and management of user profiles.
2. **Daily Food Logging**: After selecting a user, you're redirected to a page where you can input the day's meals and receive calorie estimates from the LLM.
3. **Calorie Balance Calculation**: Once all meals and the user's weight for the day are logged, the backend computes the total calorie intake and compares it to the user's BMR.
4. **Weight Forecasting**: On the results page, the backend analyzes the past 30 days of data (or fewer if there isn't 30 days' worth of data) and predicts the user's weight change for the next 30 days using a basic exponential scaling method.

## Run It
1. Install dependencies with `pip install -r requirements.txt`.
2. Start the app with `python manage.py runserver`.
3. Open `http://127.0.0.1:8000/` in your browser.

The Django project is configured to reuse the existing `calories.db` file, and the tracker models are now represented through Django migrations so the schema is owned by Django going forward.

## Areas for Improvement
- **Improved Prediction Model**: The current forecasting method is simplistic. It could be enhanced by incorporating more sophisticated models trained on larger datasets.

## Images

![Screenshot](https://github.com/Sangameeee/Ai-calorie-tracker/blob/main/screenshots/1.png)

![Screenshot](https://github.com/Sangameeee/Ai-calorie-tracker/blob/main/screenshots/2.png)

![Screenshot](https://github.com/Sangameeee/Ai-calorie-tracker/blob/main/screenshots/3.png)

![Screenshot](https://github.com/Sangameeee/Ai-calorie-tracker/blob/main/screenshots/4.png)
