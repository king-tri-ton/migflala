# migflala 🚀

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg?style=flat-square)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/framework-Flask--2.0%2B-lightgrey.svg?style=flat-square)](https://flask.palletsprojects.com/)
[![Inspired By](https://img.shields.io/badge/inspired%20by-Laravel--Migration-orange.svg?style=flat-square)](https://laravel.com/docs/migrations)
[![License](https://img.shields.io/badge/license-MIT-green.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**migflala** (Migration for Flask Like Laravel) — это легковесная и интуитивно понятная система миграций для **Flask** и **SQLite**, вдохновленная элегантным архитектурным стилем фреймворка Laravel. 

Вместо написания сырого (raw) SQL-кода, вы описываете структуру таблиц через удобный конструктор схем (**Schema Builder**) с поддержкой концепции партий (Batches) для безопасного отката изменений.

---

## ✨ Особенности

* 🛠 **Schema Builder (Конструктор схем):** Создание и удаление таблиц с помощью объектно-ориентированного синтаксиса (как в Laravel).
* 📦 **Интеграция с Flask CLI:** Управление миграциями напрямую через стандартный терминал Flask.
* 🧠 **Умная генерация:** Автоматическое определение имени таблицы на основе названия миграции (`create_users_table` -> `users`).
* 🔄 **Контроль партий (Batches):** Откатывайте только те изменения, которые были внесены в рамках последней операции.

---

## 📦 Установка

Для локальной разработки (в папке проекта `migflala_project`):

```bash
pip install -e .
```

---

## 🔌 Интеграция во Flask

Добавьте инициализацию пакета в ваш файл `app.py`:

```python
from flask import Flask
import migflala

app = Flask(__name__)

# Конфигурация (необязательно, указаны значения по умолчанию)
app.config['MIGFLALA_DB_PATH'] = 'database.sqlite'      # Путь к файлу БД SQLite
app.config['MIGFLALA_DIR'] = 'migrations'                # Папка для хранения миграций

# Инициализация migflala
migflala.init_app(app)

if __name__ == '__main__':
    app.run()

```

---

## ⌨️ Использование в терминале

> **Важно:** Перед запуском команд обязательно укажите Flask, где находится ваше приложение:
> * **Windows (CMD):** `set FLASK_APP=app.py`
> * **PowerShell:** `$env:FLASK_APP="app.py"`
> * **Linux/macOS:** `export FLASK_APP=app.py`
> 
> 
> Если команда `flask` недоступна из-за путей `PATH` в Windows, используйте префикс `python -m flask`.

### 1. Создание новой миграции

```bash
python -m flask migflala make create_products_table
```

Система сгенерирует файл вида `1783605341_create_products_table.py` в папке миграций и автоматически подставит имя таблицы `products`.

### 2. Структура файла миграции

Внутри сгенерированного файла вы можете использовать встроенные методы для описания колонок:

```python
# Миграция: create_products_table

def up(schema):
    with schema.create('products') as table:
        table.id()                          # ID INTEGER PRIMARY KEY AUTOINCREMENT
        table.string('name', length=255)    # VARCHAR(255) NOT NULL
        table.string('price')               # VARCHAR(255) NOT NULL
        table.integer('count')              # INTEGER NOT NULL
        table.timestamps()                  # created_at и updated_at DATETIME

def down(schema):
    schema.drop_if_exists('products')       # Удаление таблицы при откате

```

### Доступные типы полей в Blueprint:

* `table.id()` — автоинкрементный первичный ключ.
* `table.string(name, length=255, nullable=False)` — строковое поле.
* `table.integer(name, nullable=False)` — целочисленное поле.
* `table.timestamps()` — добавляет поля `created_at` и `updated_at` с текущим временем по умолчанию.

### 3. Применение миграций (Вперед)

```bash
python -m flask migflala migrate
```

Ищет все новые файлы миграций, выполняет их метод `up()` и записывает операцию под новым номером партии (**Batch**).

### 4. Откат изменений (Назад)

```bash
python -m flask migflala rollback
```

Находит **последнюю партию** примененных миграций, поочередно вызывает метод `down()` для каждого файла в обратном порядке и удаляет таблицы.

---

## Контакты

По вопросам и предложениям:

* Telegram: [@king_tri_ton](https://t.me/king_tri_ton)
* Email: [mdolmatov99@gmail.com]()
* или создавайте issues

---

## 🌟 Поддержите проект

Если проект вам понравился:

* ⭐ Поставьте звезду
* 📢 Поделитесь с друзьями
* 💬 Напишите отзыв в Telegram

---

by **King Triton**