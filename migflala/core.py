import sqlite3
import os
import importlib.util
from .schema import Schema

class Migflala:
    def __init__(self, app=None):
        self.db_path = 'database.sqlite' # По умолчанию
        self.migrations_dir = 'migrations'
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        """Интеграция с Flask"""
        self.db_path = app.config.get('MIGFLALA_DB_PATH', self.db_path)
        self.migrations_dir = app.config.get('MIGFLALA_DIR', self.migrations_dir)
        
        # Создаем папку для миграций, если её нет
        if not os.path.exists(self.migrations_dir):
            os.makedirs(self.migrations_dir)
            
        self._ensure_migrations_table()

    def _get_db(self):
        return sqlite3.connect(self.db_path)

    def _ensure_migrations_table(self):
        """Создает таблицу для отслеживания миграций (как в Laravel)"""
        with self._get_db() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS migrations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    migration VARCHAR(255) NOT NULL,
                    batch INTEGER NOT NULL
                )
            ''')

    def make_migration(self, name):
        import time
        import re # Добавляем регулярные выражения
        
        # Пытаемся вытащить имя таблицы из названия миграции (create_products_table -> products)
        match = re.match(r"create_(.+)_table", name)
        table_name_guess = match.group(1) if match else "table_name"
        
        filename = f"{int(time.time())}_{name}.py"
        filepath = os.path.join(self.migrations_dir, filename)
        
        # Подставляем угаданное имя в шаблон!
        template = f"""# Миграция: {name}

def up(schema):
    with schema.create('{table_name_guess}') as table:
        table.id()
        # table.string('name')
        table.timestamps()

def down(schema):
    schema.drop_if_exists('{table_name_guess}')
"""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(template)
        print(f"Создана миграция: {filename}")

    def _get_applied_migrations(self):
        """Возвращает список уже примененных миграций из БД."""
        with self._get_db() as conn:
            cursor = conn.execute('SELECT migration FROM migrations')
            return [row[0] for row in cursor.fetchall()]

    def _get_next_batch(self):
        """Определяет номер следующей партии (batch) миграций."""
        with self._get_db() as conn:
            cursor = conn.execute('SELECT MAX(batch) FROM migrations')
            result = cursor.fetchone()[0]
            return (result or 0) + 1

    def migrate(self):
        """Накатывает все новые миграции."""
        self._ensure_migrations_table()
        applied = self._get_applied_migrations()
        
        # Получаем все .py файлы из папки миграций и сортируем их по времени (по имени)
        all_files = sorted([f for f in os.listdir(self.migrations_dir) if f.endswith('.py')])
        
        # Оставляем только те, которых еще нет в таблице migrations
        pending = [f for f in all_files if f not in applied]
        
        if not pending:
            print("Нет новых миграций для применения.")
            return

        batch = self._get_next_batch()
        
        with self._get_db() as conn:
            for filename in pending:
                filepath = os.path.join(self.migrations_dir, filename)
                
                # Динамически загружаем модуль (файл миграции)
                spec = importlib.util.spec_from_file_location("migration_module", filepath)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                
                print(f"Применение миграции: {filename}...")
                try:
                    # Вызываем функцию up() из файла миграции
                    schema_instance = Schema(conn)
                    mod.up(schema_instance)
                    # Записываем в базу, что миграция выполнена
                    conn.execute('INSERT INTO migrations (migration, batch) VALUES (?, ?)', (filename, batch))
                    print(f"Миграция {filename} успешно применена!")
                except Exception as e:
                    print(f"Ошибка при применении {filename}: {e}")
                    conn.rollback() # Откатываем транзакцию в случае ошибки
                    return 
                    
        print(f"Успешно применено {len(pending)} миграций (Batch: {batch}).")

    def _get_last_batch(self):
        """Определяет номер последней примененной партии."""
        with self._get_db() as conn:
            cursor = conn.execute('SELECT MAX(batch) FROM migrations')
            result = cursor.fetchone()[0]
            return result

    def _get_migrations_by_batch(self, batch):
        """Возвращает список миграций для конкретной партии в обратном порядке."""
        with self._get_db() as conn:
            cursor = conn.execute(
                'SELECT migration FROM migrations WHERE batch = ? ORDER BY id DESC', 
                (batch,)
            )
            return [row[0] for row in cursor.fetchall()]

    def rollback(self):
        """Отменяет последнюю партию (batch) миграций."""
        self._ensure_migrations_table()
        last_batch = self._get_last_batch()

        if not last_batch:
            print("Нет миграций для отката.")
            return

        migrations = self._get_migrations_by_batch(last_batch)

        with self._get_db() as conn:
            for filename in migrations:
                filepath = os.path.join(self.migrations_dir, filename)

                # Если кто-то случайно удалил файл миграции, предупреждаем
                if not os.path.exists(filepath):
                    print(f"Внимание: файл {filename} не найден! Пропускаем.")
                    continue

                # Динамически загружаем файл
                spec = importlib.util.spec_from_file_location("migration_module", filepath)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)

                print(f"Откат миграции: {filename}...")
                try:
                    schema_instance = Schema(conn)
                    # Вызываем метод down()
                    mod.down(schema_instance)
                    
                    # Удаляем запись о миграции из таблицы
                    conn.execute('DELETE FROM migrations WHERE migration = ?', (filename,))
                    print(f"Миграция {filename} успешно отменена!")
                except Exception as e:
                    print(f"Ошибка при откате {filename}: {e}")
                    conn.rollback()
                    return

        print(f"Откат завершен (Batch: {last_batch}).")



