-- Productos
INSERT INTO productos (nombre, categoria, precio, stock) VALUES
('Mouse inalámbrico', 'Accesorios', 120.00, 15),
('Teclado mecánico', 'Accesorios', 250.00, 8),
('Monitor LED 24"', 'Pantallas', 900.00, 5),
('Laptop Lenovo IdeaPad', 'Computadoras', 4500.00, 3),
('Cargador USB-C', 'Accesorios', 80.00, 25);

-- Clientes
INSERT INTO clientes (nombre, ciudad, telefono) VALUES
('Juan Pérez', 'Guatemala', '5551-2233'),
('Ana López', 'Antigua Guatemala', '5587-4411'),
('Carlos Gómez', 'Escuintla', '5544-7788'),
('Lucía Hernández', 'Guatemala', '5599-6655');

--Proveedores
INSERT INTO proveedores (nombre, ciudad) VALUES
('TecnoDistribuidora S.A.', 'Guatemala'),
('ElectroMundo', 'Mixco'),
('Digital Center', 'Antigua Guatemala');

--Compras
INSERT INTO compras (cliente_id, producto_id, fecha, cantidad, total) VALUES
(1, 1, '2025-11-01', 2, 240.00),
(2, 4, '2025-11-02', 1, 4500.00),
(3, 3, '2025-11-03', 1, 900.00),
(4, 2, '2025-11-03', 1, 250.00),
(1, 5, '2025-11-04', 3, 240.00);
