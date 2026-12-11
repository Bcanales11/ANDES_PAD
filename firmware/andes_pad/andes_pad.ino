// Variante 2026-12-11: solo cambia BOTON_HID; conserva filtro probado.
// Compensacion temporal por voltaje. Todos los GPIO de botones se leen con ADC.
// Conserva pinout e HID; no repara la averia electrica. Compilar como esp32s3 USB OTG, CDC enabled.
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

// Compensacion por ADC independiente en los 12 botones.
// Pruebas del 10-12: contactos reales 0..51mV; SELECT fantasma con DOWN ~650mV.
const bool USAR_FILTRO = true;        // false = lectura normal 0/1 en todos (si la fuga se arregla)
const uint16_t UMBRAL_MV = 350;       // bajo esto = apretado
const uint16_t SOLTAR_MV = 500; // histeresis: liberar al alcanzar 0.5 V
const uint8_t BRILLO_LED = 12;       // 0..255 (bajo para no encandilar)
#define DEPURAR 1                    // 1 = escribe cada botón en el Monitor Serie (115200)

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
  1, 0, 3, 2,      // PCB A=Circulo->B1; B=X fisica->B0; X=Triangulo->B3; Y=Cuadrado->B2
  8, 9, 4, 7       // SELECT=B8; START=B9; L1=LB/B4 skill; R1=RT/B7 sprint
};

// Tecla en el modo TECLADO (las mismas que usa RetroArch por defecto).
const uint8_t TECLA[N_BOTONES] = {
  KEY_UP_ARROW, KEY_DOWN_ARROW, KEY_LEFT_ARROW, KEY_RIGHT_ARROW,
  'x', 'z', 's', 'a',              // A, B, X, Y
  KEY_RIGHT_SHIFT, KEY_RETURN,     // SELECT, START
  'q', 'w'                         // L, R
};

const uint8_t PIN_LED = 48;  // LED RGB del módulo

// Todos estos GPIO (1,2,4..13) son ADC en ESP32-S3. WiFi permanece apagado.
const bool ANALOGICO[N_BOTONES] = {
  true, true, true, true,
  true, true, true, true,
  true, true, true, true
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
uint16_t diagnosticoMv[N_BOTONES] = {};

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
  if (Serial && Serial.availableForWrite() >= 64) {
    Serial.printf("HID x=%d y=%d hat=%u botones=%08lx\n", x, y, hat, (unsigned long)botones);
  }
  return mando.send(x, y, 0, 0, 0, 0, hat, botones);
}

// ---------------------------------------------------------------- lectura con antirrebote
// Devuelve true si algún botón cambió de estado.
// Lectura analogica independiente. Los mV de ADC2 son aproximados, no mediciones de alimentacion.
uint16_t medianaMv(uint8_t pin) {
  uint16_t a = analogReadMilliVolts(pin);
  uint16_t b = analogReadMilliVolts(pin);
  uint16_t c = analogReadMilliVolts(pin);
  if (a > b) { uint16_t t=a; a=b; b=t; }
  if (b > c) { uint16_t t=b; b=c; c=t; }
  if (a > b) { uint16_t t=a; a=b; b=t; }
  return b;
}

void leerCrudo(bool crudo[]) {
  for (int i = 0; i < N_BOTONES; i++) {
    diagnosticoMv[i] = medianaMv(PIN[i]);
    // Umbral independiente por boton: permite diagonales y acciones simultaneas.
    // <350mV activa; >=500mV libera; la franja intermedia conserva el candidato.
    // RIGHT recibe ~317mV falsos en UP+LEFT; su contacto real observado es 0..1mV.
    uint16_t activar = (i == BTN_RIGHT) ? 100 : UMBRAL_MV;
    uint16_t soltar = (i == BTN_RIGHT) ? 200 : SOLTAR_MV;
    crudo[i] = crudoAnterior[i] ? diagnosticoMv[i] < soltar
                               : diagnosticoMv[i] < activar;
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
  analogSetAttenuation(ADC_11db);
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
  mandoPendiente = (modo == MODO_MANDO);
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
  static uint32_t ultimoDiag = 0;
  if (millis() - ultimoDiag >= 250) {
    ultimoDiag = millis();
    if (Serial && Serial.availableForWrite() >= 64) {
      uint16_t crudos = 0, filtrados = 0;
      for (int i = 0; i < N_BOTONES; i++) {
        if (crudoAnterior[i]) crudos |= (1U << i);
        if (estable[i]) filtrados |= (1U << i);
      }
      static uint8_t grupo = 0;
      int j = grupo * 4;
      Serial.printf("V%u %u %u %u %u S=%03x\n", grupo,
        diagnosticoMv[j], diagnosticoMv[j+1], diagnosticoMv[j+2], diagnosticoMv[j+3], filtrados);
      grupo = (grupo + 1) % 3;
    }
  }
  delay(1);
}
