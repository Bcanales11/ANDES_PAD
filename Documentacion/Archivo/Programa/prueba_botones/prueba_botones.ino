// ANDES PAD v1.4 - firmware de prueba de botones (IND 474, Grupo 2)
// Muestra en el Monitor Serie (115200 baudios) cada boton que se aprieta o se suelta.
// Sirve para comprobar la placa soldada antes de cargar el firmware del mando.
//
// Arduino IDE: placa "ESP32S3 Dev Module", "USB CDC On Boot: Enabled".
// Cada boton une su GPIO con GND: pinMode(pin, INPUT_PULLUP) y apretado = LOW.

struct Boton {
  const char* nombre;
  uint8_t pin;
};

const Boton BOTONES[] = {
  {"UP", 12}, {"DOWN", 9}, {"LEFT", 10}, {"RIGHT", 11},
  {"A", 5},   {"B", 6},    {"X", 2},     {"Y", 4},
  {"SELECT", 8}, {"START", 7}, {"L", 13}, {"R", 1},
};
const int N = sizeof(BOTONES) / sizeof(BOTONES[0]);
bool apretadoAntes[N];

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < N; i++) {
    pinMode(BOTONES[i].pin, INPUT_PULLUP);
    apretadoAntes[i] = false;
  }
  delay(1500);  // tiempo para abrir el Monitor Serie
  Serial.println("ANDES PAD: prueba de botones. Aprieta cada uno.");
}

void loop() {
  for (int i = 0; i < N; i++) {
    bool apretado = digitalRead(BOTONES[i].pin) == LOW;
    if (apretado != apretadoAntes[i]) {
      Serial.print(BOTONES[i].nombre);
      Serial.println(apretado ? " apretado" : " suelto");
      apretadoAntes[i] = apretado;
    }
  }
  delay(10);  // antirrebote simple
}
