
#include <ESP32Servo.h>

Servo servo1;
Servo servo2;

#define SERVO1_PIN 18
#define SERVO2_PIN 19

bool validAngle(String value)
{
  if (value.length() == 0)
    return false;

  int start = 0;

  if (value[0] == '-')
    start = 1;

  if (start == value.length())
    return false;

  for (int i = start; i < value.length(); i++)
  {
    if (!isDigit(value[i]))
      return false;
  }

  return true;
}

void setup()
{
  Serial.begin(115200);

  servo1.attach(SERVO1_PIN);
  servo2.attach(SERVO2_PIN);

  servo1.write(90);
  servo2.write(90);

  Serial.println("ESP32 Servo Controller Ready!");
  Serial.println("Send two angles: angle1,angle2");
  Serial.println("Range: -90 to 90");
}

void loop()
{
  if (Serial.available())
  {
    String message = Serial.readStringUntil('\n');
    message.trim();

    int commaIndex = message.indexOf(',');

    if (commaIndex == -1)
    {
      Serial.println("Invalid format! Use angle1,angle2");
      return;
    }

    String angle1Text = message.substring(0, commaIndex);
    String angle2Text = message.substring(commaIndex + 1);

    angle1Text.trim();
    angle2Text.trim();

    if (!validAngle(angle1Text) || !validAngle(angle2Text))
    {
      Serial.println("Invalid angles!");
      return;
    }

    int angle1 = angle1Text.toInt();
    int angle2 = angle2Text.toInt();

    if (angle1 < -90 || angle1 > 90 ||
        angle2 < -90 || angle2 > 90)
    {
      Serial.println("Angles must be between -90 and 90!");
      return;
    }

    servo1.write(angle1 + 90);
    servo2.write(angle2 + 90);

    Serial.print("Servo 1: ");
    Serial.print(angle1);

    Serial.print(" | Servo 2: ");
    Serial.println(angle2);
  }
}
