# Red Court — Updates

Repositorio público dedicado exclusivamente a distribuir las actualizaciones de Red Court.

El código fuente y el desarrollo de la aplicación permanecen en el repositorio privado [DLFCMP/RedCourt](https://github.com/DLFCMP/RedCourt).

## Archivos

- `version.json`: información de la última versión disponible para que la aplicación pueda comprobar actualizaciones.
- GitHub Releases: archivos APK publicados para descarga.

## URL de comprobación

La aplicación consultará el manifiesto público:

`https://raw.githubusercontent.com/DLFCMP/RedCourt-Updates/main/version.json`

## URL estable de descarga

Las versiones publicadas adjuntarán el APK con el nombre exacto `RedCourt.apk`:

`https://github.com/DLFCMP/RedCourt-Updates/releases/latest/download/RedCourt.apk`

## Publicación

No se debe anunciar una versión en `version.json` hasta que exista una Release con su APK correspondiente. Todas las APK deben conservar el mismo identificador de paquete y estar firmadas con la misma clave de firma para permitir actualizaciones sobre instalaciones existentes.

Este repositorio no contiene el código fuente ni credenciales privadas.
