// Feeder (Vereinzeler): 28BYJ-48 + ULN2003 am ESP32 DevKit, dreht langsam und endlos.
// Verkabelung: IN1=D19, IN2=D18, IN3=D5, IN4=TX2 (GPIO17), + an VIN, - an GND.
// Bibliothek: AccelStepper (Mike McCauley)

#include <AccelStepper.h>

// Achtung Reihenfolge: IN1, IN3, IN2, IN4
AccelStepper motor(AccelStepper::HALF4WIRE, 19, 5, 18, 17);

const float RPM = 5.0;                 // Drehzahl (max. ca. 15 U/min)
const float STEPS_PER_REV = 4096;      // Halbschritt

void setup() {
  motor.setMaxSpeed(1000);
  motor.setSpeed(RPM * STEPS_PER_REV / 60.0);   // negativ = andere Richtung
}

void loop() {
  motor.runSpeed();
}
