# Contribuciones

Gracias por contribuir a Polivalent Media Downloader.

## Límites del proyecto

Mantené el servicio limitado a contenido público autorizado. No elimines ni debilites la lista permitida de plataformas, autenticación, descargas de un solo uso, limpieza de almacenamiento temporal, protecciones SSRF u otros controles de seguridad sin documentar y probar el cambio.

## Antes de abrir un pull request

1. Nunca subas contraseñas, cookies, tokens, contenido descargado ni archivos `.env`.
2. Mantené los cambios acotados y actualizá el README si cambia la instalación, el despliegue o el comportamiento.
3. Ejecutá las verificaciones documentadas en el README:

   ```bash
   python3 -m compileall -q backend
   pytest -q
   cd frontend && npm ci && npm run check && npm run build
   ```

4. Explicá el cambio, las pruebas ejecutadas y cualquier implicancia de seguridad en el pull request.
