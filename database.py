import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ev_station.db')


def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Таблица пользователей (user и manager)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            balance REAL DEFAULT 0,
            park_number INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Таблица станций
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS stations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            distance REAL DEFAULT 0,
            time_minutes INTEGER DEFAULT 0,
            status TEXT DEFAULT 'active',
            price REAL DEFAULT 5.8,
            ccs_available INTEGER DEFAULT 4,
            ccs_total INTEGER DEFAULT 4,
            chademo_available INTEGER DEFAULT 2,
            chademo_total INTEGER DEFAULT 2,
            type2_available INTEGER DEFAULT 2,
            type2_total INTEGER DEFAULT 2,
            lat REAL DEFAULT 0,
            lng REAL DEFAULT 0
        )
    ''')

    # Таблица сессий зарядки
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            station_id INTEGER,
            station_name TEXT,
            energy REAL DEFAULT 0,
            cost REAL DEFAULT 0,
            date TEXT,
            status TEXT DEFAULT 'completed',
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Таблица транзакций
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            type TEXT,
            date TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Таблица промокодов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS promocodes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE,
            bonus REAL,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Таблица сообщений поддержки
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS support_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            message TEXT,
            reply TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            replied_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Добавляем тестового менеджера
    cursor.execute('SELECT COUNT(*) FROM users WHERE role = "manager"')
    if cursor.fetchone()[0] == 0:
        import hashlib
        manager_hash = hashlib.sha256("manager123".encode()).hexdigest()
        cursor.execute('''INSERT INTO users (name, email, phone, password, role, balance, park_number) 
                          VALUES (?, ?, ?, ?, ?, ?, ?)''',
                       ('Менеджер поддержки', 'manager@evstation.ru', '+7 (999) 000-00-02', manager_hash, 'manager', 0,
                        0))

    # Добавляем тестовые станции (больше активных)
    cursor.execute('SELECT COUNT(*) FROM stations')
    if cursor.fetchone()[0] == 0:
        test_stations = [
            ('ТРЦ Планета', 'пр. Мира, 78', 0.8, 3, 'active', 5.8, 4, 4, 2, 2, 2, 2, 55.7558, 37.6176),
            ('Северное шоссе', 'Северное шоссе, 45А', 1.2, 5, 'active', 6.2, 4, 4, 2, 2, 2, 2, 55.7658, 37.6276),
            ('Аэропорт Внуково', 'ул. Вокзальная, 1', 4.5, 12, 'active', 7.5, 6, 6, 3, 3, 3, 3, 55.7858, 37.6376),
            ('Бизнес-парк', 'ул. Ленина, 15', 2.0, 6, 'maintenance', 6.5, 2, 4, 1, 2, 3, 3, 55.7458, 37.6076),
            ('Южный парк', 'ул. Южная, 88', 3.2, 9, 'active', 5.5, 4, 4, 2, 2, 2, 2, 55.7358, 37.5976),
            ('ТРЦ Галерея', 'ул. Садовая, 23', 1.5, 4, 'active', 6.8, 4, 4, 2, 2, 3, 3, 55.7258, 37.5876),
            ('Северная', 'ул. Северная, 12', 2.8, 8, 'active', 5.9, 4, 4, 2, 2, 2, 2, 55.7158, 37.5776),
            ('Восточная', 'ул. Восточная, 45', 3.5, 10, 'active', 6.3, 4, 4, 2, 2, 2, 2, 55.7058, 37.5676),
        ]
        cursor.executemany('''INSERT INTO stations (name, address, distance, time_minutes, status, price, 
                              ccs_available, ccs_total, chademo_available, chademo_total, type2_available, type2_total, lat, lng) 
                              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', test_stations)

    # Добавляем тестовые промокоды
    cursor.execute('SELECT COUNT(*) FROM promocodes')
    if cursor.fetchone()[0] == 0:
        cursor.execute('INSERT INTO promocodes (code, bonus) VALUES (?, ?)', ('WELCOME100', 100))
        cursor.execute('INSERT INTO promocodes (code, bonus) VALUES (?, ?)', ('EV2026', 200))
        cursor.execute('INSERT INTO promocodes (code, bonus) VALUES (?, ?)', ('SUMMER50', 50))
        cursor.execute('INSERT INTO promocodes (code, bonus) VALUES (?, ?)', ('CHARGE50', 50))
        cursor.execute('INSERT INTO promocodes (code, bonus) VALUES (?, ?)', ('ELECTRO', 150))

    conn.commit()
    conn.close()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


init_db()