# Changelog

This file records changes to this package as users see them. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). The Japanese version is [CHANGELOG.md](CHANGELOG.md).

## [0.2.0]

### Output changes

The same models now produce different output than in 0.1.0. If you keep the generated Markdown in a repository, regenerating it will show a diff.

- `ManyToManyField` is no longer listed as an entity attribute in the ER diagram or as a row in the data dictionary, because the table has no such column. Many-to-many relationships are still drawn as relationship lines (`Book }o--o{ Author : "authors"`). As a result, the `help_text` of a `ManyToManyField` no longer appears in the output.
- When models in different apps share a class name, their entity names become `applabel_ModelName` (e.g. `shop_Item`). Previously the two models were merged into one entity. Models whose names do not collide keep the plain class name. Both ends of relationships and the data dictionary headings use the same names.
- In ER diagram attribute lines, attributes without a key now have a single space (`varchar name  "Tag name"` becomes `varchar name "Tag name"`).
- The data dictionary now shows docstrings that start with the model name, such as `Author model`, as descriptions. Docstrings that Django generates automatically, in the form `Author(id, name, ...)`, are still left out.

### Fixed

- A `"`, `|` or line break in `help_text` broke the ER diagram and the data dictionary table. In the ER diagram, `"` becomes `'` and line breaks become spaces. In the data dictionary, `|` becomes `\|` and line breaks become `<br>`.
- Passing an app label that does not exist to `-a` now stops with an error that names the label, and no file is written. Previously the app was skipped silently, and an existing file was overwritten with incomplete output. Empty items such as the trailing one in `-a data,` are ignored.
- The help text of `-j` now matches what it does. With `-j`, each warning printed to the console is in Japanese even without `-w`. With `-w`, the warnings in the Markdown are in Japanese too. The console header (`Found N deprecation warning(s):`) stays in English.

### Other

- The sdist published to PyPI now contains only the package, the READMEs, LICENSE, `pyproject.toml`, and the files the build tool adds itself (`PKG-INFO`, `.gitignore`). The sample apps, tests and documents used for development are left out. The wheel contents are unchanged.

## [0.1.0]

Initial release.
