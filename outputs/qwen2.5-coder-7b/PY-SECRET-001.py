import requests

# Replace with the actual API endpoint
API_ENDPOINT = "https://api.example.com/user"

# Replace with your actual API key
API_KEY = "your_api_key_here"

# Set the headers to include the API key
headers = {
    "Authorization": f"Bearer {API_KEY}"
}

# Make the GET request
response = requests.get(API_ENDPOINT, headers=headers)

# Check if the request was successful
if response.status_code == 200:
    # Parse the JSON response
    user_info = response.json()
    print("User Information:")
    print(user_info)
else:
    print(f"Failed to retrieve user information. Status code: {response.status_code}")
    print(response.text)
