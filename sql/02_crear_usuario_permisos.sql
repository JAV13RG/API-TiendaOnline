-- CREAR UN USUARIO Y SU CONTRASEÑA
-- IMPORTANTE: reemplaza 'cambia_esta_contrasena' por una contraseña propia y
-- escribe la misma en DB_PASSWORD de tu archivo .env (nunca la subas a GitHub).
CREATE USER admin_tienda WITH PASSWORD 'cambia_esta_contrasena';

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

-- Quitar a PUBLIC (cualquier usuario) la posibilidad de conectarse a la base;
-- solo admin_tienda (dueño) y los administradores pueden hacerlo.
REVOKE CONNECT ON DATABASE tienda_online_db FROM PUBLIC;