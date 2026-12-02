# API de Tienda Online - Backend

Sistema centralizado para digitalizar la gestión de ventas, pedidos y mantener registros históricos consistentes. El proyecto está construido con Django y Django REST Framework (DRF), utilizando PostgreSQL como motor de base de datos.

Incluye:
- **API REST** (Evaluación 2): `ModelViewSet` + `DefaultRouter` para Categorías y Productos.
- **CRUD web** (Evaluación 3): vistas basadas en clases nativas de Django (`ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`), formularios `ModelForm` con widgets personalizados y navegación mediante menú y botones.

## Requisitos Previos
- Python 3.x
- Git
- PostgreSQL (Motor de base de datos)

## Instrucciones de Instalación y Ejecución

**1. Clonar el repositorio:**
```bash
git clone https://github.com/JAV13RG/API-TiendaOnline.git
cd API-TiendaOnline
```

**2. Crear y activar el ambiente virtual:**

- En Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```
- En macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Instalar dependencias:**
```bash
pip install -r requirements.txt
```

**4. Configurar la Base de Datos:**
- Asegúrate de que el servicio de PostgreSQL esté en ejecución.
- Conectado como administrador (usuario `postgres`) en tu gestor de base de datos (por ejemplo, DBeaver o pgAdmin), ejecuta en orden los scripts de la carpeta `sql/`:
  1. `sql/01_crear_base_datos.sql`: crea la base de datos `tienda_online_db`.
  2. `sql/02_crear_usuario_permisos.sql`: crea el usuario `admin_tienda`, configura sus parámetros y le asigna los permisos (incluye la propiedad de la base de datos, necesaria en PostgreSQL 15 o superior para que `migrate` pueda crear las tablas).

**5. Configurar las variables de entorno:**
- Crear un archivo llamado `.env` en la raíz del proyecto (ya se incluye uno de ejemplo en el repositorio).
- Añade las siguientes variables y ajusta los valores si es necesario:
```bash
SECRET_KEY=tu_secret_key_aqui
DB_NAME=tienda_online_db
DB_USER=admin_tienda
DB_PASSWORD=admin123
DB_HOST=127.0.0.1
DB_PORT=5432
```

**6. Aplicar las migraciones:**
```bash
python manage.py migrate
```

**7. Crear un usuario para ingresar al sistema:**
Las pantallas del CRUD requieren iniciar sesión. Crea un usuario con:
```bash
python manage.py createsuperuser
```

**8. Ejecutar en el servidor local:**
```bash
python manage.py runserver
```

## Navegación del sistema

| Pantalla | URL | Acceso |
|---|---|---|
| Bienvenida | `http://127.0.0.1:8000/` | **Pública** |
| Iniciar sesión | `http://127.0.0.1:8000/accounts/login/` | Pública |
| Listado de categorías (ListView) | `http://127.0.0.1:8000/categorias/` | Requiere sesión |
| Nueva categoría (CreateView) | `http://127.0.0.1:8000/categorias/nueva/` | Requiere sesión |
| Detalle de categoría (DetailView) | `http://127.0.0.1:8000/categorias/<id>/` | Requiere sesión |
| Editar categoría (UpdateView) | `http://127.0.0.1:8000/categorias/<id>/editar/` | Requiere sesión |
| Eliminar categoría (DeleteView) | `http://127.0.0.1:8000/categorias/<id>/eliminar/` | Requiere sesión |
| Listado de productos (ListView) | `http://127.0.0.1:8000/productos/` | Requiere sesión |
| Nuevo producto (CreateView) | `http://127.0.0.1:8000/productos/nuevo/` | Requiere sesión |
| Detalle de producto (DetailView) | `http://127.0.0.1:8000/productos/<id>/` | Requiere sesión |
| Editar producto (UpdateView) | `http://127.0.0.1:8000/productos/<id>/editar/` | Requiere sesión |
| Eliminar producto (DeleteView) | `http://127.0.0.1:8000/productos/<id>/eliminar/` | Requiere sesión |
| Panel de administración | `http://127.0.0.1:8000/admin/` | Requiere superusuario |

La barra de navegación superior (Inicio, Categorías, Productos, API REST, Iniciar/Cerrar sesión) está disponible en todas las pantallas. Cada listado tiene botones **Ver**, **Editar** y **Eliminar** por registro y un botón **Nuevo** para crear. La eliminación siempre pasa por una pantalla de confirmación previa.

## Endpoints de la API REST
- Raíz de la API: `http://127.0.0.1:8000/api/`
- Categorías: `http://127.0.0.1:8000/api/categorias/`
- Productos: `http://127.0.0.1:8000/api/productos/`

## Estructura del CRUD web (Evaluación 3)

```
api_ventas/
├── forms.py        # CategoriaForm y ProductoForm (ModelForm + widgets)
├── views.py        # Vistas CBV (List/Detail/Create/Update/Delete) + ViewSets de la API
├── urls.py         # Rutas del CRUD web y del router de la API
└── templates/
    ├── base.html                    # Plantilla base con menú de navegación
    ├── inicio.html                  # Bienvenida (vista pública)
    ├── registration/login.html      # Inicio de sesión
    └── api_ventas/
        ├── categoria_list.html / categoria_detail.html
        ├── categoria_form.html / categoria_confirm_delete.html
        ├── producto_list.html / producto_detail.html
        └── producto_form.html / producto_confirm_delete.html
```

### Formularios (`forms.py`)
- **CategoriaForm**: campos `nombre` (`TextInput`) y `descripcion` (`Textarea`, `rows=4`). Valida largo mínimo y que no se repita el nombre.
- **ProductoForm**: campos `nombre` (`TextInput`), `descripcion` (`Textarea`), `precio` (`NumberInput`, `min=0`, `step=0.01`) y `categoria` (`Select`). Valida que el precio no sea negativo.
- Todos los controles usan atributos HTML (`class`, `placeholder`, `rows`, `min`, `step`, `maxlength`) para el estilo Bootstrap.
- `fecha_creacion` no se expone en el formulario porque se asigna automáticamente (`auto_now_add=True`).

### Vistas omitidas
No se omitió ninguna vista: **Categoría** y **Producto** cuentan con ListView, DetailView, CreateView, UpdateView y DeleteView.

### Seguridad
Todas las vistas del CRUD usan `LoginRequiredMixin`; la única vista pública es la página de bienvenida (y la pantalla de inicio de sesión necesaria para acceder). Al eliminar una categoría se avisa que sus productos también se eliminarán (`on_delete=CASCADE`).

## Evidencias
Las evidencias de cada evaluación se encuentran en la raíz del repositorio (`evidencia_EV2.pdf`, `evidencia_EV3.pdf`).
