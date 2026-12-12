Bueno muchachos, esto es simple, en resultdos_exp estan los csv de los 4 experimentos.

ARDUINO Y EXPERIMENTOS
±
1. Los experimentos 1 y 2 fueron con agua fria, en el termo de metal y la nevera de icopor, respectivamente
Se hizo el programa del arduino "Calentamiento_proyecto_electronica" de manera que iniciara el tiempo al momento que la temperatura del agua fuera >= 6.50 °C y terminara a 1°C de la temperatura ambiente o despues de 4 horas.

2. Los experimentos 3 y 4 fueron con agua calienet, en el termo de metal y la nevera de icopor, respectivamente
Se hizo el programa del arduino "Enfriamiento_proyecto_electronica" de manera que iniciara el tiempo al momento que la temperatura del agua fuera <= 60.0 °C y terminara a 1°C de la temperatura ambiente o despues de 4 horas.

3. Se midieron directamente 3 variables
a. Tiempo en s
b. Resistencia del termistor en el agua
c. Resistencia de un termistor al aire

4. A partir de esos, cada csv tiene 5 columnas
tiempo_s, tiempo_min, Resistencia_Ohm (solo la del agua),Temp_agua,Temp_amb

PYTHON Y RESULTADOS

El codigo de python "analisis_datos.py", generado por claude si algo, toma los 4 csv correspondientes a cada experimento, y genera:
1. 4 graficas por cada experimento (cada uno en su carpeta)
2. 4 graficas comparando los calentamientos y enfriamientos del agua (tambien en sus respectivas carpetas).
3. Un .txt qe muestra los resultados de la constante k de cada experimento

a. Las 4 graficas corresponden a:
- T_agua vs t_min.
- ΔT vs t_min. (ΔT = T_agua - T_amb, en cada medicion)
- Linealizacion ln de la grafica 1.
- Linealizacion ln de la grafica 2.

Adicionalmente:
En los experimentos 1 y 2, se usaron 695 ± 2 g y 705 ±2 g de agua, respectivamente.
En los experimentos 3 y 4, se usaron 715 ± 2 g y 722 ± 2 g de agua respectivamente.
