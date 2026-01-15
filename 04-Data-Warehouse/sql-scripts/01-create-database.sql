-- =============================================
-- Project Direction Data Warehouse
-- Database Creation Script (SQLite)
-- =============================================

-- Note: SQLite creates the database file automatically
-- when you first connect to it. No explicit CREATE DATABASE
-- statement is needed like in MySQL/PostgreSQL.

-- =============================================
-- Database: direction_dw.db
-- =============================================
-- This is a SQLite database file that will be created at:
-- 04-Data-Warehouse/direction_dw.db

-- =============================================
-- Connection Parameters
-- =============================================
-- Database Type: SQLite 3
-- File Path: ./direction_dw.db (relative to 04-Data-Warehouse)
-- Encoding: UTF-8

-- Python Connection:
-- import sqlite3
-- conn = sqlite3.connect('direction_dw.db')

-- Power BI Connection:
-- 1. Install SQLite ODBC driver: http://www.ch-werner.de/sqliteodbc/
-- 2. In Power BI: Get Data → ODBC
-- 3. Select SQLite3 DSN or configure manually
-- 4. Point to: direction_dw.db

-- =============================================
-- Enable Foreign Keys (run at start of session)
-- =============================================
PRAGMA foreign_keys = ON;

-- =============================================
-- Database Settings
-- =============================================
PRAGMA encoding = "UTF-8";
PRAGMA journal_mode = WAL;  -- Better concurrent access
PRAGMA synchronous = NORMAL;

-- =============================================
-- Verify Database
-- =============================================
-- Run this to check tables exist:
-- SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;

-- Expected output:
-- DimDate
-- DimPriority
-- DimTrack
-- DimUser
-- FactTaskActivity
