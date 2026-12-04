
#include <ESP32Servo.h>

Servo servo1;
Servo servo2;
Servo servo3;
Servo servo4;

#define SERVO1_PIN 18
#define SERVO2_PIN 19
#define SERVO3_PIN 21
#define SERVO4_PIN 22

#define SERVO_COUNT 4

Servo* servos[SERVO_COUNT] = {
  &servo1, &servo2, &servo3, &servo4
};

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

  servos[0]->attach(SERVO1_PIN);
  servos[1]->attach(SERVO2_PIN);
  servos[2]->attach(SERVO3_PIN);
  servos[3]->attach(SERVO4_PIN);

  for (int i = 0; i < SERVO_COUNT; i++)
  {
    servos[i]->write(90);
  }

  Serial.println("Four Servo Controller Ready!");
}

void loop()
{
  if (Serial.available())
  {
    String message = Serial.readStringUntil('\n');
    message.trim();

    int angles[SERVO_COUNT];
    int startIndex = 0;

    for (int i = 0; i < SERVO_COUNT; i++)
    {
      int commaIndex = message.indexOf(',', startIndex);

      String angleText;

      if (i < SERVO_COUNT - 1)
      {
        if (commaIndex == -1)
          return;

        angleText = message.substring(startIndex, commaIndex);
        startIndex = commaIndex + 1;
      }
      else
      {
        if (commaIndex != -1)
          return;

        angleText = message.substring(startIndex);
      }

      angleText.trim();

      if (!validAngle(angleText))
        return;

      angles[i] = angleText.toInt();

      if (angles[i] < -90 || angles[i] > 90)
        return;
    }

    // Move all four servos
    for (int i = 0; i < SERVO_COUNT; i++)
    {
      servos[i]->write(90 - angles[i]);
    }
  }
}
