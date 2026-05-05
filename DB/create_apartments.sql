CREATE TABLE apartments (
    apartment_id SERIAL PRIMARY KEY,
    project_name VARCHAR(100) NOT NULL,
    floor_number INT NOT NULL,
    number_of_rooms INT NOT NULL,
    price NUMERIC(10,2) NOT NULL,
    area NUMERIC(10,2) NOT NULL,
    is_sold BOOLEAN NOT NULL DEFAULT FALSE
);


















