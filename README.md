<div align="center">
  <h1>Monitoreo de Red</h1>
  <p>Aplicación web para registrar equipos y supervisar automáticamente la disponibilidad de sus servicios.</p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.14.2-3776AB?logo=python&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/Django-6.1.1-092E20?logo=django&logoColor=white" alt="Django">
    <img src="https://img.shields.io/badge/API-Django_REST_Framework-A30000" alt="Django REST Framework">
    <img src="https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white" alt="Bootstrap">
    <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL">
    <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT">
  </p>
</div>

---

## Descripción

Monitoreo de Red es una aplicación desarrollada con Django que permite mantener un inventario de equipos o servicios de red y comprobar periódicamente si se encuentran disponibles.

Cada registro contiene información de identificación y conexión: nombre, hostname, dirección IPv4, puerto y tipo de servicio. El sistema realiza comprobaciones de disponibilidad, almacena el resultado y la fecha del chequeo, y genera alertas cuando un servicio no responde correctamente.

La aplicación está pensada para administradores y personal técnico que necesitan consultar desde una interfaz web el estado de los servicios registrados, revisar su historial de comprobaciones y administrar los equipos bajo monitoreo.

## Características

- **Inventario de equipos:** registro, consulta, edición y eliminación de equipos.
- **Comprobación de servicios:** validación HTTP para servicios configurados como API y conexión TCP mediante sockets para los demás tipos.
- **Monitoreo programado:** ejecución del proceso de revisión mediante un endpoint invocado por un servicio de cron externo.
- **Historial de chequeos:** almacenamiento de estado, fecha y tiempo de respuesta asociado a cada comprobación.
- **Alertas:** creación de alertas críticas cuando una comprobación termina en estado `down` o `timeout`.
- **Interfaz web:** vistas para consultar equipos, chequeos y alertas.
- **API REST:** endpoints para administrar equipos y consultar los resultados y las alertas.
- **Autenticación y permisos:** acceso autenticado y permisos diferenciados mediante grupos de usuarios.
- **Persistencia:** almacenamiento de los registros en PostgreSQL.

## Tecnologías

| Área | Tecnología |
|---|---|
| Lenguaje | Python 3.14.2 |
| Backend | Django 6.1.1 |
| API | Django REST Framework 3.18.1 |
| Frontend | HTML5, CSS3 y JavaScript |
| Componentes visuales | Bootstrap 5 (la interfaz carga Bootstrap 5.3.8 desde CDN) |
| Base de datos | PostgreSQL |
| Adaptador de PostgreSQL | psycopg2-binary |
| Servidor de aplicación | Gunicorn (incluido en las dependencias) |
| Archivos estáticos | WhiteNoise |
| Despliegue | Render |
| Programación de ejecuciones | cron-jobs.org (solicitud periódica al endpoint protegido) |

## Arquitectura general

La aplicación separa la configuración del proyecto, la administración de equipos y la lógica de comprobación de disponibilidad.

```mermaid
flowchart TD
    U[Usuario / navegador] --> UI[Interfaz Django<br/>HTML, CSS, Bootstrap y JavaScript]
    UI --> API[API REST<br/>Django REST Framework]
    API --> H[Aplicación hosts]
    API --> N[Aplicación network_checks]
    H --> DB[(PostgreSQL)]
    N --> DB
    CRON[cron-jobs.org<br/>cada 10 minutos] --> EP[Endpoint de cron<br/>token de acceso]
    EP --> S[Servicio de comprobación]
    S --> HTTP[Comprobación HTTP]
    S --> TCP[Conexión TCP / socket]
    S --> P[Ping auxiliar, cuando está disponible]
    HTTP --> DB
    TCP --> DB
    P --> DB
```

## Flujo de monitoreo

1. Se registran los equipos que se desean supervisar y se habilita su monitoreo.
2. El servicio externo de cron solicita el endpoint `/api/cron/revisar-hosts/` cada 10 minutos.
3. El endpoint valida el token configurado en el servidor antes de iniciar la revisión.
4. Se recorren los equipos cuyo monitoreo está habilitado (`activo=True`).
5. Se comprueba el servicio configurado mediante HTTP o una conexión TCP.
6. Se guarda un registro de chequeo. Si el resultado no es `up`, también se crea una alerta crítica.
7. La interfaz consulta la API para presentar el estado más reciente, el último chequeo y los registros disponibles.

> **Nota sobre ICMP/Ping:** el ping se conserva como comprobación auxiliar para obtener una medida de latencia cuando el comando está disponible en el entorno. En plataformas donde no está instalado o permitido, la comprobación principal HTTP/TCP sigue siendo la referencia para determinar el estado del servicio.

## Capturas de pantalla

### Inicio de sesión
![Inicio de sesión](docs/images/inicio-sesion.png)

### Listado de equipos
![Listado de equipos](docs/images/listado-equipos.png)

### Formulario para registrar equipo (paso 1)
![Formulario para registrar equipo (paso 1)](docs/images/registrar-equipo-paso-1.png)

### Formulario para registrar equipo (paso 2)
![Formulario para registrar equipo (paso 2)](docs/images/registrar-equipo-paso-2.png)

### Formulario para editar equipo
![Formulario para editar equipo)](docs/images/editar-equipo.png)

### Historial de chequeos
![Historial de chequeos](docs/images/historial-chequeos.png)

### Listado de alertas
![Listado de alertas](docs/images/alertas.png)

## Requisitos

- Python 3.14.2.
- PostgreSQL instalado y en ejecución, o una instancia PostgreSQL accesible.
- Git.
- pip.
- Acceso a la red de los equipos que se desea supervisar.
- Para el monitoreo programado en producción también se necesita un servicio de cron externo capaz de realizar solicitudes HTTP GET, como cron-jobs.org.

## Instalación y ejecución local

### 1. Clonar el repositorio

```bash
git clone https://github.com/keving259/django-monitoreo-de-red.git
cd django-monitoreo-de-red
```

### 2. Crear y activar un entorno virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Instalar las dependencias

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurar las variables de entorno

El proyecto utiliza `django-environ` para leer `DATABASE_URL` y carga las variables de un archivo `.env` ubicado en la raíz del proyecto. Se crea un archivo `.env` con valores adecuados para tu entorno:

```dotenv
SECRET_KEY=reemplazar-esto-por-una-clave-segura
DATABASE_URL=postgresql://usuario:contraseña@localhost:5432/monitoreo_red
CRON_SECRET_TOKEN=reemplazar-esto-por-un-token-largo-y-aleatorio

# Opcionales: el comando seed_roles_and_users los usa para crear un superusuario
# si el nombre de usuario todavía no existe.
ADMIN_USERNAME=admin
ADMIN_PASSWORD=reemplazar-esta-contraseña
```

Asegurarse de que la base de datos indicada en `DATABASE_URL` exista y que el usuario tenga permisos para conectarse y ejecutar operaciones sobre ella.

No publicar el archivo `.env`, contraseñas, claves secretas ni el token de cron. Se deben utilizar variables de entorno en el servicio de despliegue.

### 5. Aplicar migraciones

```bash
python manage.py migrate
```

### 6. Crear los grupos y, opcionalmente, el superusuario

```bash
python manage.py seed_roles_and_users
```

El comando crea los grupos `Administrador`, `Sistema` y `Solo monitoreo`. Si `ADMIN_USERNAME` y `ADMIN_PASSWORD` están definidos y el usuario aún no existe, también crea un superusuario y lo agrega al grupo `Administrador`.

### 7. Iniciar el servidor de desarrollo

```bash
python manage.py runserver
```

Abre http://127.0.0.1:8000/. La ruta raíz redirige a la pantalla de inicio de sesión.

## Configuración del monitoreo automático

En el despliegue actual, el proceso de comprobación se activa mediante una solicitud al endpoint:

```text
GET https://<dominio-de-la-aplicacion>/api/cron/revisar-hosts/?token=<CRON_SECRET_TOKEN>
```

Configura en Render la variable de entorno `CRON_SECRET_TOKEN` y registra en cron-jobs.org una tarea que solicite esa URL cada 10 minutos. El valor enviado en `token` debe coincidir exactamente con el valor configurado en el servidor.

El endpoint responde con un error `403` cuando el token falta, no coincide o no está configurado. Si la validación es correcta, ejecuta la revisión de los equipos habilitados y devuelve la cantidad procesada.

> El token es secreto: no agregarlo al repositorio ni incluirlo en capturas o documentación pública. Como actualmente se transmite como parámetro de la URL, evita compartir los registros de cron o de acceso que puedan contenerlo.

## Consideración sobre el intervalo por equipo

Cada equipo almacena un `intervalo_chequeo` expresado en segundos y la interfaz permite configurarlo. Sin embargo, en la implementación actual, la tarea invocada por cron recorre todos los equipos habilitados en cada ejecución; el servicio de comprobación todavía no utiliza ese intervalo para decidir individualmente cuándo revisar cada equipo. Por tanto, la periodicidad efectiva global es la configurada en cron (10 minutos en el despliegue descrito).

## API REST

Las rutas REST se encuentran agrupadas bajo `/api/`. La API utiliza autenticación por sesión y token; por defecto, las rutas requieren un usuario autenticado, salvo las rutas que declaran permisos específicos.

| Método | Endpoint | Descripción |
|---|---|---|
| `POST` | `/api/login/` | Autentica al usuario y devuelve un token. |
| `POST` | `/api/logout/` | Cierra la sesión y elimina el token asociado al usuario autenticado. |
| `GET` | `/api/hosts/` | Lista los equipos. |
| `POST` | `/api/hosts/` | Registra un equipo, según los permisos del usuario. |
| `GET` | `/api/hosts/{id}/` | Consulta un equipo. |
| `PUT` / `PATCH` | `/api/hosts/{id}/` | Actualiza un equipo, según los permisos del usuario. |
| `DELETE` | `/api/hosts/{id}/` | Elimina un equipo, según los permisos del usuario. |
| `GET` | `/api/checks/` | Consulta los registros de chequeo. |
| `GET` | `/api/checks/{id}/` | Consulta un chequeo. |
| `GET` | `/api/alerts/` | Consulta las alertas. |
| `GET` | `/api/alerts/{id}/` | Consulta una alerta. |
| `GET` | `/api/cron/revisar-hosts/?token=...` | Ejecuta la revisión si el token es válido. |

Para las rutas protegidas por token, envía el encabezado:

```http
Authorization: Token <token_obtenido_al_iniciar_sesion>
```

Las rutas de interfaz web son `/login/`, `/hosts/`, `/checks/` y `/alerts/`. También se conserva la interfaz administrativa de Django en `/admin/`.

## Estructura principal del proyecto

```text
django-monitoreo-de-red/
├── hosts/
│   ├── models.py                 # Modelo de equipos (Host)
│   └── views.py                  # Vista de la página de equipos
├── monitoreo_de_red/
│   ├── settings.py               # Configuración de Django y PostgreSQL
│   ├── urls.py                   # Rutas web, API y endpoint de cron
│   ├── api.py                    # ViewSets de equipos, chequeos y alertas
│   ├── serializers.py            # Serializadores de la API
│   ├── permissions.py            # Reglas de permisos por grupo
│   ├── views.py                  # Inicio y cierre de sesión
│   ├── templates/                # Plantillas HTML
│   └── static/                   # CSS y JavaScript
├── network_checks/
│   ├── models.py                 # Modelos Chequeo y Alerta
│   ├── views.py                  # Vistas de chequeos y alertas
│   ├── views_cron.py             # Endpoint llamado por cron
│   ├── services/
│   │   └── checks.py             # Lógica HTTP, TCP y ping auxiliar
│   └── management/commands/
│       └── seed_roles_and_users.py
├── build.sh                      # Preparación del despliegue
├── manage.py
├── pytest.ini
└── requirements.txt
```

## Roles y permisos

El proyecto define los siguientes grupos:

| Grupo | Alcance general |
|---|---|
| `Administrador` | Puede crear, consultar, modificar y eliminar equipos. |
| `Sistema` | Puede crear equipos; puede modificar o eliminar los equipos de los que es propietario. |
| `Solo monitoreo` | Puede consultar la información, sin permisos de modificación sobre equipos. |

Las comprobaciones y alertas se exponen mediante ViewSets de solo lectura. Las operaciones de escritura sobre equipos se restringen mediante `HostPermission`.

## Pruebas

El repositorio incluye `pytest`, `pytest-django` y una configuración en `pytest.ini`. Para ejecutar la suite disponible:

```bash
pytest
```

## Despliegue

El proyecto está desplegado en Render. El archivo `build.sh` contiene los pasos de preparación:

```bash
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py seed_roles_and_users
```

Configurar las variables de entorno necesarias en Render, especialmente `SECRET_KEY`, `DATABASE_URL`, `CRON_SECRET_TOKEN` y, cuando se requiera crear el superusuario durante el build, `ADMIN_USERNAME` y `ADMIN_PASSWORD`.

El proyecto incluye configuración WSGI en `monitoreo_de_red.wsgi` y Gunicorn entre sus dependencias. Si se necesita definir el comando de inicio del servicio, el comando WSGI habitual es:

```bash
gunicorn monitoreo_de_red.wsgi:application
```

## Licencia

Este proyecto se distribuye bajo la Licencia MIT. Puede ser utilizado, copiado, modificado y crearse forks, siempre que se conserve el aviso de copyright y el texto de la licencia en las copias o partes sustanciales del software. Consulta el archivo LICENSE.

## Autor

keving259  
Repositorio: github.com/keving259/django-monitoreo-de-red

---

<p align="center">
  Hecho con Python, Django y PostgreSQL.
</p>
