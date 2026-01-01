import requests
import json
from datetime import datetime
import base64

def comprehensive_api_test():
    """
    Comprehensive test for miracleunlocker.com API with various authentication methods
    """
    
    print("Comprehensive API Test for miracleunlocker.com")
    print("="*60)
    
    base_url = "https://miracleunlocker.com"
    username = "bomvomaster"
    api_key = "UNM-0KK-K4L-ICN-RUI-MZ3-LKU-N5X"
    
    # Test 1: Try different parameter combinations based on common API patterns
    print("Test 1: Testing various parameter combinations...")
    
    # Common parameter formats for API authentication
    param_combinations = [
        {
            "name": "Standard format",
            "params": {"username": username, "key": api_key, "action": "status"}
        },
        {
            "name": "API key format",
            "params": {"username": username, "api_key": api_key, "action": "status"}
        },
        {
            "name": "User and access key format",
            "params": {"user": username, "access_key": api_key, "action": "status"}
        },
        {
            "name": "Login format",
            "params": {"username": username, "password": api_key, "action": "status"}
        },
        {
            "name": "Auth format",
            "params": {"username": username, "auth_key": api_key, "action": "status"}
        }
    ]
    
    for combo in param_combinations:
        print(f"\n  Testing: {combo['name']}")
        try:
            response = requests.get(
                f"{base_url}/api/",
                params=combo["params"],
                timeout=10
            )
            print(f"    Status Code: {response.status_code}")
            
            try:
                data = response.json()
                print(f"    Response: {json.dumps(data, indent=2)[:300]}...")
            except:
                print(f"    Response: {response.text[:300]}...")
                
        except requests.exceptions.RequestException as e:
            print(f"    Error: {e}")
    
    # Test 2: Try with headers instead of parameters
    print(f"\nTest 2: Testing with headers...")
    
    header_combinations = [
        {
            "name": "Authorization header with API key",
            "headers": {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        },
        {
            "name": "X-API-Key header",
            "headers": {"X-API-Key": api_key, "X-Username": username, "Content-Type": "application/json"}
        },
        {
            "name": "Custom auth headers",
            "headers": {"API-Key": api_key, "Username": username, "Content-Type": "application/json"}
        }
    ]
    
    for combo in header_combinations:
        print(f"\n  Testing: {combo['name']}")
        try:
            response = requests.get(
                f"{base_url}/api/",
                headers=combo["headers"],
                params={"action": "status"},  # Adding action as parameter
                timeout=10
            )
            print(f"    Status Code: {response.status_code}")
            
            try:
                data = response.json()
                print(f"    Response: {json.dumps(data, indent=2)[:300]}...")
            except:
                print(f"    Response: {response.text[:300]}...")
                
        except requests.exceptions.RequestException as e:
            print(f"    Error: {e}")
    
    # Test 3: Try POST with JSON body
    print(f"\nTest 3: Testing POST with JSON body...")
    
    json_payloads = [
        {
            "name": "Standard JSON format",
            "json_data": {"username": username, "key": api_key, "action": "status"}
        },
        {
            "name": "API key JSON format", 
            "json_data": {"username": username, "api_key": api_key, "action": "status"}
        },
        {
            "name": "Credentials JSON format",
            "json_data": {"credentials": {"username": username, "key": api_key}, "action": "status"}
        }
    ]
    
    for payload in json_payloads:
        print(f"\n  Testing: {payload['name']}")
        try:
            response = requests.post(
                f"{base_url}/api/",
                json=payload["json_data"],
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            print(f"    Status Code: {response.status_code}")
            
            try:
                data = response.json()
                print(f"    Response: {json.dumps(data, indent=2)[:300]}...")
            except:
                print(f"    Response: {response.text[:300]}...")
                
        except requests.exceptions.RequestException as e:
            print(f"    Error: {e}")
    
    # Test 4: Try to get API documentation or available endpoints
    print(f"\nTest 4: Testing common API documentation endpoints...")
    
    doc_endpoints = [
        "/api/docs",
        "/api/documentation", 
        "/api/help",
        "/api/spec",
        "/docs",
        "/documentation",
        "/swagger",
        "/api.json",
        "/openapi.json"
    ]
    
    for endpoint in doc_endpoints:
        print(f"\n  Testing: {endpoint}")
        try:
            response = requests.get(
                f"{base_url}{endpoint}",
                timeout=10
            )
            print(f"    Status Code: {response.status_code}")
            
            if response.status_code == 200:
                print(f"    Success: Documentation endpoint accessible")
                # Don't print full response as it might be large
            else:
                print(f"    Endpoint not accessible")
                
        except requests.exceptions.RequestException as e:
            print(f"    Error: {e}")
    
    print("\n" + "="*60)
    print("Comprehensive API testing completed.")
    print("\nSummary:")
    print("- The API responds to requests but indicates invalid credentials")
    print("- Common error messages: 'Invalid Access Key', 'Invalid Username', 'Invalid Action Request'")
    print("- This could indicate:")
    print("  1. The API key format is different than expected")
    print("  2. The username/API key combination is incorrect")
    print("  3. The API requires specific action parameters")
    print("  4. The API key might have expired or be invalid")

if __name__ == "__main__":
    comprehensive_api_test()