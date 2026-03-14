import requests
import time

battery = 30

def tap(card, battery):
    url = "http://127.0.0.1:8000/tap"
    url2 = f"http://127.0.0.1:8000/battery/{battery}"

    data = {"device": "Entrance", "card":str(card)}

    res = requests.post(url, json=data)
    res2= requests.get(url2)


    if res.status_code == 200:
        data = res.json()
        print(data)
    else:
        print("Error:", res.status_code, res.text)

    if res2.status_code == 200:
        print(res2.status_code)
        battery += 10
        if battery > 100:
            battery = 0
    else:
        print("error")
    return battery

time.sleep(1)
for x in range(0,10):
    battery = tap("123456", battery)
    time.sleep(1)
