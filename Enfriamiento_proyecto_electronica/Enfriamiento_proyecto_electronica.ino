// ============================================================================
// PROYECTO DE CONSERVACIÓN TÉRMICA — MODO ENFRIAMIENTO (AGUA CALIENTE -> T_AMB)
// ============================================================================

// --- PARÁMETROS DE HARDWARE ---
const int termistor_agua         = A0;
const int termistor_amb          = A1;
const float ADC_MAX              = 1023.0;
const float resistencia_ref_agua = 10000.0; // Resistencia fija del divisor A0
const float resistencia_ref_amb  = 10000.0; // Resistencia fija del divisor A1

// --- TERMISTORES NTC ---
const float R0            = 10000.0;
const float T0_C          = 25.0;
const float Beta_agua     = 3950.0;
const float Beta_ambiente = 3950.0;

// --- MUESTREO ---
const unsigned long INTERVALO_MS = 5000; // 1 dato cada 5 segundos
const int NUM_MUESTRAS_FILTRO    = 50;   // Promedia 50 lecturas por sensor

// --- CONDICIONES DE INICIO Y PARADA ---
const bool inicio_disparo_T     = true;       // true = espera T_inicio_C | false = arranca ya
const float T_inicio_C          = 60.0;       // Arranca t=0 cuando T_agua <= T_inicio_C
const float margen_t_ambiente   = 1.0;        // Se detiene cuando T_agua <= T_amb + 1.0 °C
const int lecturas_confirmacion = 10;         // Lecturas seguidas en equilibrio para detener
const unsigned long t_max       = 14400000UL; // Límite de seguridad: 4 horas

// --- VARIABLES INTERNAS ---
unsigned long tiempoInicioMs  = 0;
unsigned long ultimaLecturaMs = 0;
bool experimentoIniciado      = false;
bool experimentoFinalizado    = false;
int contadorEquilibrio        = 0;

void setup() {
  Serial.begin(9600);
  delay(1000);

  if (!inicio_disparo_T) {
    experimentoIniciado = true;
    tiempoInicioMs = millis();
    Serial.println("tiempo_s,tiempo_min,resistencia_ohm,temp_C,temp_amb_C");
  } else {
    Serial.print("# Esperando que T_agua baje a <= ");
    Serial.print(T_inicio_C);
    Serial.println(" C para arrancar t = 0...");
  }
}

void loop() {
  // Si el experimento ya terminó, detiene el registro definitivamente
  if (experimentoFinalizado) {
    return;
  }

  unsigned long ahoraMs = millis();

  // 1. SALA DE ESPERA: arranca cuando T_agua <= T_inicio_C
  if (!experimentoIniciado) {
    float r_agua_actual = leerResistenciaNTC(termistor_agua, resistencia_ref_agua);
    float t_agua_actual = calcularCelsius(r_agua_actual, Beta_agua);
    float r_amb_actual  = leerResistenciaNTC(termistor_amb, resistencia_ref_amb);
    float t_amb_actual  = calcularCelsius(r_amb_actual, Beta_ambiente);

    // Muestra en vivo qué está leyendo antes de arrancar
    Serial.print("# Esperando | Agua: ");
    Serial.print(t_agua_actual, 2);
    Serial.print(" C | Amb: ");
    Serial.print(t_amb_actual, 2);
    Serial.print(" C | Inicio en <= ");
    Serial.println(T_inicio_C, 2);

    if (t_agua_actual <= T_inicio_C && t_agua_actual > 0.0) {
      experimentoIniciado = true;
      tiempoInicioMs = ahoraMs;
      ultimaLecturaMs = ahoraMs;
      Serial.println("tiempo_s,tiempo_min,resistencia_ohm,temp_C,temp_amb_C");
      imprimirFilaCSV(0.0, r_agua_actual, t_agua_actual, t_amb_actual);
    }
    delay(1000);
    return;
  }

  // 2. REGISTRO AUTOMÁTICO CADA 5 SEGUNDOS
  if (ahoraMs - ultimaLecturaMs >= INTERVALO_MS) {
    ultimaLecturaMs += INTERVALO_MS;
    unsigned long transcurridoMs = ahoraMs - tiempoInicioMs;
    float tiempoSeg = transcurridoMs / 1000.0;

    float r_agua = leerResistenciaNTC(termistor_agua, resistencia_ref_agua);
    float temp_agua_C = calcularCelsius(r_agua, Beta_agua);

    float r_amb = leerResistenciaNTC(termistor_amb, resistencia_ref_amb);
    float temp_amb_C = calcularCelsius(r_amb, Beta_ambiente);

    imprimirFilaCSV(tiempoSeg, r_agua, temp_agua_C, temp_amb_C);

    // Parada A: tiempo máximo (4 horas)
    if (transcurridoMs >= t_max) {
      experimentoFinalizado = true;
      Serial.println("# FIN: Tiempo maximo de 4 horas alcanzado.");
      return;
    }

    // Parada B: cuando T_agua baja hasta T_amb + 1.0 °C
    if (temp_agua_C <= (temp_amb_C + margen_t_ambiente)) {
      contadorEquilibrio++;
      if (contadorEquilibrio >= lecturas_confirmacion) {
        experimentoFinalizado = true;
        Serial.println("# FIN: Temperatura ambiente alcanzada (T_agua <= T_amb + 1.0 C).");
        return;
      }
    } else {
      contadorEquilibrio = 0;
    }
  }
}

// ============================================================================
// FUNCIONES DE ADQUISICIÓN Y CÁLCULO
// ============================================================================

float leerResistenciaNTC(int pin, float rRef) {
  analogRead(pin);
  delay(2);

  long sumaADC = 0;
  for (int i = 0; i < NUM_MUESTRAS_FILTRO; i++) {
    sumaADC += analogRead(pin);
    delay(2);
  }
  float adcProm = (float)sumaADC / NUM_MUESTRAS_FILTRO;

  if (adcProm <= 0.5) return 0.0;
  if (adcProm >= ADC_MAX - 0.5) return 999999.0;

  return rRef * (adcProm / (ADC_MAX - adcProm));
}

float calcularCelsius(float rNTC, float beta) {
  if (rNTC <= 0.0) return -273.15;
  float t0Kelvin = T0_C + 273.15;
  float invT = (1.0 / t0Kelvin) + (1.0 / beta) * log(rNTC / R0);
  return (1.0 / invT) - 273.15;
}

void imprimirFilaCSV(float tSeg, float rAgua, float tempAguaC, float tempAmbC) {
  Serial.print(tSeg, 1);
  Serial.print(",");
  Serial.print(tSeg / 60.0, 3);
  Serial.print(",");
  Serial.print(rAgua, 1);
  Serial.print(",");
  Serial.print(tempAguaC, 2);
  Serial.print(",");
  Serial.println(tempAmbC, 2);
}