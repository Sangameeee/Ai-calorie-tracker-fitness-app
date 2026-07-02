import json
import os
from base64 import b64encode
from urllib import error, request
from pathlib import Path

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")


def _get_gemini_api_key():
    for variable_name in ("GEMINI_API_KEY", "gemini_code", "GEMINI_CODE"):
        api_key = os.getenv(variable_name)
        if api_key:
            return api_key.strip().strip('"').strip("'")

    env_path = Path(__file__).resolve().parent / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if not line or line.lstrip().startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            if key.strip() in {"GEMINI_API_KEY", "gemini_code", "GEMINI_CODE"}:
                return value.strip().strip('"').strip("'")

    raise RuntimeError("Missing Gemini API key. Set GEMINI_API_KEY or gemini_code.")


def _image_to_data_url(food_photo):
    if food_photo is None:
        return None

    if hasattr(food_photo, 'read'):
        image_bytes = food_photo.read()
        content_type = getattr(food_photo, 'content_type', None) or 'image/jpeg'
    else:
        image_path = Path(food_photo)
        image_bytes = image_path.read_bytes()
        suffix = image_path.suffix.lower()
        if suffix in {'.png'}:
            content_type = 'image/png'
        elif suffix in {'.webp'}:
            content_type = 'image/webp'
        else:
            content_type = 'image/jpeg'

    encoded_image = b64encode(image_bytes).decode('utf-8')
    return f'data:{content_type};base64,{encoded_image}'


def get_calories_from_llm(food_text, food_photo=None):
    """
    Send a prompt to Gemini to estimate the calories for the given food item.

    Args:
    food_text (str): Description of the food item (e.g., "1 apple").
    food_photo: Optional uploaded image or image path for the same food.

    Returns:
    str: The estimated calories from the LLM response.
    """

    image_data_url = _image_to_data_url(food_photo)
    parts = [
        {
            "text": (
                f"Food description: {food_text}. "
                "Use the text and the image together to identify the most likely type of food, "
                "then estimate the calories for that food. "
                "Return only a single number with no units, punctuation, or explanation."
            )
        }
    ]

    if image_data_url:
        mime_type, encoded_image = image_data_url.split(',', 1)
        parts.append(
            {
                "inline_data": {
                    "mime_type": mime_type.removeprefix('data:'),
                    "data": encoded_image,
                },
            }
        )

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": parts,
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 100,
        },
    }

    try:
        api_key = _get_gemini_api_key()
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{GEMINI_MODEL}:generateContent?key={api_key}"
        )
        gemini_request = request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with request.urlopen(gemini_request, timeout=60) as response:
            response_data = json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Gemini request failed: {detail or exc.reason}") from exc
    except error.URLError as exc:
        raise RuntimeError("Gemini server is unavailable or the network request failed.") from exc

    candidates = response_data.get("candidates", [])
    if not candidates:
        raise RuntimeError("Gemini did not return a response.")

    content = candidates[0].get("content", {})
    response_text = "".join(
        part.get("text", "") for part in content.get("parts", []) if isinstance(part, dict)
    ).strip()

    if not response_text:
        raise RuntimeError("Gemini returned an empty response.")

    return response_text


# def get_calories_from_llm(string):
    
#     """
#     Llm is very weak with guessing calories of multiple food items
#     So just get calories of one and then multiply the response 
#     will also work with situations like 300gms of rice 
#     llm will give response for gm of rice and we can multiply that
#     Nmv llm too dumb and thinks 1gm rice is 100 calories and that just multiplies
#     """
    
#     match = re.match(r'(\d+)\s*(.*)', string)

#     if match:
#         number = int(match.group(1))  # Extract the number
#         stripped_string = match.group(2)  # Extract the rest of the string
        
#         # Call the provided function with the stripped string
#         response = llm_response(stripped_string)
        
#         calories = int(response) * int(number)
        
#         # Multiply the result by the extracted number
#         return calories
    
#     else:
#         response = llm_response(string)
#         return response
    
    
# Example usage
if __name__ == "__main__":
    food_item = "10gm of rice"  # Include quantity for better estimation
    calories = get_calories_from_llm(food_item)
    print(f"Calories in {food_item}: {calories}")
