# Insane Terminal

Prototipo gráfico independiente para Linux x86-64. Blood controla la sesión, entrada y dibujo. Usa el emulador VT de Blood y llama directamente a las bibliotecas del sistema para crear la PTY, la ventana SDL2 y el lienzo Cairo. Requiere una sesión gráfica y una shell ejecutable. No necesita ArenaDE.

## Instalación para el usuario actual

Para compilar desde este directorio con Blood 0.0.28, Clang y los paquetes de desarrollo de SDL2 y Cairo, ejecutar:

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
- `insane-terminal -e /bin/bash` abre una shell concreta. Usar rutas absolutas.
- `printf 'hello\r\033[32mH' | insane-terminal --snapshot` devuelve Hello sin abrir una ventana.

La primera versión tiene una sola sesión. Faltan pestañas, divisiones, selección, portapapeles, historial navegable, ajustes e integración completa de teclado. El bucle comprueba eventos cada 8 ms durante el reposo y repinta la cuadrícula completa al recibir salida. Queda pendiente sustituir este sondeo y medir fluidez, memoria y consumo antes de comparar con rx-terminal.
