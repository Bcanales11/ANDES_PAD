# Bring-up de la placa

Puesta en marcha paso a paso. Si un paso fallaba, no se avanzaba al siguiente. Los cambios que salieron de aquí están
en [`Documentacion/Cambios del prototipo.md`](Cambios%20del%20prototipo.md).

## 1. Sin energía (multímetro en continuidad)

| Prueba | Cómo | Resultado |
| :--- | :--- | :--- |
| Puentes entre pines vecinos | Cada pin soldado del módulo con su vecino | Sin pitido en todos |
| GND llega a los botones | Metal del USB-C con la pata GND de un botón | Pita |
| Cada botón | Metal del USB-C con el pin del módulo de ese botón: suelto no pita, apretado pita | 12 / 12 |

## 2. Con energía

| Medición | Dónde | Valor |
| :--- | :--- | :--- |
| Tensión de entrada USB (nominal 5 V) | Pad 5V del módulo contra GND | Sin medir (siguiente revisión) |
| Alimentación regulada (nominal 3,3 V) | Pad 3V3 del módulo contra GND | Sin medir (siguiente revisión) |
| Consumo en reposo | Medidor USB entre el PC y el control | Sin medir (siguiente revisión) |
| Pin de botón suelto | Pin 8 / 9 contra GND, con el firmware de prueba | 3174 mV (ADC) |
| Pin de botón apretado | Ídem, botón apretado | 0 mV |
| Fuga DOWN → SELECT | SELECT con DOWN apretado | 1,32 V (multímetro), ~1,5 V (ADC) |
| Fuga SELECT → DOWN | DOWN con SELECT apretado | 2,0 V |

## 3. Firmware (escalera)

| Peldaño | Resultado |
| :--- | :--- |
| Blink: LED RGB del módulo (GPIO48) | OK: verde = mando, azul = teclado |
| Log serie a 115200 | OK |
| Botones | 10 / 12 limpios sin filtro; 12 / 12 con filtro |
| Pantalla y audio | No aplica (el control no los usa) |
| Lazo principal: mando USB | Funciona: probado jugando Blocky League con 3 personas |
| Uso continuo | Sin reinicios durante la prueba con usuarios |

## Log serie del primer arranque con filtro

```
ESP-ROM:esp32s3-20210327
rst:0x7 (TG0WDT_SYS_RST),boot:0x2b (SPI_FAST_FLASH_BOOT)
mode:DIO, clock div:1
entry 0x403c8898
ANDES PAD: prueba CON FILTRO. Aprieta cada boton.
   mV -> DOWN=3174 SELECT=3174
SELECT apretado
   mV -> DOWN=1499 SELECT=0
SELECT suelto
   mV -> DOWN=3174 SELECT=3174
```

## Fotos

![Medición con multímetro](../Fotos/Montaje/Medicion%20con%20multimetro.jpg)

Falta: foto macro de las soldaduras.
