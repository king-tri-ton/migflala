

class TableBlueprint:
    def __init__(self, table_name, connection):
        self.table_name = table_name
        self.connection = connection
        self.columns = []

    def __enter__(self):
        """Эта магия срабатывает при открытии блока 'with'"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """А эта магия срабатывает при закрытии блока 'with'. 
        Здесь мы собираем весь SQL и выполняем его."""
        if exc_type is None: # Если внутри with не было ошибок
            columns_sql = ",\n    ".join(self.columns)
            sql = f"CREATE TABLE {self.table_name} (\n    {columns_sql}\n);"
            self.connection.execute(sql)

    # --- Методы как в Laravel ---

    def id(self):
        self.columns.append("id INTEGER PRIMARY KEY AUTOINCREMENT")

    def string(self, name, length=255, nullable=False):
        null_constraint = "" if nullable else " NOT NULL"
        self.columns.append(f"{name} VARCHAR({length}){null_constraint}")

    def integer(self, name, nullable=False):
        null_constraint = "" if nullable else " NOT NULL"
        self.columns.append(f"{name} INTEGER{null_constraint}")

    def timestamps(self):
        self.columns.append("created_at DATETIME DEFAULT CURRENT_TIMESTAMP")
        self.columns.append("updated_at DATETIME DEFAULT CURRENT_TIMESTAMP")


class Schema:
    def __init__(self, connection):
        self.connection = connection

    def create(self, table_name):
        """Возвращает чертеж (Blueprint) таблицы"""
        return TableBlueprint(table_name, self.connection)

    def drop_if_exists(self, table_name):
        self.connection.execute(f"DROP TABLE IF EXISTS {table_name};")

