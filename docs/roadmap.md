# Plan inicial

## 0. Base del proyecto

- Nombre: SadisticDE; autor: SadisticNight.
- Blood 0.0.28 fijado, comprobaciones remotas y protección de archivos privados.
- Entrada de consola mínima; no se presenta como un escritorio funcional.

## 1. Prueba de plataforma

- Evaluar el backend Wayland y los protocolos necesarios para superficies de escritorio.
- Probar fondo y panel con rol, posición, zona exclusiva y escala correctos.
- Verificar en Ubuntu con labwc 0.9.3 y Kali con labwc 0.20.3, registrando las versiones efectivas.
- Elegir el renderizador a partir de compatibilidad, estética y consumo medidos.

## 2. Primera sesión

- `sd-session`, `sd-bg`, `sd-panel` y `sd-launcher`.
- Lanzamiento de aplicaciones, teclado, ratón y cierre limpio.
- Identidad visual propia y consistente.

## 3. Integración del escritorio

- Notificaciones, bandeja, red, audio, energía y portapapeles.
- Integración D-Bus y servicios Linux con permisos mínimos.
- Bloqueo de sesión y prompts privilegiados requieren revisión específica antes de usarlos realmente.

## Criterios de evaluación

Comparar arranque frío y caliente, latencia de entrada, tiempos de frame, CPU en reposo, memoria retenida y asignaciones. Revisar invalidación de cachés, agrupación de eventos, procesamiento visible y preparación de efectos. La presencia de arenas no demuestra por sí sola cero asignaciones ni un consumo menor.

Las pruebas de propiedades, los contratos en ejecución y la exploración de modelos se documentan con su alcance real. No se presentan como pruebas SMT de la implementación.

ArenaDE permanece respaldado hasta que la nueva sesión cubra los usos necesarios. No se migra automáticamente su historial ni su configuración privada.
