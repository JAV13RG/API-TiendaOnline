-- =====================================================================
-- SCRIPT 2: CREACIÓN DEL USUARIO Y ASIGNACIÓN DE PERMISOS
-- Ejecutar conectado a PostgreSQL como administrador (usuario postgres),
-- después de 01_crear_base_datos.sql.
-- =====================================================================

-- CREAR UN USUARIO Y SU CONTRASEÑA
CREATE USER admin_tienda WITH PASSWORD 'admin123';

-- CONFIGURAR PARAMETROS RECOMENDADOS POR DJANGO
ALTER ROLE admin_tienda SET client_encoding TO 'utf8';
ALTER ROLE admin_tienda SET default_transaction_isolation TO 'read committed';
ALTER ROLE admin_tienda SET timezone TO 'UTC';

-- ASIGNAR PERMISOS SOBRE LA BASE DE DATOS
GRANT ALL PRIVILEGES ON DATABASE tienda_online_db TO admin_tienda;

-- Desde PostgreSQL 15 el esquema "public" ya no permite crear tablas a
-- cualquier usuario. Al dejar a admin_tienda como dueño de la base de datos,
-- puede crear las tablas al ejecutar "python manage.py migrate".
ALTER DATABASE tienda_online_db OWNER TO admin_tienda;
