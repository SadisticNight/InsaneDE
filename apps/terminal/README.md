# Insane Terminal

Prototipo gráfico independiente para Linux x86-64. Blood controla la sesión, entrada y dibujo. Usa el emulador VT de Blood y llama directamente a las bibliotecas del sistema para crear la PTY, la ventana SDL2 y el lienzo Cairo. Requiere una sesión gráfica y una shell ejecutable. Se instala y ejecuta sin InsaneDE ni ArenaDE.

## Instalación para el usuario actual

Para compilar desde este directorio con Blood 0.0.28, Clang y los paquetes de desarrollo de SDL2, Cairo y libwayland-client, ejecutar:

```sh
blood pkg fetch
blood check
blood lint
blood test
mkdir -p build
blood build insane_terminal.main -o build/insane-terminal
install -Dm755 build/insane-terminal "$HOME/.local/bin/insane-terminal"
install -Dm644 insane-terminal.svg "$HOME/.local/share/icons/hicolor/scalable/apps/insane-terminal.svg"
install -Dm644 insane-terminal.desktop "$HOME/.local/share/applications/insane-terminal.desktop"
```

El lanzador requiere que la sesión encuentre ~/.local/bin en PATH. Para desinstalar, retirar solo esos tres archivos.

## Uso y límites

- `insane-terminal` abre una ventana con la shell configurada en SHELL.
- La barra de pestañas incluye minimizar, maximizar o restaurar y cerrar la ventana. Arrastrá el espacio libre para moverla o los bordes para cambiar su tamaño.
- `insane-terminal -e /bin/bash` abre una shell concreta. Usar rutas absolutas.
- `printf 'hello\r\033[32mH' | insane-terminal --snapshot` devuelve Hello sin abrir una ventana.

- Ctrl+Shift+T abre una pestaña. Ctrl+Tab cambia de pestaña. Ctrl+Shift+W cierra el panel activo.
- Ctrl+Shift+E y Ctrl+Shift+O dividen la vista. Alt+flechas cambia el foco.
- Ctrl+Shift+F busca al escribir. Enter, F3 y ↑ van al resultado anterior. Shift+Enter, Shift+F3 y ↓ avanzan. Escape sale. Un + indica que se limitó el número de resultados.

- Doble clic selecciona una palabra, triple clic una línea y Alt+arrastre un bloque. Shift permite seleccionar cuando una aplicación captura el ratón.
- Ctrl+Shift+P abre la paleta. Escribí para filtrar y usá flechas y Enter para elegir.
- Ctrl+, abre la configuración. Ctrl+S guarda el borrador y Esc lo descarta.
- Clic derecho sobre una pestaña o panel abre su menú. Las divisiones se anidan y cada separador se puede arrastrar.
- Ctrl+Shift+V y Shift+Insert piden confirmación para varias líneas. La opción inicial cancela. Usá flecha abajo y Enter para aceptar.

La interfaz y las sesiones usan Hack Nerd Font Mono por defecto. Cairo usa una fuente de sustitución si falta. En Wayland la presentación usa dos búferes wl_shm. En reposo se espera la actividad del compositor y de las PTY. Durante repetición de teclado o con otros controladores se conservan esperas de hasta 8 ms. La equivalencia de latencia con rx-terminal requiere medición comparativa.

## Perfiles independientes

El archivo opcional `$XDG_CONFIG_HOME/insane-terminal/settings.json` (por defecto `~/.config/insane-terminal/settings.json`) admite `defaultProfile`, `profiles.defaults` y `profiles.list`. Ver [settings.example.json](settings.example.json). Usá identificadores únicos y rutas absolutas. Como en rx-terminal, los argumentos de `commandline` se separan por espacios, sin interpretar comillas ni ejecutar una shell intermedia. Con `hidden: true` el perfil no aparece en el menú. Se admiten hasta 64 perfiles y 1 MiB de JSON.

Ctrl+Shift+F5 recarga los perfiles sin reiniciar las sesiones. Ctrl+Shift+1…9 abre el perfil correspondiente. Ctrl+Shift+D recupera el perfil por su identificador. Pestañas y divisiones heredan el directorio de la sesión activa desde /proc. La primera vez que guardás desde el editor, el perfil inicial, los esquemas y la apariencia pasan a settings.json. El archivo anterior `settings` se sigue leyendo hasta esa migración.

El directorio se puede indicar con `-d`, `--cwd`, `--directory` o `--working-directory`. Para ejecutar otro programa usá `-e`, `--execute` o `--` y su ruta absoluta. Ejemplo: `insane-terminal --cwd=/tmp --execute /bin/bash -l`.

## Apariencia y sesiones

Ctrl+, abre Inicio, Aspecto, Colores, Atajos, Base y Perfiles. Navegá con Tab o flechas laterales, elegí una fila con ↑/↓ y activala con Enter. Ctrl+Shift+, abre el JSON con la aplicación asociada.

Base define el comando, directorio y esquema que se heredan cuando un campo del perfil queda vacío. En Perfiles podés cambiar el perfil en edición, modificar sus campos, ocultarlo, elegirlo como inicial, crearlo o eliminarlo con confirmación. Ctrl+A vacía el campo en edición y Ctrl+V pega una línea. Enter confirma el campo y Esc cancela esa edición. Guardar (Ctrl+S) valida y escribe el JSON de manera atómica. Descartar o Esc fuera del campo cierra el borrador. Si el archivo cambió externamente, recargalo antes de volver a editar. El comando y el directorio se usan en sesiones nuevas.

El campo `colorScheme` en cada perfil admite Campbell, Solarized Dark, Solarized Light y esquemas definidos en la lista raíz `schemes`. Cada esquema puede definir `name`, `background`, `foreground`, `cursorColor`, `selectionBackground` y los 16 colores ANSI en formato #RRGGBB. Elegí «Por perfil» para respetar la configuración individual.

Las sesiones interactivas de Bash y Zsh sin argumentos cargan adaptadores propios bajo `insane-terminal/shell` dentro del directorio de configuración. Se puede desactivar en Inicio o con `shellIntegration: false`. Ctrl+Shift+Z y Ctrl+Shift+X recorren marcas OSC 133. Los comandos de -e mantienen su entorno de inicio. Un clic abre enlaces OSC 8 o direcciones visibles HTTP, HTTPS, mailto y archivos locales. Shift o el arrastre permiten seleccionar sin abrir.

### Pruebas de memoria en Linux x86-64

Desde la raíz del repositorio, con el binario compilado y sin privilegios de administrador:

```sh
scripts/check-frame-allocations.sh build/insane-terminal
python3 scripts/terminal-soak.py build/insane-terminal
```

La primera prueba usa GDB con Python, glibc, Cairo y SDL dummy. Exige un control positivo de arranque, descarta cinco fotogramas y falla si detecta llamadas directas del ejecutable a malloc, calloc, realloc, mmap, posix_memalign o aligned_alloc en 20 dibujos de texto ASCII. Mide desde la selección de fuente hasta el vaciado de la superficie. No cubre la actividad interna de las bibliotecas, operaciones dentro de arenas ya reservadas, la preparación de la escena ni todos los menús.

La segunda usa labwc headless, Wayland y una PTY aislada durante dos horas. Imprime RSS, PSS, PSS anónima y descriptores cada 30 segundos. Informa el rango y la variación tras tres minutos de calentamiento. Revisar la serie completa para distinguir un crecimiento sostenido de la carga inicial del historial. Para una comprobación rápida usar `--seconds 15`. Una prueba corta no acredita estabilidad prolongada.
