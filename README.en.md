# django-er-mermaid

[日本語](README.md) | **English**

Generate Mermaid ER diagrams and data dictionaries from Django models.

## Features

- **Mermaid ER Diagram**: Generate ER diagrams in Mermaid syntax with `help_text` annotations
- **Data Dictionary**: Generate a field table for each model, with type, primary key (PK), foreign key (FK), nullability, uniqueness, and description
- **Deprecation Warnings**: Detect two deprecated patterns, `ForeignKey(unique=True)` and `unique_together`
- **Flexible Output**: Write to file or stdout

> Column types are resolved through the active database connection, so they depend on your database backend (the example below uses PostgreSQL types).

## Installation

```bash
pip install django-er-mermaid
```

Add `django_er_mermaid` to your `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    'django_er_mermaid',
    # ... your other apps
]
```

## Usage

### Basic Usage

```bash
# Generate ER diagram to docs/er-diagram.md (default)
python manage.py generate_er

# Specify output file
python manage.py generate_er -o output.md

# Print to stdout
python manage.py generate_er --to-stdout
```

### Target Specific Apps

```bash
# Single app
python manage.py generate_er -a myapp

# Multiple apps
python manage.py generate_er -a app1,app2,app3
```

If `-a` is omitted, all apps are scanned except Django's built-in apps (`admin`, `auth`, `contenttypes`, `sessions`, `messages`, `staticfiles`) and this package itself.

Pass app labels (such as `auth`), not module names (such as `django.contrib.auth`), to `-a`. If any label does not exist, the command stops with an error that names the unknown labels, and no file is written.

### Deprecation Warnings

```bash
# Include warnings in markdown output
python manage.py generate_er -w

# Include warnings in Japanese
python manage.py generate_er -w -j
```

Detects the following deprecated patterns:

- `ForeignKey(unique=True)` → Use `OneToOneField` instead
- `unique_together` → Use `UniqueConstraint` instead

Warnings are always printed to the console. With `-w`, a warning table is also added at the top of the generated markdown.

### Models with the Same Name

When models in different apps share a class name, only those models get the entity name `applabel_ModelName` (e.g. `catalog_Tag`). The same name is used at both ends of relationships and in data dictionary headings. Name collisions are checked across the output models and the models their relations point to, including models outside the target apps. Models without a collision keep their plain model name.

## Output Example

### ER Diagram (Mermaid)

```mermaid
erDiagram
    User {
        bigint id PK
        varchar username "Username for login"
        varchar email "Email address"
    }
    Profile {
        bigint id PK
        bigint user_id FK
        text bio "User biography"
    }
    Profile ||--|| User : "user"
```

### Data Dictionary

#### User

| Field | Type | PK | FK | Null | Unique | Description |
|-------|------|----|----|------|--------|-------------|
| id | bigint | ✓ |  |  |  |  |
| username | varchar |  |  |  | ✓ | Username for login |
| email | varchar |  |  |  |  | Email address |

Headings and table column names in the ER diagram and data dictionary (Field, Type, etc.) stay in English even with `-j`.

## Options

| Option | Short | Description |
|--------|-------|-------------|
| `--apps` | `-a` | Target apps (comma-separated). Default: all apps except Django's built-in apps and this package |
| `--output` | `-o` | Output file path. Default: `docs/er-diagram.md` |
| `--to-stdout` |  | Print to stdout instead of file |
| `--include-warnings` | `-w` | Include deprecation warnings in markdown |
| `--japanese` | `-j` | Output warnings in Japanese (console output, and the markdown when combined with `-w`) |

## Documentation

- [Design document](docs/architecture.md) (Japanese)
- [Architecture Decision Records](docs/adr/README.md) (Japanese)
- [Development guide](docs/development.md) (Japanese)

## Requirements

- Python >= 3.13
- Django >= 5.0

## License

MIT License - see [LICENSE](LICENSE) for details.

## Credits

This project was inspired by [django-erd-generator](https://pypi.org/project/django-erd-generator/) by Andryo Marzuki.
