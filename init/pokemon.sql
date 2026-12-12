SET SQL_MODE="NO_AUTO_VALUE_ON_ZERO";

USE `tp`;

CREATE OR REPLACE TABLE pokemon_card (
    `id` varchar(25) NOT NULL PRIMARY KEY,
    `card_set` varchar(50) NOT NULL,
    `series` varchar(50) NOT NULL,
    `publisher` varchar(50) NOT NULL,
    `generation` varchar(50) NOT NULL,
    `release_date` datetime NOT NULL,
    `artist` varchar(100) NOT NULL,
    `name` varchar(100) NOT NULL,
    `set_num` int(10) NOT NULL,
    `pokedex_numb` int(10),
    `types` varchar(250),
    `supertype` varchar(100) NOT NULL,
    `evolvesFrom` varchar(100),
    `evolvesTo` varchar(100),
    `rarity` varchar(100)
);

CREATE OR REPLACE TABLE collection_items (
    `id` int(10) unsigned NOT NULL auto_increment PRIMARY KEY,
    `card_id` varchar(25) NOT NULL,
    `added_date` datetime NOT NULL default CURRENT_TIMESTAMP, 
    `condition` varchar(50) NOT NULL,
    `cost` decimal(10,0) NOT NULL default '0',
    `status` varchar(50) NOT NULL,
    `photo` varchar(50),
    CONSTRAINT `fk_card_id`
        FOREIGN KEY (card_id) REFERENCES pokemon_card (id)
        ON DELETE CASCADE
        ON UPDATE RESTRICT
);

CREATE TABLE `collectionneurs` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `courriel` VARCHAR(150) NOT NULL,
  `mot_de_passe` VARCHAR(255) NOT NULL,
  `credit` DECIMAL(10,0) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  CONSTRAINT `uk_collectionneur_courriel` UNIQUE (`courriel`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;


-- vider le contenu de elements_collection avant d'ajouter la contrainte de clé étrangère.
DELETE FROM `collection_items`;


ALTER TABLE `collection_items`
  ADD COLUMN `id_collectionneur` INT(10) UNSIGNED NOT NULL AFTER `id`,
  ADD CONSTRAINT `fk_elements_collectionneur` 
    FOREIGN KEY (`id_collectionneur`) REFERENCES `collectionneurs` (`id`);

CREATE TABLE `offres` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `id_elem_collection` INT(10) UNSIGNED NOT NULL,
  `id_collectionneur` INT UNSIGNED NOT NULL,
  `prix_offert` DECIMAL(10,0) NOT NULL,
  `date` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP(),
  `statut` ENUM('en attente', 'acceptée', 'refusée') NOT NULL DEFAULT 'en attente',
  PRIMARY KEY (`id`),
  CONSTRAINT `uk_offres_composite` UNIQUE (`id_elem_collection`, `id_collectionneur`, `date`),
  CONSTRAINT `fk_offres_element` FOREIGN KEY (`id_elem_collection`) REFERENCES `collection_items` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_offres_collectionneur` FOREIGN KEY (`id_collectionneur`) REFERENCES `collectionneurs` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;

ALTER TABLE `collectionneurs` ADD COLUMN `estactif` BOOLEAN NOT NULL DEFAULT TRUE;

INSERT INTO collectionneurs (courriel, mot_de_passe, credit) 
VALUES 
    ('invite@garneau.ca',
    '4f42378d53b50a1c73d9a57f1550540ea0c3c0d5ceaf671394f2d200d4f95eafdcd6ff816c08e4c4364dc3ccc8bcf5a29cb003f05ff3089df5c852dc30d8fd8c',
    100),
    ('admin@garneau.ca',
    '4f42378d53b50a1c73d9a57f1550540ea0c3c0d5ceaf671394f2d200d4f95eafdcd6ff816c08e4c4364dc3ccc8bcf5a29cb003f05ff3089df5c852dc30d8fd8c',
    100);