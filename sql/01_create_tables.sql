
CREATE DATABASE IF NOT EXISTS f1_performance_intelligence CHARACTER SET utf8mb4;
USE f1_performance_intelligence;

CREATE TABLE IF NOT EXISTS dim_driver (
    driver_id INT AUTO_INCREMENT PRIMARY KEY,
    driver_code VARCHAR(10),
    driver_number INT,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    nationality VARCHAR(100),
    UNIQUE KEY uq_driver_code (driver_code)
);

CREATE TABLE IF NOT EXISTS dim_constructor (
    constructor_id INT AUTO_INCREMENT PRIMARY KEY,
    constructor_name VARCHAR(100) NOT NULL UNIQUE,
    nationality VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS dim_circuit (
    circuit_id INT AUTO_INCREMENT PRIMARY KEY,
    circuit_ref VARCHAR(100) UNIQUE,
    circuit_name VARCHAR(200) NOT NULL,
    country VARCHAR(100),
    locality VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS dim_race (
    race_id INT AUTO_INCREMENT PRIMARY KEY,
    season YEAR NOT NULL,
    round_number INT NOT NULL,
    race_name VARCHAR(150) NOT NULL,
    race_date DATE,
    circuit_id INT,
    UNIQUE KEY uq_season_round (season, round_number),
    FOREIGN KEY (circuit_id) REFERENCES dim_circuit(circuit_id)
);

CREATE TABLE IF NOT EXISTS fact_race_results (
    result_id INT AUTO_INCREMENT PRIMARY KEY,
    race_id INT NOT NULL,
    driver_id INT NOT NULL,
    constructor_id INT NOT NULL,
    grid_position INT,
    finish_position INT,
    points DECIMAL(6,2) DEFAULT 0,
    laps_completed INT,
    status VARCHAR(100),
    fastest_lap_time VARCHAR(30),
    UNIQUE KEY uq_race_driver (race_id, driver_id),
    FOREIGN KEY (race_id) REFERENCES dim_race(race_id),
    FOREIGN KEY (driver_id) REFERENCES dim_driver(driver_id),
    FOREIGN KEY (constructor_id) REFERENCES dim_constructor(constructor_id)
);

CREATE TABLE IF NOT EXISTS fact_sprint_results (
    sprint_result_id INT AUTO_INCREMENT PRIMARY KEY,
    race_id INT NOT NULL,
    driver_id INT NOT NULL,
    constructor_id INT NOT NULL,
    grid_position INT,
    finish_position INT,
    points DECIMAL(6,2) DEFAULT 0,
    laps_completed INT,
    status VARCHAR(100),
    UNIQUE KEY uq_sprint_race_driver (race_id, driver_id),
    FOREIGN KEY (race_id) REFERENCES dim_race(race_id),
    FOREIGN KEY (driver_id) REFERENCES dim_driver(driver_id),
    FOREIGN KEY (constructor_id) REFERENCES dim_constructor(constructor_id)
);

CREATE TABLE IF NOT EXISTS fact_qualifying (
    qualifying_id INT AUTO_INCREMENT PRIMARY KEY,
    race_id INT NOT NULL,
    driver_id INT NOT NULL,
    constructor_id INT NOT NULL,
    position INT,
    q1_time VARCHAR(30),
    q2_time VARCHAR(30),
    q3_time VARCHAR(30),
    UNIQUE KEY uq_qualifying_race_driver (race_id, driver_id),
    FOREIGN KEY (race_id) REFERENCES dim_race(race_id),
    FOREIGN KEY (driver_id) REFERENCES dim_driver(driver_id),
    FOREIGN KEY (constructor_id) REFERENCES dim_constructor(constructor_id)
);

CREATE TABLE IF NOT EXISTS fact_pit_stops (
    pit_stop_id INT AUTO_INCREMENT PRIMARY KEY,
    race_id INT NOT NULL,
    driver_id INT NOT NULL,
    stop_number INT NOT NULL,
    lap_number INT,
    stop_time VARCHAR(30),
    duration_seconds DECIMAL(8,3),
    UNIQUE KEY uq_pit_stop (race_id, driver_id, stop_number),
    FOREIGN KEY (race_id) REFERENCES dim_race(race_id),
    FOREIGN KEY (driver_id) REFERENCES dim_driver(driver_id)
);

CREATE TABLE IF NOT EXISTS fact_laps (
    lap_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    race_id INT NOT NULL,
    driver_id INT NOT NULL,
    lap_number INT NOT NULL,
    position INT,
    lap_time_ms INT,
    stint_number INT,
    tyre_compound VARCHAR(30),
    tyre_age_laps INT,
    UNIQUE KEY uq_lap (race_id, driver_id, lap_number),
    FOREIGN KEY (race_id) REFERENCES dim_race(race_id),
    FOREIGN KEY (driver_id) REFERENCES dim_driver(driver_id)
);
