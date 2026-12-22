# Tobucks 1.0 — Django 5.2

Aplicación Django para gestionar películas y géneros, mantener preferencias y mostrar recomendaciones con un grafo BFS en D3. Incluye registro e inicio de sesión.

Al añadir una película o cambiar su título se selecciona automáticamente un tráiler con la misma búsqueda de la V3 (YouTube, priorizando español latino). El botón «Ver tráiler» abre el resultado y también busca para películas antiguas. Si no hay conexión o resultado, la película se guarda igualmente. La búsqueda es heurística: YouTube puede cambiar su página o devolver un vídeo incorrecto.

## Ejecutar en Windows

La aplicación usa PostgreSQL. pgAdmin 4 sirve para abrir y administrar esa misma base; no es necesario crear una segunda base para Django.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe run.py
```

Abrir http://127.0.0.1:5000.

## Datos

Django usa la base de `DJANGO_DATABASE_URL`; si no está definida, usa `DATABASE_URL` del `.env` existente. La configuración admite URLs `postgresql://` y `postgresql+psycopg2://`. Las migraciones crean las tablas de Django en esa misma base.

La clave OMDb se configura mediante `OMDB_API_KEY` en `.env`. Los formularios y las cargas de portada usan protección CSRF. Los recursos Bootstrap y D3 y la búsqueda de tráiler requieren internet.

## Comprobación

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test app
```

Referencia de migración: https://docs.djangoproject.com/en/5.2/topics/auth/customizing/

## Autocompletar película

En Añadir o Editar, escribe el título y espera un momento: se consultan descripción (traducida al español cuando el servicio está disponible), géneros, portada y tráiler. El enlace del tráiler queda visible y editable, con una opción para abrirlo. Revisa el título y año del resultado antes de guardar, especialmente si hay películas con nombres similares.

Puedes corregir todos los campos y desmarcar los géneros sugeridos. La búsqueda conserva tus cambios manuales y no escribe en la base; los géneros nuevos solo se crean al guardar si siguen seleccionados. «Volver a buscar» permite reintentar la consulta. Si el servicio falla, puedes rellenar el formulario manualmente.
