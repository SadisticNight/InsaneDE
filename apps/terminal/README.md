# insane-terminal

Prototipo independiente en Blood 0.0.28. Requiere una terminal anfitriona para uso interactivo. El modo interactivo hereda su TTY y ejecuta la shell del usuario. El emulador VT se usa por separado en el modo de captura. Falta integrar una PTY propia y una ventana Wayland.

Desde este directorio, con el compilador instalado:

```sh
blood pkg fetch
blood check
blood lint
blood test
blood build insane_terminal.main -o ./insane-terminal
install -Dm755 ./insane-terminal "$HOME/.local/bin/insane-terminal"
```

- `insane-terminal` inicia la shell en la terminal actual.
- `insane-terminal -e /usr/bin/printf '%s' 'dos palabras'` ejecuta un programa con argumentos independientes.
- `printf 'hello\r\033[32mH' | insane-terminal --snapshot` interpreta el flujo VT y muestra `Hello`. La salida es el texto visible de una cuadrícula de 96 × 28, sin los colores ni las filas vacías finales.

Para quitar solo este ejecutable instalado manualmente, eliminar `~/.local/bin/insane-terminal`. No requiere instalar la sesión de InsaneDE.
