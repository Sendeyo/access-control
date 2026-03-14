class Config():
    title = "ACCESS CONTROL API"
    description = "Api to control access with MQTT"
    version = "2.0.0"
    name = "SENDEYO"
    email = "maxsendeyo@gmail.com"
    website = ""
    tags = [
        {"name":"UI", "description":"User Interface Endpoints"},
        {"name":"SYSTEM", "description":"System Endpoints"},
        {"name":"MAIN", "description":"Main emdpoints"},
        {"name":"DOCS", "description":"Documents"},
        {"name":"Cards", "description":"Cards Management"},
        {"name":"Logs", "description":"Logs endpoints"},
    ]

class Mqtt():
    # address = "192.168.100.23"
    address = "0.0.0.0"
    port = 1883
    username = "admin"
    password = "admin"
    topic = "jas/tap"
    topic_responce = "jas/tap/responce"

class Setting():
    in_file = "files/in/Jastap.xlsx"
    data_file = "files/in/data.xlsx"
    template = "files/out/template.xlsx"
    server_url = "http://35.202.151.232:8000/taps/"



configs = Config()
mqtts = Mqtt()
settings = Setting()