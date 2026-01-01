import requests
import json
from datetime import datetime

def test_miracleunlocker_api():
    """
    Test the miracleunlocker.com API with the provided credentials
    Username: bomvomaster
    API Key: UNM-0KK-K4L-ICN-RUI-MZ3-LKU-N5X
    """
    
    print("Testing miracleunlocker.com API...")
    print("="*50)
    
    # API base URL
    base_url = "https://miracleunlocker.com"
    
    # Authentication credentials
    username = "bomvomaster"
    api_key = "UNM-0KK-K4L-ICN-RUI-MZ3-LKU-N5X"
    
    # For this specific API, it seems to expect username and API key as parameters
    # rather than in headers, based on the error messages
    params = {
        "username": username,
        "key": api_key,
        "action": "status"  # Default action to test
    }
    
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "API-Manager-Test-Script/1.0"
    }
    
    # Test 1: Check if the base URL is accessible
    print("Test 1: Checking if base URL is accessible...")
    try:
        response = requests.get(base_url, timeout=10)
        print(f"  Status Code: {response.status_code}")
        print(f"  Response: {response.status_code == 200 and 'SUCCESS' or 'FAILED'}")
        if response.status_code == 200:
            print("  Base URL is accessible")
        else:
            print(f"  Base URL returned status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"  Error accessing base URL: {e}")
    
    # Test 1b: Check API with credentials
    print("\nTest 1b: Checking API with credentials...")
    try:
        response = requests.get(base_url + "/api/", params=params, timeout=10)
        print(f"  Status Code: {response.status_code}")
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"  Response: {json.dumps(data, indent=2)[:500]}...")
            except:
                print(f"  Response: {response.text[:500]}...")
        else:
            print(f"  Base URL returned status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"  Error accessing API with credentials: {e}")
    
    print()
    
    # Test 2: Try common API endpoints with authentication
    common_endpoints = [
        "/api/",
        "/api/v1/",
        "/api/v2/",
        "/api/status",
        "/api/info",
        "/api/me",
        "/api/user",
        "/api/account"
    ]
    
    print("Test 2: Testing common API endpoints...")
    for endpoint in common_endpoints:
        full_url = base_url + endpoint
        print(f"  Testing {endpoint}...")
        
        try:
            response = requests.get(full_url, params=params, timeout=10)
            print(f"    Status Code: {response.status_code}")
            
            # Try to parse JSON response
            try:
                data = response.json()
                print(f"    Response Data: {json.dumps(data, indent=2)[:200]}...")
            except:
                print(f"    Response Text: {response.text[:200]}...")
                
        except requests.exceptions.RequestException as e:
            print(f"    Error: {e}")
        
        print()
    
    # Test 3: Try POST request to see if API accepts data
    print("Test 3: Testing POST request to common endpoints...")
    for endpoint in ["/api/", "/api/v1/", "/api/v2/"]:
        full_url = base_url + endpoint
        print(f"  Testing POST to {endpoint}...")
        
        try:
            response = requests.post(
                full_url, 
                params=params,
                json={"test": "data", "timestamp": datetime.now().isoformat()},
                timeout=10
            )
            print(f"    Status Code: {response.status_code}")
            
            try:
                data = response.json()
                print(f"    Response: {json.dumps(data, indent=2)[:200]}...")
            except:
                print(f"    Response: {response.text[:200]}...")
                
        except requests.exceptions.RequestException as e:
            print(f"    Error: {e}")
        
        print()
    
    # Test 4: Try with parameters in POST request
    print("Test 4: Testing with credentials as parameters in POST...")
    
    try:
        response = requests.post(
            base_url + "/api/",
            params=params,
            json={"test": "data", "timestamp": datetime.now().isoformat()},
            timeout=10
        )
        print(f"  Status Code: {response.status_code}")
        print(f"  Using credentials as parameters in POST")
        
        try:
            data = response.json()
            print(f"  Response: {json.dumps(data, indent=2)[:500]}...")
        except:
            print(f"  Response: {response.text[:500]}...")
    except requests.exceptions.RequestException as e:
        print(f"  Error: {e}")
    
    print()
    print("="*50)
    print("API testing completed.")

if __name__ == "__main__":
    test_miracleunlocker_api()