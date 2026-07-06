import requests

session = requests.Session()

url1 = "http://localhost:8000/register"
url2 = "http://localhost:8000/login"
url3 = "http://localhost:8000/delete"
url4 = "http://localhost:8000/logout"

account  = {
    "username": "TP",
    "password": "password"
}

wrong_password =  {
    "username": "TP",
    "password": "password1"
}

no_account =  {
    "username": "TP1",
    "password": "password1"
}

print(session.get(url4).json())
print(session.post(url1, json=account).json())
print(session.post(url1, json=account).json())
print(session.post(url2, json=no_account).json())
print(session.post(url2, json=account).json())
print(session.post(url2, json=wrong_password).json())
print(session.get(url4).json())
print(session.post(url2, json=account).json())
print(session.post(url3, json=wrong_password).json())
print(session.post(url3, json=account).json())