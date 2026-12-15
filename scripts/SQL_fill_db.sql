INSERT INTO dw.dim_product(name, description, price_unit, valid_from) VALUES
('Parafuso M6', 'Parafuso sextavado em aço inox, 6mm', 0.15, '2024-01-01'),
('Parafuso M8', 'Parafuso sextavado em aço inox, 8mm', 0.22, '2024-01-01'), ('Porca M6', 'Porca em aço galvanizado, 6mm', 0.05, '2024-01-01'),
('Anilha 8mm', 'Anilha lisa em aço zincado', 0.03, '2024-01-01'), ('Rolamento 6204', 'Rolamento de esferas 20x47x14', 4.90, '2024-01-01'),
('Rolamento 6305', 'Rolamento de esferas 25x62x17', 7.50, '2024-01-01'), ('Correia Trapezoidal', 'Correia em borracha perfil A', 12.80, '2024-01-01'),
('Motor Elétrico 1kW', 'Motor trifásico 1kW 1400rpm', 189.00, '2024-01-01'), ('Motor Elétrico 3kW', 'Motor trifásico 3kW 1400rpm', 349.00, '2024-01-01'),
('Bomba Hidráulica', 'Bomba de engrenagens 10cc', 229.90, '2024-01-01'); 

INSERT INTO dw.dim_factory(name, description, location) VALUES
('Fábrica Norte', 'Produção de componentes metálicos', 'Maia'), ('Fábrica Litoral', 'Montagem de motores e bombas', 'Aveiro'),
('Fábrica Centro', 'Produção de perfis e chapas', 'Leiria'), ('Fábrica Sul', 'Componentes elétricos', 'Setúbal'),
('Fábrica Minho', 'Fixação e pequenas peças', 'Braga'), ('Fábrica Interior', 'Armazém e logística', 'Viseu'),
('Fábrica Douro', 'Tratamento de superfícies', 'Vila Real'), ('Fábrica Atlântico', 'Produção de válvulas e tubagens', 'Matosinhos'),
('Fábrica Planície', 'Montagem de quadros elétricos', 'Évora'), ('Fábrica Algarve', 'Embalagem e expedição', 'Faro');

INSERT INTO dw.dim_client(name, address, nif, valid_from) VALUES
('José Silva', 'Porto', '213456781', '2024-01-01'), ('Maria Santos', 'Lisboa', '224567892', '2024-01-01'), 
('Pedro Ferreira', 'Braga', '235678903', '2024-01-01'), ('Ana Pereira', 'Coimbra', '246789014', '2024-01-01'), 
('Tiago Oliveira', 'Aveiro', '257890125', '2024-01-01'), ('Inês Costa', 'Maia', '268901236', '2024-01-01'),
('Rui Martins', 'Faro', '279012347', '2024-01-01'), ('Sofia Sousa', 'Viseu', '281234568', '2024-01-01'),
('Diogo Gomes', 'Leiria', '292345679', '2024-01-01'), ('Marta Lopes', 'Guimarães', '203456780', '2024-01-01');


INSERT INTO dw.fact_deliveries( product_key, factory_key, client_key, arrival_date, delivery_date, quantity) VALUES
( 1, 1, 1, '2024-01-08', '2024-01-12', 500), ( 2, 5, 3, '2024-01-22', '2024-01-29', 350),
( 8, 2, 5, '2024-02-05', '2024-02-19', 4), ( 5, 1, 2, '2024-02-14', '2024-02-20', 120),
( 10, 2, 7, '2024-03-03', '2024-03-17', 2), ( 3, 5, 4, '2024-03-18', '2024-03-21', 800),
( 7, 3, 9, '2024-04-09', '2024-04-15', 60), ( 9, 2, 6, '2024-04-25', '2024-05-10', 3),
( 4, 5, 8, '2024-05-13', '2024-05-16', 1000), ( 6, 1, 10, '2024-06-02', '2024-06-09', 90),
( 1, 7, 2, '2024-06-20', '2024-06-24', 650), ( 8, 4, 1, '2024-07-11', '2024-07-25', 6), 
( 2, 8, 3, '2024-08-05', '2024-08-12', 400), ( 5, 6, 5, '2024-09-16', '2024-09-23', 75), 
( 10, 9, 7, '2024-10-07', '2024-10-21', 1), ( 7, 3, 4, '2024-11-04', '2024-11-11', 45),
( 9, 2, 8, '2024-12-02', '2024-12-16', 5), ( 3, 10, 6, '2025-01-13', '2025-01-17', 900),
( 6, 1, 9, '2025-02-10', '2025-02-18', 110), ( 4, 5, 10, '2025-03-03', '2025-03-06', 1200);
