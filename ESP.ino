#include <WiFi.h>
#include <PubSubClient.h>

#define PIR_PIN 15
#define BUZZER 2
#define LED_PIN 4

const char* ssid = "QCRP_2.4";
const char* password = "1qazZSE$";

const char* mqtt_server = "192.168.0.84";

WiFiClient espClient;
PubSubClient client(espClient);

unsigned long lastWifiScan = 0;

void callback(char* topic, byte* payload, unsigned int length);

void setup_wifi() {

  Serial.println("Connecting WiFi");

  WiFi.begin(ssid, password);

  int attempts = 0;

  while (WiFi.status() != WL_CONNECTED && attempts < 20) {

    delay(500);
    Serial.print(".");
    attempts++;
  }

  if (WiFi.status() == WL_CONNECTED) {

    Serial.println();
    Serial.println("WiFi connected");
    Serial.print("IP: ");
    Serial.println(WiFi.localIP());

  } else {

    Serial.println();
    Serial.println("WiFi connection failed");
  }
}

void reconnect() {

  while (!client.connected()) {

    Serial.println("Connecting MQTT...");

    if (client.connect("ESP32Client")) {

      Serial.println("MQTT connected");

      client.subscribe("classroom/camera");

    } else {

      Serial.print("MQTT failed, rc=");
      Serial.println(client.state());

      delay(2000);
    }
  }
}

void setup() {

  Serial.begin(115200);

  pinMode(PIR_PIN, INPUT);

  pinMode(BUZZER, OUTPUT);
  digitalWrite(BUZZER, LOW);

  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  Serial.println("Start");

  setup_wifi();

  client.setServer(mqtt_server, 1883);
  client.setCallback(callback);
}

void loop() {

  if (!client.connected()) {
    reconnect();
  }

  client.loop();

  int state = digitalRead(PIR_PIN);

  if (state == HIGH) {

    Serial.println("MOTION");

    client.publish(
      "classroom/motion",
      "motion_detected"
    );

    digitalWrite(LED_PIN, HIGH);

    digitalWrite(BUZZER, HIGH);
    delay(300);
    digitalWrite(BUZZER, LOW);

    delay(1000);

    digitalWrite(LED_PIN, LOW);

  } else {

    Serial.println("NO MOTION");

    client.publish(
      "classroom/motion",
      "no_motion"
    );
  }

  if (millis() - lastWifiScan > 30000) {

    int rssi = WiFi.RSSI();
    int networks = WiFi.scanNetworks();

    String wifiData =
      String(rssi) +
      "," +
      String(networks);

    client.publish(
      "classroom/wifi",
      wifiData.c_str()
    );

    Serial.print("WiFi monitor: ");
    Serial.println(wifiData);

    lastWifiScan = millis();
  }

  delay(1000);
}

void callback(char* topic, byte* payload, unsigned int length) {

  String message = "";

  for (int i = 0; i < length; i++) {
    message += (char)payload[i];
  }

  Serial.print("MQTT: ");
  Serial.println(message);

  if (message == "motion detected") {

    digitalWrite(LED_PIN, HIGH);

    digitalWrite(BUZZER, HIGH);
    delay(500);
    digitalWrite(BUZZER, LOW);
  }

  if (message == "no motion") {

    digitalWrite(LED_PIN, LOW);
  }
}