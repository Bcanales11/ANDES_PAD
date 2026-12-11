// ANDES PAD v1.4 - prueba de botones CON FILTRO (IND 474, Grupo 2)
// Monitor Serie a 115200 baudios.
//
// Por qué existe: en la placa hay una fuga entre las patitas del lado izquierdo del ESP32 (J2). Al apretar LEFT,
// DOWN baja a ~1.4 V y SELECT a ~1.8 V en vez de quedarse en 3.3 V, y el ESP32 los lee como apretados.
// Filtro: los 6 botones de ese lado (UP, DOWN, LEFT, RIGHT, SELECT, L) se leen como VOLTAJE (ADC), no como 0/1.
//   - Botón apretado de verdad: ~0 V.   Botón "fantasma" por la fuga: 1.3-1.9 V.   Suelto: ~3.1 V o más.
//   - Cuenta como apretado solo si está bajo UMBRAL_MV y, además, cerca del más bajo de ese lado (MARGEN_MV).
//   - Antirrebote: tiene que repetirse 3 lecturas seguidas (30 ms).
// Los otros 6 (A, B, X, Y, START, R) no tienen el problema y se leen normal.
//
// Cada 1 s imprime el voltaje de los 6 botones del lado izquierdo: sirve para ver si la fuga sigue.
// Arduino IDE: placa "ESP32S3 Dev Module", "USB CDC On Boot: Enabled".

#include "driver/gpio.h"

const uint16_t UMBRAL_MV = 700;   // bajo esto = apretado (el fantasma más bajo medido fue 1370 mV)
const uint16_t MARGEN_MV = 400;   // debe estar a menos de esto del botón más bajo de ese lado
const uint8_t LECTURAS_IGUALES = 3;

struct Boton {
  const char* nombre;
  uint8_t pin;
  bool analogico;  // true = lado izquierdo (J2), se lee en voltaje
};

const Boton BOTONES[] = {
  // Módulo nuevo (01-12-2026): solo DOWN y SELECT tienen la fuga (1.32 V y 2.0 V medidos).
  {"UP", 12, false},   {"DOWN", 9, true},   {"LEFT", 10, false}, {"RIGHT", 11, false},
  {"A", 5, false},     {"B", 6, false},     {"X", 2, false},     {"Y", 4, false},
  {"SELECT", 8, true}, {"START", 7, false}, {"L", 13, false},    {"R", 1, false},
};
const int N = sizeof(BOTONES) / sizeof(BOTONES[0]);

bool estado[N];        // estado ya filtrado
bool candidato[N];
uint8_t repeticiones[N];
uint16_t mv[N];
uint32_t ultimoReporte = 0;

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  for (int i = 0; i < N; i++) {
    pinMode(BOTONES[i].pin, INPUT_PULLUP);
    if (BOTONES[i].analogico) {
      analogReadMilliVolts(BOTONES[i].pin);              // deja el pin como entrada analógica
      gpio_pullup_en((gpio_num_t)BOTONES[i].pin);        // y le vuelve a poner la resistencia de pull-up
      gpio_pulldown_dis((gpio_num_t)BOTONES[i].pin);
    }
    estado[i] = candidato[i] = false;
    repeticiones[i] = 0;
  }
  delay(1500);
  Serial.println("ANDES PAD: prueba CON FILTRO. Aprieta cada boton.");
  Serial.println("Si sin apretar nada algun voltaje sale bajo 2500 mV, avisar (el pull-up no quedo activo).");
}

void loop() {
  // 1) Leer voltajes del lado izquierdo y buscar el más bajo.
  uint16_t minimo = 9999;
  for (int i = 0; i < N; i++) {
    if (BOTONES[i].analogico) {
      mv[i] = analogReadMilliVolts(BOTONES[i].pin);
      if (mv[i] < minimo) minimo = mv[i];
    }
  }

  // 2) Decidir cada botón y aplicar el antirrebote.
  for (int i = 0; i < N; i++) {
    bool ahora;
    if (BOTONES[i].analogico) {
      ahora = (mv[i] < UMBRAL_MV) && (mv[i] < minimo + MARGEN_MV);
    } else {
      ahora = digitalRead(BOTONES[i].pin) == LOW;
    }
    if (ahora == candidato[i]) {
      if (repeticiones[i] < LECTURAS_IGUALES) repeticiones[i]++;
    } else {
      candidato[i] = ahora;
      repeticiones[i] = 1;
    }
    if (repeticiones[i] >= LECTURAS_IGUALES && candidato[i] != estado[i]) {
      estado[i] = candidato[i];
      Serial.print(BOTONES[i].nombre);
      Serial.println(estado[i] ? " apretado" : " suelto");
    }
  }

  // 3) Cada 1 s, mostrar los voltajes del lado izquierdo.
  if (millis() - ultimoReporte >= 1000) {
    ultimoReporte = millis();
    Serial.print("   mV ->");
    for (int i = 0; i < N; i++) {
      if (BOTONES[i].analogico) {
        Serial.print(" ");
        Serial.print(BOTONES[i].nombre);
        Serial.print("=");
        Serial.print(mv[i]);
      }
    }
    Serial.println();
  }
  delay(10);
}
