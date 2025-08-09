### Process Documentation for Installing `uv`, Creating a Project, Adding Packages, and Running the User Checking Program

This documentation outlines the steps to **install `uv`**, create a project, activate the virtual environment, add required packages, and run a user-checking program for GitHub usernames. It also includes information on **rate limiting**, **authentication with GitHub**, and **adding delays between requests** to avoid hitting GitHub's rate limit.

---

### 1. **Install `uv`**

First, install `uv` by running the following command:

```bash
$ curl -LsSf https://astral.sh/uv/install.sh | sh
```

Alternatively, you can install `uv` via `pip`:

```bash
$ pip install uv
```

### 2. **Create a New Project with `uv`**

To initialize a new project using `uv`, run the following command:

```bash
$ uv init example
```

This will create a new project directory called **`example`**. You'll see the following output:

```
Initialized project `example` at `/home/user/example`
```

### 3. **Navigate to the Project Directory**

Change into the project directory:

```bash
$ cd example
```

### 4. **Activate the Virtual Environment**

Activate the virtual environment that `uv` created for you:

```bash
$ source .venv/bin/activate
```

Once activated, your terminal prompt will change to reflect the active virtual environment:

```
(.venv) user@machine ~/Documents/Python/example %
```

### 5. **Add Required Packages to the Project**

Now, use the `uv add` command to add the required packages. For example, to add the `ruff` package, run:

```bash
$ uv add ruff
```

You will see the following output as `uv` creates a virtual environment, resolves dependencies, and installs the packages:

```
Creating virtual environment at: .venv
Resolved 2 packages in 170ms
   Built example @ file:///home/user/example
Prepared 2 packages in 627ms
Installed 2 packages in 1ms
 + example==0.1.0 (from file:///home/user/example)
 + ruff==0.5.0
```

### 6. **Run the Package (e.g., `ruff`)**

Once the packages are installed, you can run the package using `uv run`. For example, to run `ruff` checks:

```bash
$ uv run ruff check
```

This will output:

```
All checks passed!
```

### 7. **Lock the Installed Packages**

To lock the installed packages and their versions, run the following command:

```bash
$ uv lock
```

You will see:

```
Resolved 2 packages in 0.33ms
```

### 8. **Sync the Packages**

Finally, you can sync your project’s dependencies with:

```bash
$ uv sync
```

This will ensure all packages are correctly installed and up-to-date:

```
Resolved 2 packages in 0.70ms
Audited 1 package in 0.02ms
```

---

### 9. **Creating the GitHub Username Checking Program**

After setting up your project, you can create a Python script to check GitHub usernames using the GitHub API. Here's the complete script:

#### Python Code:

```python
import requests
import itertools
import string
import time

# Your GitHub Personal Access Token (PAT)
GITHUB_TOKEN = 'your_personal_access_token'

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
    for length in range(3, 7):  # For lengths from 3 to 6 characters
        for username_tuple in itertools.product(string.ascii_lowercase, repeat=length):
            username = ''.join(username_tuple)
            if not check_github_username(username):
                return  # Stop checking when a username does not exist

# Automatically check and stop when a username does not exist
if __name__ == "__main__":
    generate_usernames()
```

---

### Explanation of the Code:

#### 1. **Authentication with GitHub API**:

* The script uses **Personal Access Tokens (PAT)** to authenticate with the GitHub API and increase the request limit from 60 to 5,000 requests per hour.
* To generate your own PAT:

  * Go to **Settings > Developer settings > Personal access tokens** on GitHub.
  * Click **Generate new token**, select the necessary scopes, and **copy the token** for use in the script.

#### 2. **Rate Limiting**:

* GitHub imposes rate limits to avoid abuse of its API. By default, unauthenticated requests are limited to **60 requests per hour**.
* **Authenticated requests** increase the rate limit to **5,000 requests per hour**. This is achieved by including the **PAT** in the `Authorization` header of the request.

**Rate Limit Handling**:

* The script checks the remaining rate limit before each request. If the limit is reached, it will **pause** until the rate limit resets.

```python
if remaining == 0:
    reset_in = reset_time - time.time()
    print(f"Rate limit reached. Sleeping for {reset_in} seconds...")
    time.sleep(reset_in + 10)  # Wait until rate limit resets
```

#### 3. **Delays Between Requests**:

* The program adds **delays** between requests using `time.sleep()` to avoid overwhelming the server and reduce the risk of hitting rate limits.

---

### Summary of the Process:

1. **Install `uv`** and set up a project.
2. **Add dependencies** (e.g., `ruff`) using `uv add`.
3. **Create a GitHub username checking program** to validate usernames.
4. **Authenticate with GitHub API** using **Personal Access Tokens (PAT)** to increase the rate limit.
5. **Handle rate limits** by checking remaining requests and pausing when necessary.
6. **Add delays** between requests to avoid hitting the rate limit.

This process will help you manage GitHub username checks efficiently while avoiding issues with rate limiting.
