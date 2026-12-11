// ============================================================================
// ANDES PAD v1.4 - firmware del mando (IND 474, Grupo 2)
// ESP32-S3 SuperMini. Se conecta por el USB-C al PC y aparece como "ANDES PAD".
//
// Dos modos (se elige al enchufar y queda guardado):
//   - MANDO   (por defecto): control de juegos USB con 8 botones + cruceta.
//                            Mantener START apretado al enchufar para volver a este modo.
//   - TECLADO: cada botón es una tecla (flechas, X, Z, S, A, Q, W, Enter, Shift),
//              para juegos o emuladores que no reconocen controles.
//              Mantener SELECT apretado al enchufar para pasar a este modo.
//   LED del módulo: verde = mando, azul = teclado. Se pone más brillante al apretar un botón.
//
// Ajustes en Arduino IDE (menú Herramientas). Ver instrucciones/3_FIRMWARE.md:
//   Placa: "ESP32S3 Dev Module"
//   USB Mode: "USB-OTG (TinyUSB)"          <- obligatorio, si no, no compila
//   USB CDC On Boot: "Enabled"
//   Upload Mode: "USB-OTG CDC (TinyUSB)"
//   Flash Size: "4MB (32Mb)"
//
// Cada botón une su GPIO con GND: INPUT_PULLUP, apretado = LOW. No hay resistencias externas.
// No usa librerías externas: solo las que trae el paquete "esp32" de Espressif (versión 2.x o 3.x).
// ============================================================================

#ifndef ARDUINO_USB_MODE
#error "Placa equivocada: elegir Herramientas > Placa > esp32 > ESP32S3 Dev Module."
#elif ARDUINO_USB_MODE == 1
#error "Falta un ajuste: Herramientas > USB Mode > USB-OTG (TinyUSB). Ver instrucciones/3_FIRMWARE.md."
#endif

#include "USB.h"
#include "USBHIDGamepad.h"
#include "USBHIDKeyboard.h"
#include <Preferences.h>
#include "driver/gpio.h"

// ---------------------------------------------------------------- ajustes que se pueden cambiar
// Cómo manda la cruceta en modo MANDO:
//   CRUCETA_HAT   = como cruceta (hat) estándar
//   CRUCETA_STICK = como el stick izquierdo (sirve en juegos que solo leen el stick)
//   CRUCETA_AMBOS = las dos cosas a la vez (recomendado: funciona en casi todo)
enum { CRUCETA_HAT, CRUCETA_STICK, CRUCETA_AMBOS };
const uint8_t MODO_CRUCETA = CRUCETA_AMBOS;

const uint32_t ANTIRREBOTE_MS = 15;  // tiempo que un botón debe quedar estable para contar

// FILTRO por la fuga entre las patitas del lado izquierdo (J2): esos 6 botones se leen en voltaje.
// Apretado de verdad ~0 V; "fantasma" por la fuga 1.3-1.9 V; suelto ~3.1 V. Ver DECISIONES.md (77).
const bool USAR_FILTRO = true;        // false = lectura normal 0/1 en todos (si la fuga se arregla)
const uint16_t UMBRAL_MV = 700;       // bajo esto = apretado
const uint16_t MARGEN_MV = 400;       // y a menos de esto del más bajo de ese lado
const uint8_t BRILLO_LED = 12;       // 0..255 (bajo para no encandilar)
#define DEPURAR 0                    // 1 = escribe cada botón en el Monitor Serie (115200)

// ---------------------------------------------------------------- pines (tabla de la PCB v1.4)
enum {
  BTN_UP, BTN_DOWN, BTN_LEFT, BTN_RIGHT,
  BTN_A, BTN_B, BTN_X, BTN_Y,
  BTN_SELECT, BTN_START, BTN_L, BTN_R,
  N_BOTONES
};

const uint8_t PIN[N_BOTONES] = {
  12, 9, 10, 11,   // UP, DOWN, LEFT, RIGHT
  5, 6, 2, 4,      // A, B, X, Y
  8, 7, 13, 1      // SELECT, START, L, R
};

const char* const NOMBRE[N_BOTONES] = {
  "UP", "DOWN", "LEFT", "RIGHT", "A", "B", "X", "Y", "SELECT", "START", "L", "R"
};

// Número de botón en el modo MANDO (0 = "botón 1" en Windows). -1 = es parte de la cruceta.
const int8_t BOTON_HID[N_BOTONES] = {
  -1, -1, -1, -1,  // cruceta
  1, 0, 3, 2,      // A (derecha)=2, B (abajo)=1, X (arriba)=4, Y (izquierda)=3
  8, 9, 4, 5       // SELECT=9, START=10, L=5, R=6
};
// Cambios despues de la prueba con usuarios (11-12-2026), en el orden estandar de los juegos
// (1 abajo, 2 derecha, 3 izquierda, 4 arriba, 5-6 L/R, 9 Select, 10 Start):
//  - B y A intercambiados: buscaban la accion principal abajo (la X de PlayStation) y estaba a la derecha.
//  - X e Y intercambiados: triangulo y cuadrado estaban invertidos.
//  - SELECT y START pasaron de 7-8 a 9-10: en los juegos funcionaban como gatillos.

// Tecla en el modo TECLADO (las mismas que usa RetroArch por defecto).
const uint8_t TECLA[N_BOTONES] = {
  KEY_UP_ARROW, KEY_DOWN_ARROW, KEY_LEFT_ARROW, KEY_RIGHT_ARROW,
  'x', 'z', 's', 'a',              // A, B, X, Y
  KEY_RIGHT_SHIFT, KEY_RETURN,     // SELECT, START
  'q', 'w'                         // L, R
};

const uint8_t PIN_LED = 48;  // LED RGB del módulo

// Botones del lado izquierdo del módulo (J2), los que tienen la fuga.
// Con el módulo nuevo (01-12-2026) solo quedó la fuga entre DOWN (GPIO9) y SELECT (GPIO8):
// apretando DOWN, SELECT queda en 1.32 V; apretando SELECT, DOWN queda en 2.0 V.
const bool ANALOGICO[N_BOTONES] = {
  false, true, false, false,   // UP, DOWN, LEFT, RIGHT
  false, false, false, false,  // A, B, X, Y
  true, false, false, false    // SELECT, START, L, R
};

// ---------------------------------------------------------------- estado
enum { MODO_MANDO = 0, MODO_TECLADO = 1 };
uint8_t modo = MODO_MANDO;

USBHIDGamepad mando;
USBHIDKeyboard teclado;
Preferences memoria;

bool estable[N_BOTONES];       // estado ya filtrado (true = apretado)
bool crudoAnterior[N_BOTONES];
uint32_t tCambio[N_BOTONES];
bool mandoPendiente = false;   // hay un cambio que todavía no se pudo mandar al PC
bool ledEncendido = false;

// ---------------------------------------------------------------- LED
void led(uint8_t r, uint8_t g, uint8_t b) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  rgbLedWrite(PIN_LED, r, g, b);
#else
  neopixelWrite(PIN_LED, r, g, b);
#endif
}

void actualizarLed(bool algunoApretado) {
  uint8_t v = algunoApretado ? (uint8_t)min(255, BRILLO_LED * 5) : BRILLO_LED;
  if (modo == MODO_MANDO) led(0, v, 0);
  else led(0, 0, v);
}

// ---------------------------------------------------------------- modo MANDO
bool enviarMando() {
  bool up = estable[BTN_UP] && !estable[BTN_DOWN];
  bool down = estable[BTN_DOWN] && !estable[BTN_UP];
  bool left = estable[BTN_LEFT] && !estable[BTN_RIGHT];
  bool right = estable[BTN_RIGHT] && !estable[BTN_LEFT];

  uint8_t hat = HAT_CENTER;
  if (up && right) hat = HAT_UP_RIGHT;
  else if (up && left) hat = HAT_UP_LEFT;
  else if (down && right) hat = HAT_DOWN_RIGHT;
  else if (down && left) hat = HAT_DOWN_LEFT;
  else if (up) hat = HAT_UP;
  else if (down) hat = HAT_DOWN;
  else if (left) hat = HAT_LEFT;
  else if (right) hat = HAT_RIGHT;

  int8_t x = right ? 127 : (left ? -127 : 0);
  int8_t y = down ? 127 : (up ? -127 : 0);   // en HID el eje Y crece hacia abajo

  if (MODO_CRUCETA == CRUCETA_HAT) { x = 0; y = 0; }
  if (MODO_CRUCETA == CRUCETA_STICK) { hat = HAT_CENTER; }

  uint32_t botones = 0;
  for (int i = 0; i < N_BOTONES; i++) {
    if (BOTON_HID[i] >= 0 && estable[i]) botones |= (1UL << BOTON_HID[i]);
  }
  return mando.send(x, y, 0, 0, 0, 0, hat, botones);
}

// ---------------------------------------------------------------- lectura con antirrebote
// Devuelve true si algún botón cambió de estado.
// Lectura cruda de todos los botones, con el filtro de voltaje en el lado izquierdo.
void leerCrudo(bool crudo[]) {
  uint16_t mv[N_BOTONES];
  uint16_t minimo = 9999;
  for (int i = 0; i < N_BOTONES; i++) {
    if (USAR_FILTRO && ANALOGICO[i]) {
      mv[i] = analogReadMilliVolts(PIN[i]);
      if (mv[i] < minimo) minimo = mv[i];
    }
  }
  for (int i = 0; i < N_BOTONES; i++) {
    if (USAR_FILTRO && ANALOGICO[i]) crudo[i] = (mv[i] < UMBRAL_MV) && (mv[i] < minimo + MARGEN_MV);
    else crudo[i] = digitalRead(PIN[i]) == LOW;
  }
}

void prepararPines() {
  for (int i = 0; i < N_BOTONES; i++) {
    pinMode(PIN[i], INPUT_PULLUP);
    if (USAR_FILTRO && ANALOGICO[i]) {
      analogReadMilliVolts(PIN[i]);              // deja el pin como entrada analógica
      gpio_pullup_en((gpio_num_t)PIN[i]);        // y le vuelve a poner el pull-up
      gpio_pulldown_dis((gpio_num_t)PIN[i]);
    }
  }
}

bool leerBotones() {
  bool huboCambio = false;
  uint32_t ahora = millis();
  bool lectura[N_BOTONES];
  leerCrudo(lectura);
  for (int i = 0; i < N_BOTONES; i++) {
    bool crudo = lectura[i];
    if (crudo != crudoAnterior[i]) {
      crudoAnterior[i] = crudo;
      tCambio[i] = ahora;
    } else if (crudo != estable[i] && ahora - tCambio[i] >= ANTIRREBOTE_MS) {
      estable[i] = crudo;
      huboCambio = true;
      if (modo == MODO_TECLADO) {
        if (crudo) teclado.press(TECLA[i]);
        else teclado.release(TECLA[i]);
      }
#if DEPURAR
      Serial.print(NOMBRE[i]);
      Serial.println(crudo ? " apretado" : " suelto");
#endif
    }
  }
  return huboCambio;
}

// ---------------------------------------------------------------- setup / loop
void setup() {
  analogReadResolution(12);
  prepararPines();
  delay(20);  // que se estabilicen los pull-up

  // Lee cómo están los botones al enchufar (un botón que ya está apretado no se manda hasta soltarlo).
  bool inicial[N_BOTONES];
  leerCrudo(inicial);
  for (int i = 0; i < N_BOTONES; i++) {
    estable[i] = crudoAnterior[i] = inicial[i];
    tCambio[i] = millis();
  }

  // Modo: el guardado, salvo que se mantenga SELECT (teclado) o START (mando) al enchufar.
  memoria.begin("andespad", false);
  uint8_t guardado = memoria.getUChar("modo", MODO_MANDO);
  modo = guardado;
  if (estable[BTN_SELECT] && !estable[BTN_START]) modo = MODO_TECLADO;
  else if (estable[BTN_START] && !estable[BTN_SELECT]) modo = MODO_MANDO;
  if (modo != MODO_MANDO && modo != MODO_TECLADO) modo = MODO_MANDO;
  if (modo != guardado) memoria.putUChar("modo", modo);
  memoria.end();

  USB.productName("ANDES PAD");
  USB.manufacturerName("UAI IND474 Grupo 2");
  if (modo == MODO_MANDO) mando.begin();
  else teclado.begin();
  USB.begin();

#if DEPURAR
  Serial.begin(115200);
  Serial.println(modo == MODO_MANDO ? "ANDES PAD en modo MANDO" : "ANDES PAD en modo TECLADO");
#endif

  // Saludo con el LED: 3 parpadeos del color del modo.
  for (int k = 0; k < 3; k++) {
    actualizarLed(true);
    delay(120);
    led(0, 0, 0);
    delay(120);
  }
  actualizarLed(false);
}

void loop() {
  if (leerBotones()) {
    if (modo == MODO_MANDO) mandoPendiente = true;
    bool alguno = false;
    for (int i = 0; i < N_BOTONES; i++) alguno = alguno || estable[i];
    if (alguno != ledEncendido) {
      ledEncendido = alguno;
      actualizarLed(alguno);
    }
  }
  // Si el PC todavía no estaba listo, se reintenta en la siguiente vuelta.
  if (mandoPendiente && enviarMando()) mandoPendiente = false;
  delay(1);
}
