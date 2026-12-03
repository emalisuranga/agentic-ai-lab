-- Runs once, when the postgres_data volume is first initialised.
-- A separate database for integration tests, so tests never touch dev data.
CREATE DATABASE japan_buddy_test;
