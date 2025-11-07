CREATE TABLE productos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(50),
    categoria VARCHAR(30),
    precio DECIMAL
);

CREATE TABLE clientes (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(50),
    ciudad VARCHAR(30)
);

CREATE TABLE compras (
    id SERIAL PRIMARY KEY,
    cliente_id INT REFERENCES clientes(id),
    producto_id INT REFERENCES productos(id),
    fecha DATE
);

INSERT INTO productos (nombre, categoria, precio)
VALUES 
('Laptop HP', 'Electrónica', 800),
('Mouse Logitech', 'Accesorios', 25),
('Teclado Redragon', 'Accesorios', 45);

INSERT INTO clientes (nombre, ciudad)
VALUES 
('Ana López', 'Guatemala'),
('Carlos Pérez', 'Antigua'),
('Sofía Díaz', 'Escuintla');

INSERT INTO compras (cliente_id, producto_id, fecha)
VALUES 
(1, 1, '2024-11-01'),
(2, 2, '2024-11-02'),
(3, 3, '2024-11-03');
