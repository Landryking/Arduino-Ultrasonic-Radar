#include <Servo.h>

Servo radarServo;

const int trigPin = 9;
const int echoPin = 10;

long duration;
float distance;

void setup(){
  Serial.begin(9600);

  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);

  radarServo.attach(6);

  Serial.println("=== RADAR SYSTEM STARTED ===");
}

void loop(){
  for (int angle = 0; angle <= 180; angle +=5){

    radarServo.write(angle);
    delay(100);

    digitalWrite(trigPin, LOW);
    delayMicroseconds(2);

    digitalWrite(trigPin, HIGH);
    delayMicroseconds(10);
    digitalWrite(trigPin, LOW);

    duration = pulseIn(echoPin, HIGH, 30000UL);

    if (duration == 0){
      distance = -1;
    } else{
      distance = duration * 0.0343 / 2;
    }
    
    Serial.print("Angle:");
    Serial.print(angle);
    Serial.print("|Distance:");

    if(distance == -1){
      Serial.println("No echo");
    }else{
      Serial.print(distance);
      Serial.println(" cm");
    }

  }

  for (int angle = 180; angle >= 0; angle -=5){
    radarServo.write(angle);
    delay(100);

    digitalWrite(trigPin, LOW);
    delayMicroseconds(2);

    digitalWrite(trigPin, HIGH);
    delayMicroseconds(10);
    digitalWrite(trigPin, LOW);

    duration = pulseIn(echoPin, HIGH, 30000UL);
    if (duration == 0){
      distance = -1;
    }else{
      distance = duration * 0.0343 / 2;
    }

    Serial.print("Angle:");
    Serial.print(angle);
    Serial.print("|Distance:");

    if(distance == -1){
      Serial.println("No echo");
    }else{
      Serial.print(distance);
      Serial.println(" cm");
    }
  }
}







