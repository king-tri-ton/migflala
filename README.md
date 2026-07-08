#### 1. Установка

```bash
pip install migflala

```

#### 2. Интеграция в Flask (файл `app.py`)

```python
from flask import Flask
import migflala

app = Flask(__name__)

# Настройки (необязательно)
app.config['MIGFLALA_DB_PATH'] = 'my_app.db'
app.config['MIGFLALA_DIR'] = 'database/migrations'

# Инициализация
migflala.init_app(app)

if __name__ == '__main__':
    app.run()

```

#### 3. Использование в терминале

Теперь, благодаря интеграции с Flask CLI, можно использовать команды (не забудь установить `export FLASK_APP=app.py`):

* **Создать новую миграцию:**
```bash
flask migflala make create_users_table

```


*(Это создаст файл вида `1690000000_create_users_table.py`)*
