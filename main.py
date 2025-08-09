import requests
import itertools
import string
import time
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the GitHub Personal Access Token (PAT) from the .env file
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')

# Check if the token is found
if not GITHUB_TOKEN:
    print("Error: GITHUB_TOKEN not found in .env file.")
    exit(1)

# Add authentication headers
headers = {
    'Authorization': f'token {GITHUB_TOKEN}'
}

# Function to check rate limit
def check_rate_limit():
    rate_limit_url = "https://api.github.com/rate_limit"
    response = requests.get(rate_limit_url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        remaining = data['resources']['core']['remaining']
        reset_time = data['resources']['core']['reset']
        print(f"Remaining requests: {remaining}")
        if remaining == 0:
            reset_in = reset_time - time.time()
            print(f"Rate limit reached. Sleeping for {reset_in} seconds...")
            time.sleep(reset_in + 10)  # Sleep until rate limit resets (plus a buffer)
    else:
        print("Error: Unable to check rate limit.")
        time.sleep(10)

def check_github_username(username):
    url = f"https://api.github.com/users/{username}"
    
    try:
        # Check the rate limit before making the request
        check_rate_limit()
        
        response = requests.get(url, headers=headers)
        
        if response.status_code == 404:
            print(f"The GitHub username '{username}' does not exist.")
            # Save the non-existent username to a file
            with open("non_existent_usernames.txt", "a") as file:
                file.write(f"{username}\n")
            input("Press Enter to continue to the next username...")  # Wait for Enter to continue
            return False  # Stop when the username does not exist
        elif response.status_code == 200:
            print(f"The GitHub username '{username}' exists!")
        else:
            print(f"Error: Unable to check username '{username}'. Status code: {response.status_code}")
    
    except requests.exceptions.RequestException as e:
        print(f"An error occurred for '{username}': {e}")
    return True  # Continue checking if the username exists

# Generate all usernames from 3 characters to 6 characters (i.e., aaa, aab, ..., zzz, aaaa, zzzz, etc.)
def generate_usernames():
    # Read the last non-existent username from the file
    last_non_existent_username = ""
    if os.path.exists("non_existent_usernames.txt"):
        with open("non_existent_usernames.txt", "r") as file:
            lines = file.readlines()
            if lines:
                last_non_existent_username = lines[-1].strip()  # Get the last line

    # Determine the starting point (the next username after the last non-existent one)
    start = 'aaa'  # Default start if no previous non-existent username found
    
    if last_non_existent_username:
        # Start from the next possible username after the last non-existent one
        start = increment_string(last_non_existent_username)

    print(f"Starting from: {start}")

    # Start checking usernames from the calculated starting point
    for length in range(3, 7):  # For lengths from 3 to 6 characters
        for username_tuple in itertools.product(string.ascii_lowercase, repeat=length):
            username = ''.join(username_tuple)
            if username >= start:  # Only check if it is >= the calculated start point
                if not check_github_username(username):
                    continue  # Skip this username and continue to the next one

# Function to increment the string lexicographically
def increment_string(s):
    s = list(s)
    for i in range(len(s)-1, -1, -1):
        if s[i] != 'z':
            s[i] = chr(ord(s[i]) + 1)
            return ''.join(s)
        s[i] = 'a'
    return ''.join(s)  # If all characters are 'z', increment length

# Automatically check and stop when a username does not exist
if __name__ == "__main__":
    try:
        generate_usernames()
    except KeyboardInterrupt:
        print("\nProcess interrupted. Exiting gracefully...")
        exit(0)
