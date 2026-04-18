import sqlite3

class Field:
    def __init__(self, name):
        self.name = name

class IntegerField(Field):
    pass

class StringField(Field):
    pass

class MetaModel(type):
    def __new__(cls, name, bases, attrs):
        fields = {}
        for k, v in attrs.items():
            if isinstance(v, Field):
                fields[k] = v
        attrs["_fields"] = fields
        return super().__new__(cls, name, bases, attrs)

class Model(metaclass=MetaModel):
    db = sqlite3.connect("db.sqlite")

    @classmethod
    def create_table(cls):
        columns = []
        for name, field in cls._fields.items():
            if isinstance(field, IntegerField):
                columns.append(f"{name} INTEGER")
            else:
                columns.append(f"{name} TEXT")
        sql = f"CREATE TABLE IF NOT EXISTS {cls.__name__} ({', '.join(columns)})"
        cls.db.execute(sql)

    def save(self):
        keys = []
        values = []
        for field in self._fields:
            keys.append(field)
            values.append(getattr(self, field))
        placeholders = ",".join("?" for _ in keys)
        sql = f"INSERT INTO {self.__class__.__name__} ({','.join(keys)}) VALUES ({placeholders})"
        self.db.execute(sql, values)
        self.db.commit()

    @classmethod
    def all(cls):
        cursor = cls.db.execute(f"SELECT * FROM {cls.__name__}")
        return cursor.fetchall()

class User(Model):
    id = IntegerField("id")
    name = StringField("name")

User.create_table()

u = User()
u.id = 1
u.name = "Ali"
u.save()

print(User.all())
