"""
Клиент для работы с API - с поддержкой ролей (ADMIN, MANAGER, USER)
"""

import sqlite3
import json
from kivy.storage.jsonstore import JsonStore
from kivy.clock import mainthread
from threading import Thread
import random
import hashlib
from datetime import datetime

from .database import get_db, init_db

API_BASE_URL = "https://your-server.com/api/v1"


class APIClient:
    def __init__(self):
        self.store = JsonStore('user_data.json')
        self._token = None
        self._current_user = None
        self._load_token()
        init_db()

    def _load_token(self):
        try:
            if self.store.exists('auth'):
                data = self.store.get('auth')
                self._token = data.get('token')
                self._current_user = data.get('user')
        except:
            pass

    def _save_token(self, token, user):
        self._token = token
        self._current_user = user
        self.store.put('auth', token=token, user=user)

    def is_authenticated(self):
        return self._token is not None

    def get_current_user(self):
        return self._current_user

    def get_user_role(self):
        return self._current_user.get('role', 'user') if self._current_user else None

    def is_admin(self):
        return self.get_user_role() == 'admin'

    def is_manager(self):
        return self.get_user_role() == 'manager'

    def is_user(self):
        return self.get_user_role() == 'user'

    def logout(self):
        self._token = None
        self._current_user = None
        try:
            self.store.delete('auth')
        except:
            pass

    def login(self, email, password, callback):
        def _request():
            import time
            time.sleep(0.5)

            conn = get_db()
            cursor = conn.cursor()

            hashed = hashlib.sha256(password.encode()).hexdigest()

            cursor.execute(
                'SELECT id, name, email, phone, balance, park_number, role FROM users WHERE email = ? AND password = ?',
                (email, hashed))
            user = cursor.fetchone()
            conn.close()

            if user:
                user_data = dict(user)
                self._save_token(f"token_{user_data['id']}", user_data)
                self._safe_callback(callback, True, {'access_token': self._token, 'user': user_data})
            else:
                self._safe_callback(callback, False, 'Неверный email или пароль')

        Thread(target=_request, daemon=True).start()

    def register(self, name, email, phone, password, role, callback):
        def _request():
            import time
            time.sleep(0.5)

            conn = get_db()
            cursor = conn.cursor()

            cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
            if cursor.fetchone():
                conn.close()
                self._safe_callback(callback, False, 'Пользователь с таким email уже существует')
                return

            hashed = hashlib.sha256(password.encode()).hexdigest()

            if role == 'user':
                cursor.execute('SELECT COUNT(*) FROM users WHERE role = "user"')
                count = cursor.fetchone()[0]
                park_number = count + 1
            else:
                park_number = 0

            cursor.execute('''INSERT INTO users (name, email, phone, password, role, balance, park_number) 
                              VALUES (?, ?, ?, ?, ?, ?, ?)''',
                           (name, email, phone, hashed, role, 0, park_number))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()

            self._safe_callback(callback, True, {
                'user_id': user_id,
                'message': 'Регистрация успешна',
                'role': role,
                'park_number': park_number if role == 'user' else None
            })

        Thread(target=_request, daemon=True).start()

    def get_balance(self, callback):
        def _request():
            if not self._current_user:
                self._safe_callback(callback, True, {'balance': 0})
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('SELECT balance FROM users WHERE id = ?', (self._current_user['id'],))
            result = cursor.fetchone()
            conn.close()

            balance = result['balance'] if result else 0
            self._safe_callback(callback, True, {'balance': balance})

        Thread(target=_request, daemon=True).start()

    def topup_balance(self, amount, callback):
        def _request():
            if not self._current_user:
                self._safe_callback(callback, False, 'Пользователь не авторизован')
                return

            conn = get_db()
            cursor = conn.cursor()

            cursor.execute('UPDATE users SET balance = balance + ? WHERE id = ?', (amount, self._current_user['id']))
            cursor.execute('''INSERT INTO transactions (user_id, amount, type, date) 
                              VALUES (?, ?, ?, ?)''',
                           (self._current_user['id'], amount, 'topup', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            cursor.execute('SELECT balance FROM users WHERE id = ?', (self._current_user['id'],))
            new_balance = cursor.fetchone()['balance']
            conn.commit()
            conn.close()

            self._current_user['balance'] = new_balance
            self._save_token(self._token, self._current_user)

            self._safe_callback(callback, True, {'balance': new_balance})

        Thread(target=_request, daemon=True).start()

    def get_nearby_stations(self, lat, lng, radius_km=10, callback=None):
        def _request():
            import time
            time.sleep(0.3)

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM stations ORDER BY distance LIMIT 10')
            stations = cursor.fetchall()
            conn.close()

            result = []
            for station in stations:
                station_dict = dict(station)
                station_dict['ports'] = [
                    {'type': 'CCS', 'count': f"{station_dict['ccs_available']}/{station_dict['ccs_total']}"},
                    {'type': 'CHAdeMO',
                     'count': f"{station_dict['chademo_available']}/{station_dict['chademo_total']}"},
                    {'type': 'Type 2', 'count': f"{station_dict['type2_available']}/{station_dict['type2_total']}"},
                ]
                status_map = {'active': 'Активна', 'maintenance': 'На обслуживании'}
                station_dict['status_display'] = status_map.get(station_dict['status'], 'Активна')
                result.append(station_dict)

            if callback:
                self._safe_callback(callback, True, {'stations': result})

        Thread(target=_request, daemon=True).start()

    def search_stations(self, query, callback):
        def _request():
            import time
            time.sleep(0.3)

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''SELECT * FROM stations 
                              WHERE name LIKE ? OR address LIKE ? 
                              ORDER BY distance''',
                           (f'%{query}%', f'%{query}%'))
            stations = cursor.fetchall()
            conn.close()

            result = []
            for station in stations:
                station_dict = dict(station)
                station_dict['ports'] = [
                    {'type': 'CCS', 'count': f"{station_dict['ccs_available']}/{station_dict['ccs_total']}"},
                    {'type': 'CHAdeMO',
                     'count': f"{station_dict['chademo_available']}/{station_dict['chademo_total']}"},
                    {'type': 'Type 2', 'count': f"{station_dict['type2_available']}/{station_dict['type2_total']}"},
                ]
                status_map = {'active': 'Активна', 'maintenance': 'На обслуживании'}
                station_dict['status_display'] = status_map.get(station_dict['status'], 'Активна')
                result.append(station_dict)

            if callback:
                self._safe_callback(callback, True, {'stations': result})

        Thread(target=_request, daemon=True).start()

    def start_session(self, station_id, connector_id, callback):
        def _request():
            import time
            time.sleep(0.5)
            session_id = random.randint(1000, 9999)
            self._safe_callback(callback, True, {
                'id': session_id,
                'station_id': station_id,
                'active': True,
                'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })

        Thread(target=_request, daemon=True).start()

    def stop_session(self, session_id, callback):
        def _request():
            import time
            time.sleep(0.5)
            self._safe_callback(callback, True, {
                'session_id': session_id,
                'total_energy': 4.14,
                'total_cost': 20.70,
                'message': 'Сессия завершена'
            })

        Thread(target=_request, daemon=True).start()

    def get_current_session(self, callback):
        def _request():
            import time
            time.sleep(0.3)
            self._safe_callback(callback, True, {'active': False})

        Thread(target=_request, daemon=True).start()

    def get_session_history(self, callback):
        def _request():
            import time
            time.sleep(0.3)

            if not self._current_user:
                self._safe_callback(callback, True, {'sessions': []})
                return

            conn = get_db()
            cursor = conn.cursor()

            if self.is_admin() or self.is_manager():
                cursor.execute('''SELECT s.*, u.name as user_name 
                                  FROM sessions s 
                                  LEFT JOIN users u ON s.user_id = u.id 
                                  ORDER BY s.date DESC LIMIT 20''')
            else:
                cursor.execute('''SELECT * FROM sessions 
                                  WHERE user_id = ? 
                                  ORDER BY date DESC LIMIT 10''', (self._current_user['id'],))

            sessions = cursor.fetchall()
            conn.close()

            result = []
            for session in sessions:
                result.append(dict(session))

            self._safe_callback(callback, True, {'sessions': result})

        Thread(target=_request, daemon=True).start()

    def apply_promocode(self, code, callback):
        def _request():
            import time
            time.sleep(0.3)

            if not self._current_user:
                self._safe_callback(callback, False, 'Пользователь не авторизован')
                return

            conn = get_db()
            cursor = conn.cursor()

            cursor.execute('SELECT bonus FROM promocodes WHERE code = ? AND is_active = 1', (code.upper(),))
            promo = cursor.fetchone()

            if promo:
                bonus = promo['bonus']
                cursor.execute('UPDATE users SET balance = balance + ? WHERE id = ?', (bonus, self._current_user['id']))
                cursor.execute('INSERT INTO transactions (user_id, amount, type, date) VALUES (?, ?, ?, ?)',
                               (self._current_user['id'], bonus, 'promo', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
                cursor.execute('UPDATE promocodes SET is_active = 0 WHERE code = ?', (code.upper(),))
                conn.commit()

                cursor.execute('SELECT balance FROM users WHERE id = ?', (self._current_user['id'],))
                new_balance = cursor.fetchone()['balance']
                self._current_user['balance'] = new_balance
                self._save_token(self._token, self._current_user)

                conn.close()
                self._safe_callback(callback, True, {'bonus': bonus, 'message': 'Промокод активирован'})
            else:
                conn.close()
                self._safe_callback(callback, False, 'Неверный или уже использованный промокод')

        Thread(target=_request, daemon=True).start()

    def get_user_profile(self, callback):
        def _request():
            if self._current_user:
                conn = get_db()
                cursor = conn.cursor()
                cursor.execute('SELECT id, name, email, phone, balance, park_number, role FROM users WHERE id = ?',
                               (self._current_user['id'],))
                user = cursor.fetchone()
                conn.close()
                if user:
                    self._safe_callback(callback, True, dict(user))
                else:
                    self._safe_callback(callback, False, 'Пользователь не найден')
            else:
                self._safe_callback(callback, False, 'Пользователь не авторизован')

        Thread(target=_request, daemon=True).start()

    # ========== АДМИНИСТРАТОР ==========
    def get_all_users(self, callback):
        def _request():
            if not self.is_admin():
                self._safe_callback(callback, False, 'Доступ запрещен')
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                'SELECT id, name, email, phone, role, balance, park_number, created_at FROM users ORDER BY id')
            users = cursor.fetchall()
            conn.close()

            result = [dict(user) for user in users]
            self._safe_callback(callback, True, {'users': result})

        Thread(target=_request, daemon=True).start()

    def update_user_role(self, user_id, new_role, callback):
        def _request():
            if not self.is_admin():
                self._safe_callback(callback, False, 'Доступ запрещен')
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('UPDATE users SET role = ? WHERE id = ?', (new_role, user_id))
            conn.commit()
            conn.close()

            self._safe_callback(callback, True, {'message': 'Роль изменена'})

        Thread(target=_request, daemon=True).start()

    def delete_user(self, user_id, callback):
        def _request():
            if not self.is_admin():
                self._safe_callback(callback, False, 'Доступ запрещен')
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
            conn.commit()
            conn.close()

            self._safe_callback(callback, True, {'message': 'Пользователь удален'})

        Thread(target=_request, daemon=True).start()

    # ========== УПРАВЛЕНИЕ СТАНЦИЯМИ ==========
    def update_station_status(self, station_id, status, callback):
        def _request():
            if not (self.is_admin() or self.is_manager()):
                self._safe_callback(callback, False, 'Доступ запрещен')
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('UPDATE stations SET status = ? WHERE id = ?', (status, station_id))
            conn.commit()
            conn.close()

            self._safe_callback(callback, True, {'message': 'Статус станции обновлен'})

        Thread(target=_request, daemon=True).start()

    def add_station(self, station_data, callback):
        def _request():
            if not self.is_admin():
                self._safe_callback(callback, False, 'Доступ запрещен')
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''INSERT INTO stations (name, address, distance, time_minutes, status, price, 
                              ccs_available, ccs_total, chademo_available, chademo_total, type2_available, type2_total, lat, lng) 
                              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', station_data)
            conn.commit()
            conn.close()

            self._safe_callback(callback, True, {'message': 'Станция добавлена'})

        Thread(target=_request, daemon=True).start()

    # ========== УПРАВЛЕНИЕ ТАРИФАМИ ==========
    def get_tariffs(self, callback):
        """Получение списка тарифов"""

        def _request():
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM tariffs WHERE is_active = 1')
            tariffs = cursor.fetchall()
            conn.close()
            self._safe_callback(callback, True, {'tariffs': [dict(t) for t in tariffs]})

        Thread(target=_request, daemon=True).start()

    def update_tariff(self, tariff_id, price, callback):
        """Обновление тарифа (только админ)"""

        def _request():
            if not self.is_admin():
                self._safe_callback(callback, False, 'Доступ запрещен')
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('UPDATE tariffs SET price = ? WHERE id = ?', (price, tariff_id))
            conn.commit()
            conn.close()

            self._safe_callback(callback, True, {'message': 'Тариф обновлен'})

        Thread(target=_request, daemon=True).start()

    # ========== ПОДДЕРЖКА ==========
    def send_support_message(self, message, callback):
        """Отправка сообщения в поддержку"""

        def _request():
            if not self._current_user:
                self._safe_callback(callback, False, 'Пользователь не авторизован')
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''INSERT INTO support_messages (user_id, message, status, created_at) 
                              VALUES (?, ?, ?, ?)''',
                           (self._current_user['id'], message, 'pending', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            conn.commit()
            conn.close()

            self._safe_callback(callback, True, {'message': 'Сообщение отправлено'})

        Thread(target=_request, daemon=True).start()

    def get_support_messages(self, callback):
        """Получение сообщений поддержки"""

        def _request():
            if not self._current_user:
                self._safe_callback(callback, False, 'Пользователь не авторизован')
                return

            conn = get_db()
            cursor = conn.cursor()

            if self.is_admin() or self.is_manager():
                cursor.execute('''SELECT sm.*, u.name as user_name, u.email as user_email 
                                  FROM support_messages sm 
                                  LEFT JOIN users u ON sm.user_id = u.id 
                                  ORDER BY sm.created_at DESC''')
            else:
                cursor.execute('SELECT * FROM support_messages WHERE user_id = ? ORDER BY created_at DESC',
                               (self._current_user['id'],))

            messages = cursor.fetchall()
            conn.close()

            self._safe_callback(callback, True, {'messages': [dict(m) for m in messages]})

        Thread(target=_request, daemon=True).start()

    def reply_to_support(self, message_id, reply, callback):
        """Ответ на сообщение поддержки"""

        def _request():
            if not (self.is_admin() or self.is_manager()):
                self._safe_callback(callback, False, 'Доступ запрещен')
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''UPDATE support_messages 
                              SET reply = ?, status = 'replied', replied_at = ? 
                              WHERE id = ?''',
                           (reply, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), message_id))
            conn.commit()
            conn.close()

            self._safe_callback(callback, True, {'message': 'Ответ отправлен'})

        Thread(target=_request, daemon=True).start()

    # ========== АНАЛИТИКА ==========
    def get_analytics(self, callback):
        def _request():
            if not (self.is_admin() or self.is_manager()):
                self._safe_callback(callback, False, 'Доступ запрещен')
                return

            conn = get_db()
            cursor = conn.cursor()

            cursor.execute('SELECT SUM(cost) as total_revenue FROM sessions')
            total_revenue = cursor.fetchone()['total_revenue'] or 0

            cursor.execute('SELECT COUNT(*) as total_sessions FROM sessions')
            total_sessions = cursor.fetchone()['total_sessions'] or 0

            cursor.execute('SELECT COUNT(*) as total_users FROM users')
            total_users = cursor.fetchone()['total_users'] or 0

            cursor.execute('SELECT COUNT(*) as active_stations FROM stations WHERE status = "active"')
            active_stations = cursor.fetchone()['active_stations'] or 0

            conn.close()

            self._safe_callback(callback, True, {
                'total_revenue': total_revenue,
                'total_sessions': total_sessions,
                'total_users': total_users,
                'active_stations': active_stations
            })

        Thread(target=_request, daemon=True).start()

    @mainthread
    def _safe_callback(self, callback, success, data):
        if callback:
            callback(success, data)


api_client = APIClient()