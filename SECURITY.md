# Política de seguridad

Reportá vulnerabilidades de forma privada al propietario del repositorio a través de GitHub en lugar de crear un issue público. No incluyas secretos, cookies, tokens ni enlaces a contenido privado en el reporte.

Un reporte útil incluye el commit afectado, pasos de reproducción, impacto y una mitigación sugerida. Son especialmente bienvenidos los reportes relacionados con autenticación, validación de URL, SSRF, manejo de archivos, almacenamiento temporal o actualización de dependencias.

## Secretos de producción

La aplicación falla de forma cerrada al iniciar en producción si la configuración de autenticación no cumple estas condiciones:

- `APP_PASSWORD` debe estar definida y no puede conservar un valor público/de ejemplo incluido en el repositorio.
- `APP_SECRET_KEY` debe estar definida explícitamente; en producción ya no hereda `APP_PASSWORD`.
- `APP_SECRET_KEY` no puede usar un valor público/de ejemplo, debe ser distinta de `APP_PASSWORD` y debe tener al menos 32 bytes.
- En desarrollo local se conserva el fallback existente para no romper el flujo de trabajo local.

### Por qué se endureció esta frontera

Los Bearer tokens de sesión se firman con HMAC-SHA256 usando `APP_SECRET_KEY`. Una clave de firma conocida o predecible permite fabricar un token de sesión válido sin conocer la contraseña de acceso. Reutilizar `APP_PASSWORD` como clave de firma también acopla dos credenciales con funciones distintas: una filtración de la contraseña pasaría a permitir además la falsificación offline de sesiones.

Por eso la validación se hace al arrancar la aplicación y no después del login. Un deploy inseguro debe fallar antes de quedar escuchando tráfico. Los valores públicos de `.env.example` siguen sirviendo como plantilla de desarrollo, pero la aplicación los rechaza cuando detecta `ENVIRONMENT=production`, `ENVIRONMENT=prod` o el entorno de Render.

Para generar una clave adecuada puede usarse, por ejemplo, `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Rotar `APP_SECRET_KEY` invalida las sesiones ya emitidas, que es el comportamiento esperado ante una posible exposición de la clave.
