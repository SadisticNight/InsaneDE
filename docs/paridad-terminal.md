# insane-terminal frente a Windows Terminal

Auditoría estática del 30 de diciembre de 2026. Referencia local en ArenaDE, revisión `fe58289`, bajo `bins/rx-terminal/src/`. Se localizaron 59 atributos de prueba en 12 archivos. No se ejecutaron ni se compararon sesiones gráficas. La documentación de Microsoft es una referencia funcional, sin una compilación concreta de Windows fijada aún. No se asigna un porcentaje de paridad.

La columna de evidencia describe exclusivamente rx-terminal. «Base» indica una ruta de código identificada, «parcial» una diferencia concreta y «sin localizar» una función sin acción equivalente encontrada al revisar comandos, atajos y manejadores. Todas requieren validación en Blood. Los números sin archivo corresponden a lib.rs.

## Matriz funcional

| Función | Evidencia en ArenaDE | Prueba de aceptación en insane-terminal |
|---|---|---|
| Proceso interactivo | Base, spawn y start_reader, prueba de PTY real en 5643 | Abrir Zsh y Bash por separado, comprobar TTY de control, eco, Ctrl+C, resize con stty size y salida sin hijos vivos. |
| Entrada bajo carga | Base, flush_input y lectura de hasta 16 bloques por panel en 3980 y siguientes | Introducir texto numerado durante una ráfaga en otro panel. Comprobar orden, integridad y latencia también al cerrar. |
| Emulación VT | Base, parser y prueba parser_handles_split_utf8_colors_alternate_screen_and_queries | Reproducir el mismo flujo fragmentado byte a byte y completo. Comparar celdas, atributos, cursor, respuestas y restauración al salir de vim. |
| Unicode y composición | Base, input_method.rs y 5576 | Probar ñ, acentos muertos, CJK, emoji con ZWJ y preedición IME. Verificar ancho, cursor y copia exacta. |
| Ratón | Base, encode_mouse y pruebas SGR, X10, 1004 y 1016 | Comparar clic, arrastre, rueda parcial, modificadores y liberación fuera de ventana en una aplicación con captura. |
| Selección | Base, selection.rs y handle_pointer | Comprobar doble/triple clic, bloque, autoscroll, líneas envueltas y selección con Shift. |
| Portapapeles | Base, 2542–2560 y prueba OSC en 5847 | Probar pegado delimitado, texto multilínea y cancelación. Verificar límites y política de OSC 52 sin alterar el portapapeles real durante pruebas. |
| Enlaces | Base, links.rs y pruebas OSC 8 | Conservar destino al envolver y desplazar texto. Arrastrar para seleccionar nunca debe abrir el enlace. |
| Pestañas | Base, chrome.rs y 1947–2033. Límite de 16 | Abrir, reordenar, renombrar, colorear, duplicar y cerrar otras. Comprobar foco y respuesta al intentar la 17.ª. |
| Menús | Base, 2212–2373 | Comparar selector de perfiles, clic derecho en pestaña activa e inactiva, teclado, Escape y recuperación del foco. |
| Divisiones | Base, layout_tree.rs y 2086. Hasta 16 paneles por pestaña | Dividir en ambos ejes, arrastrar separadores, cambiar foco con Alt+flechas, redimensionar y cerrar hojas anidadas. |
| Intercambiar paneles | Sin localizar swapPane | Intercambiar vecinos manteniendo proceso, directorio y selección asociados al mismo panel. |
| Ampliar un panel | Sin localizar togglePaneZoom. ZoomIn cambia la fuente en 2592 | Ampliar solo el panel activo y restaurar la geometría anterior sin cambiar la tipografía. |
| Entrada simultánea | Sin localizar toggleBroadcastInput | Activar de forma explícita, mostrar destinos y verificar que al desactivar solo recibe entrada el panel enfocado. |
| Pantalla completa | Parcial, shortcuts.rs:113 y 2609–2611 traducen F11 a ToggleMaximize | Separar maximización de pantalla completa. Verificar estado Wayland y restauración de tamaño y decoraciones. |
| Paleta | Base, palette.rs:47–299, filtrado aproximado | Comparar Ctrl+Shift+P, teclado, comandos por perfil, cancelación y retorno del foco. |
| Comandos de paleta | Parcial, palette.rs:300 y siguientes separa por espacios y devuelve una sola acción | Probar `new-tab -p Bash ; split-pane -H`. Hoy solo se solicita una pestaña sin transmitir el perfil. Verificar comillas y errores sin ejecutar parcialmente. |
| CLI externa | Parcial, 4396 y siguientes admite directorio, ejecución y ayuda | Mantener `-d`, `-e` y `--`. Probar argumentos con espacios, composición de comandos y destino de ventana por separado. |
| Búsqueda | Parcial, search.rs:42–85 y 243. Límite de 4096 resultados y motor regex reducido | Probar mayúsculas, Unicode, filas envueltas, clases como [0-9], consulta inválida y más de 4096 resultados. Informar truncado. |
| Marcas y progreso | Base, shell_integration.rs y 5847 | Verificar OSC 7, 9;4, 9;9 y 133 con éxito y error, salto entre prompts y directorio tras duplicar. |
| Ajustes y perfiles | Base, settings.rs:283–509, json.rs y settings_ui.rs | Comparar herencia, perfiles ocultos, comentarios JSONC, campos desconocidos, guardar, descartar y reiniciar. Leer preferencias antiguas sin sobrescribir el original. |
| Atajos | Base, shortcuts.rs y prueba custom_shortcuts_replace_defaults_and_survive_theme_changes | Verificar reasignación, conflictos, persistencia y teclados ES/US. No presumir compatibilidad completa del esquema de acciones. |
| Apariencia | Parcial, appearance.rs, theme_wt.rs y 2606. El comando Acrylic alterna opacidad | Comparar glifos, iconos actuales, contraste, cursor, escala y fondo. Evaluar desenfoque por separado según compositor. |
| Exportación | Base, 2019 llama al diálogo en un hilo | Exportar texto con Unicode, cancelar y cerrar con una operación pendiente. Verificar el contenido de la pestaña elegida. |

## Qué migrar primero

1. Construir una prueba independiente con una sola PTY y una cuadrícula VT. El catálogo local de Blood 0.0.28 identifica `pty` con FFI y `vt` puro. Revisar permisos, cierre, resize y cobertura VT antes de adoptarlos. Reproducir flujos idénticos de ArenaDE y comparar la cuadrícula y las respuestas. Detener la migración si se pierden bytes, se bloquea la entrada o quedan procesos.
2. Mostrar una ventana Wayland con una sesión. Validar tipografía, iconos, cursor, selección, IME, ratón y portapapeles. La aplicación debe poder instalarse, probarse y retirarse sin instalar el escritorio.
3. Incorporar pestañas y divisiones conservando el estado de cada PTY. Corregir la distinción entre maximizar y pantalla completa. Añadir intercambio, ampliación y entrada simultánea de forma aislada.
4. Incorporar búsqueda, paleta, configuración, perfiles y CLI. Separar la compatibilidad funcional de Windows de la integración propia de Linux. WSL, ConPTY y los materiales del sistema Windows requieren decisiones de plataforma.

## Fluidez y evidencia pendiente

| Técnica | Evaluación estática y verificación necesaria |
|---|---|
| Cambios | Pendiente. poll_background distingue paneles modificados. Contar trabajo causado por salida en pestañas ocultas. |
| Eventos | Pendiente. 3498 calcula vencimientos para cursor, autoscroll y desplegables. Medir despertares en reposo con y sin foco. |
| Cachés | Pendiente. Comprobar capacidad, invalidación de glifos y enlaces al cambiar fuente, escala y contenido. |
| Memoria | Pendiente. 4343 calienta dos frames y compara bytes de arena tras 100. Medir aparte asignaciones globales y memoria retenida bajo carga. |
| Trabajo bloqueante | Pendiente. El guardado en 4140 clona y escribe dentro de frame, y limpia dirty antes del éxito. Sacar la escritura del dibujo y conservar el borrador si falla. La búsqueda recorre historial desde la entrada. Cancelar consultas obsoletas. |
| Agrupación | Pendiente. El límite de 16 bloques por panel permite volver a despertar el bucle. Medir equidad con varias PTY saturadas. |
| Área visible | Pendiente. search.rs:208 acota resultados visibles, pero reconstruir la búsqueda recorre filas históricas. Medir ambos caminos. |
| Efectos | Pendiente. Medir si el fondo se vuelve a preparar en cada frame al modificar la opacidad. |

Fijar versión de Windows Terminal y guardar capturas de referencia con tamaño, escala, fuente y tema documentados. Comparar ArenaDE y Blood en el mismo equipo Linux con idénticos datos. Registrar por separado Ubuntu con labwc 0.9.3 y Kali con labwc 0.20.3, verificando la versión efectiva. Las capturas de Windows sirven para comparar interacción y apariencia. El rendimiento entre sistemas distintos no es directamente comparable.

Repetir en frío, tras calentamiento y durante salida sostenida. Registrar latencia de tecla a presentación, p50/p95/p99, máximos de frame, CPU, despertares y memoria en reposo. Distinguir tiempo hasta enviar el buffer de tiempo hasta presentación real. Anotar por separado parpadeos, saltos, pérdidas de foco y suavidad de desplazamiento. Un promedio favorable no compensa pérdida de entrada o pausas visibles.

## Referencias de Microsoft

- [Windows Terminal](https://learn.microsoft.com/en-us/windows/terminal/) y [acciones](https://learn.microsoft.com/en-us/windows/terminal/customize-settings/actions)
- [Paneles](https://learn.microsoft.com/en-us/windows/terminal/panes) y [búsqueda](https://learn.microsoft.com/en-us/windows/terminal/search)
- [Paleta](https://learn.microsoft.com/en-us/windows/terminal/command-palette) y [argumentos de inicio](https://learn.microsoft.com/en-us/windows/terminal/command-line-arguments)
