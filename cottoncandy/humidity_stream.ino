// 습도와 온도를 0.2초마다 "경과초 습도 온도" 한 줄씩 USB 글자로 보내는 프로그램
// 예: 12.4 52.31 24.10   (숫자만 보내서 Pi가 split()으로 바로 읽을 수 있다)

#include <Wire.h>
#include <Adafruit_BME280.h>

const byte SENSOR_ADDR = 0x76;           // i2c_check로 찾아낸 센서 주소
const unsigned long INTERVAL_MS = 200;   // 읽는 간격(0.2초)

Adafruit_BME280 bme;
unsigned long lastRead = 0;              // 마지막으로 읽은 시각

void setup() {
  Serial.begin(9600);                    // USB 통신 속도. breath.py와 같아야 함
  if (!bme.begin(SENSOR_ADDR)) {
    Serial.println("sensor not found");
    while (true) {}                      // 센서가 없으면 여기서 멈춘다
  }
  digitalWrite(SDA, LOW);                // Uno 내부 풀업 끄기(신호선이 3.3V를 넘지 않게)
  digitalWrite(SCL, LOW);

  // 변화가 늦게 보이지 않게 빠르게 읽는 설정
  bme.setSampling(Adafruit_BME280::MODE_NORMAL,
                  Adafruit_BME280::SAMPLING_X1,    // 온도
                  Adafruit_BME280::SAMPLING_NONE,  // 기압은 안 쓴다
                  Adafruit_BME280::SAMPLING_X1,    // 습도
                  Adafruit_BME280::FILTER_OFF,
                  Adafruit_BME280::STANDBY_MS_0_5);
}

void loop() {
  if (millis() - lastRead >= INTERVAL_MS) {
    lastRead = millis();
    Serial.print(lastRead / 1000.0, 1);          // 경과초
    Serial.print(' ');
    Serial.print(bme.readHumidity(), 2);         // 습도(%)
    Serial.print(' ');
    Serial.println(bme.readTemperature(), 2);    // 온도(도)
  }
}
