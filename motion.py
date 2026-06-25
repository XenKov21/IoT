import cv2
import paho.mqtt.publish as publish
import time
from datetime import datetime

# MQTT функция
def send_event(event):
    publish.single("classroom/camera", event, hostname="localhost")

# Сохранение лога
def save_log(event):

    current_time = datetime.now().strftime("%H:%M:%S")

    with open("events.log", "a") as file:
        file.write(f"{current_time} - {event}\n")

# Камера
cap = cv2.VideoCapture(0)

ret, frame1 = cap.read()
ret, frame2 = cap.read()

last_event_time = 0

while cap.isOpened():

    # Разница между кадрами
    diff = cv2.absdiff(frame1, frame2)

    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)

    blur = cv2.GaussianBlur(gray, (5,5), 0)

    _, thresh = cv2.threshold(
        blur,
        20,
        255,
        cv2.THRESH_BINARY
    )

    dilated = cv2.dilate(thresh, None, iterations=3)

    contours, _ = cv2.findContours(
        dilated,
        cv2.RETR_TREE,
        cv2.CHAIN_APPROX_SIMPLE
    )

    motion_detected = False

    for contour in contours:

        if cv2.contourArea(contour) > 1500:

            motion_detected = True

            (x, y, w, h) = cv2.boundingRect(contour)

            cv2.rectangle(
                frame1,
                (x, y),
                (x+w, y+h),
                (0,255,0),
                2
            )

    # ЕСЛИ ДВИЖЕНИЕ ЕСТЬ
    if motion_detected:

        cv2.putText(
            frame1,
            "MOTION",
            (10,30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,0,255),
            2
        )

        # MQTT раз в 3 секунды
        if time.time() - last_event_time > 3:

            send_event("motion detected")

            save_log("motion detected")

            print("MQTT: motion_detected")

            last_event_time = time.time()

    # ЕСЛИ ДВИЖЕНИЯ НЕТ
    else:

        cv2.putText(
            frame1,
            "NO MOTION",
            (10,30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            2
        )

        if time.time() - last_event_time > 3:

            send_event("no motion")

            save_log("no motion")

            print("MQTT: no_motion")

            last_event_time = time.time()
    cv2.imwrite("static/current.jpg", frame1)
    cv2.imshow("Motion Detection", frame1)

    frame1 = frame2
    ret, frame2 = cap.read()

    # ESC для выхода
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
