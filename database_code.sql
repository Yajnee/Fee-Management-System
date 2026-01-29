CREATE TABLE fee (
    rollNo INT PRIMARY KEY,
    name VARCHAR(50),
    total_fee INT,
    paid_fee INT,
    remaining INT
);
SHOW TABLES;
DELIMITER $$

CREATE PROCEDURE insert_600()
BEGIN
    DECLARE i INT DEFAULT 1;
    WHILE i <= 600 DO
        INSERT INTO fee VALUES (
            i,
            CONCAT('Student_', i),
            50000,
            (i % 5) * 10000,
            50000 - ((i % 5) * 10000)
        );
        SET i = i + 1;
    END WHILE;
END$$

DELIMITER ;
CALL insert_600();
SELECT COUNT(*) FROM fee;



