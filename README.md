# SadisticDE

A desktop environment written in [Blood](https://github.com/anomalyco/blood), by [SadisticNight](https://github.com/SadisticNight).

## Estado

Inicio experimental. El repositorio contiene el punto de entrada y la base de desarrollo; todavía no implementa una sesión gráfica, panel ni compositor. ArenaDE sirve de referencia y se conserva por separado.

## Desarrollo

Se utiliza Blood **0.0.28**, fijado en `package.blood`. Instala esa versión desde los releases oficiales; el compilador necesita Clang 16 o superior en Linux.

```sh
blood check
blood lint
blood build sadisticde.main -o build/sadisticde
./build/sadisticde
```

GitHub Actions verifica la privacidad de los archivos, descarga el toolchain fijado y comprueba su SHA-256 antes de ejecutar los controles y compilar.

Para activar la protección local de commits después de clonar:

```sh
git config core.hooksPath .githooks
python3 -B scripts/check-private-files.py
```

## Dirección

- Componentes nativos en Blood, con el prefijo `sd-`.
- Interfaz dirigida por eventos, estado acotado y trabajo pesado fuera de la interacción.
- Arenas para temporales cuando correspondan, con mediciones de asignaciones y consumo.
- Primer objetivo gráfico: fondo, panel y lanzador sobre labwc.
- Integración gradual de sesión, notificaciones, D-Bus y servicios del escritorio.

Véase [el plan inicial](docs/roadmap.md).

## Archivos privados

Las instrucciones de agentes, memorias, configuración de asistentes, credenciales y notas privadas permanecen locales. `.gitignore`, el hook de commit y CI protegen esta separación. Los archivos de instrucciones no forman parte de la documentación compartida.
