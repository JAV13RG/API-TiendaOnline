-- =====================================================================
-- SCRIPT 3 (REFERENCIA / VERIFICACIÓN): GRUPOS Y PERMISOS DE DJANGO
-- Ejecutar conectado a tienda_online_db DESPUÉS de "python manage.py migrate".
--
-- La forma recomendada de crear los grupos es:
--     python manage.py crear_grupos
-- Este script hace lo mismo en SQL (es idempotente) y termina con una
-- consulta para verificar qué permisos tiene cada grupo.
-- =====================================================================

-- 1. Crear los grupos (tabla auth_group)
INSERT INTO auth_group (name) VALUES ('Administradores'), ('Vendedores'), ('Consultores')
ON CONFLICT (name) DO NOTHING;

-- 2. Administradores: todos los permisos de Categoría y Producto
--    + gestión de usuarios y grupos en /admin/
INSERT INTO auth_group_permissions (group_id, permission_id)
SELECT g.id, p.id
FROM auth_group g
JOIN auth_permission p ON TRUE
JOIN django_content_type ct ON ct.id = p.content_type_id
WHERE g.name = 'Administradores'
  AND (
        (ct.app_label = 'api_ventas' AND ct.model IN ('categoria', 'producto'))
     OR (ct.app_label = 'auth' AND p.codename IN ('view_user', 'add_user', 'change_user',
                                                  'view_group', 'add_group', 'change_group',
                                                  'view_permission'))
  )
ON CONFLICT DO NOTHING;

-- 3. Vendedores: ver, crear y editar (no eliminar)
INSERT INTO auth_group_permissions (group_id, permission_id)
SELECT g.id, p.id
FROM auth_group g
JOIN auth_permission p ON TRUE
JOIN django_content_type ct ON ct.id = p.content_type_id
WHERE g.name = 'Vendedores'
  AND ct.app_label = 'api_ventas'
  AND p.codename IN ('view_categoria', 'add_categoria', 'change_categoria',
                     'view_producto',  'add_producto',  'change_producto')
ON CONFLICT DO NOTHING;

-- 4. Consultores: solo lectura
INSERT INTO auth_group_permissions (group_id, permission_id)
SELECT g.id, p.id
FROM auth_group g
JOIN auth_permission p ON TRUE
JOIN django_content_type ct ON ct.id = p.content_type_id
WHERE g.name = 'Consultores'
  AND ct.app_label = 'api_ventas'
  AND p.codename IN ('view_categoria', 'view_producto')
ON CONFLICT DO NOTHING;

-- 5. Verificación: permisos por grupo
SELECT g.name AS grupo, p.codename AS permiso
FROM auth_group g
JOIN auth_group_permissions gp ON gp.group_id = g.id
JOIN auth_permission p ON p.id = gp.permission_id
ORDER BY g.name, p.codename;

-- 6. Verificación: usuarios y sus grupos
SELECT u.username AS usuario, g.name AS grupo, u.is_staff, u.is_superuser
FROM auth_user u
LEFT JOIN auth_user_groups ug ON ug.user_id = u.id
LEFT JOIN auth_group g ON g.id = ug.group_id
ORDER BY u.username;
