from flask import Flask
from datetime import datetime
import paho.mqtt.client as mqtt
import threading

app = Flask(__name__)

START_TIME = datetime.now()

latest_pir = "Нет данных"
latest_camera = "Нет данных"

wifi_rssi = "-"
wifi_networks = "-"


def on_message(client, userdata, msg):

    global latest_pir
    global latest_camera

    global wifi_rssi
    global wifi_networks

    payload = msg.payload.decode()

    if msg.topic == "classroom/motion":

        latest_pir = payload

    elif msg.topic == "classroom/camera":

        latest_camera = payload

    elif msg.topic == "classroom/wifi":

        try:

            parts = payload.split(",")

            wifi_rssi = parts[0]
            wifi_networks = parts[1]

        except:
            pass

    print(msg.topic, payload)


def mqtt_thread():

    client = mqtt.Client()

    client.on_message = on_message

    client.connect("localhost", 1883, 60)

    client.subscribe("classroom/motion")
    client.subscribe("classroom/camera")
    client.subscribe("classroom/wifi")

    client.loop_forever()


threading.Thread(
    target=mqtt_thread,
    daemon=True
).start()


@app.route("/")
def home():

    global latest_pir
    global latest_camera

    global wifi_rssi
    global wifi_networks

    try:

        with open("/home/xenia/events.log", "r") as file:

            logs = file.readlines()

    except:

        logs = ["Нет событий"]

    logs.reverse()

    elapsed = datetime.now() - START_TIME

    hours, remainder = divmod(
        elapsed.seconds,
        3600
    )

    minutes, seconds = divmod(
        remainder,
        60
    )

    timer = f"{hours:02}:{minutes:02}:{seconds:02}"

    html = f"""
    <html>

    <head>

        <title>Smart Classroom Monitor</title>

        <meta http-equiv="refresh" content="2">

    </head>

    <body style="
        font-family: Arial;
        background-color: #f2f2f2;
        padding: 30px;
    ">

        <h1>Система мониторинга аудитории</h1>

        <div style="
            background:white;
            padding:20px;
            border-radius:10px;
            margin-bottom:20px;
        ">

            <h2>PIR датчик движения</h2>

            <p style="
                color:red;
                font-size:24px;
                font-weight:bold;
            ">
                {latest_pir}
            </p>

        </div>

        <div style="
            background:white;
            padding:20px;
            border-radius:10px;
            margin-bottom:20px;
        ">

            <h2>Камера OpenCV</h2>

            <p style="
                color:blue;
                font-size:24px;
                font-weight:bold;
            ">
                {latest_camera}
            </p>

        </div>

        <div style="
            background:white;
            padding:20px;
            border-radius:10px;
            margin-bottom:20px;
        ">

            <h2>Таймер работы системы</h2>

            <p style="
                font-size:32px;
            ">
                {timer}
            </p>

        </div>

        <div style="
            background:white;
            padding:20px;
            border-radius:10px;
            margin-bottom:20px;
        ">

            <h2>Изображение с камеры</h2>

            <img
                src="/static/current.jpg?{timer}"
                width="640"
                style="
                    border-radius:10px;
                    border:1px solid #cccccc;
                "
            >

        </div>

        <div style="
            background:white;
            padding:20px;
            border-radius:10px;
            margin-bottom:20px;
        ">

            <h2>Wi-Fi мониторинг</h2>

            <p>
                RSSI:
                <b>{wifi_rssi} dBm</b>
            </p>

            <p>
                Найдено сетей:
                <b>{wifi_networks}</b>
            </p>

        </div>

        <div style="
            background:white;
            padding:20px;
            border-radius:10px;
        ">

            <h2>Последние события</h2>
    """

    for log in logs[:15]:

        html += f"""
        <p style="
            background:#eeeeee;
            padding:10px;
            border-radius:5px;
        ">
            {log}
        </p>
        """

    html += """
        </div>

    </body>

    </html>
    """

    return html


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000
    )