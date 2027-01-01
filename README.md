# Shelf

Shelf is a small command-line reading list for the Agentic Engineering 101 labs. You can add a book, start reading it, finish it and list your books. Keep your copy for later labs.

## Check your copy

From the root of your copy, use Python 3.10 or newer:

```sh
python3 -m shelf --help
python3 -m unittest
```

Shelf lists its commands and the tests end in `OK`. Return to your Lab 00 guide to give your agent its first task. The tests use temporary data. From the root of your copy, your books stay in `books.json` between labs. Git ignores this file. To try something on a separate library, set `SHELF_PATH` explicitly.

## Run Shelf from any folder on Windows (optional)

With `uv` installed, run these commands from the root of your copy:

```powershell
uv tool install --editable .
shelf --help
```

Once the tool directory shown by `uv tool dir --bin` is on your `PATH`, you can run `shelf` from any folder on your Windows account. The editable install picks up changes to your Python code without reinstalling.

Shelf uses `books.json` when run from the root of your copy and `$HOME\.shelf.json` elsewhere. It follows a symlink when reading but replaces the link itself on save, so set `SHELF_PATH` in each shell to the absolute path of the same real file, not the link.

## En español

Shelf es la lista de lectura que usarás en los laboratorios de Agentic Engineering 101. Desde la raíz de tu copia, ejecuta los dos comandos anteriores con Python 3.10 o posterior. Cuando aparezcan los comandos de Shelf y los tests terminen en `OK`, vuelve a la guía del lab 00 para pedirle al agente el primer cambio. Conserva tu repositorio para las siguientes prácticas. Desde la raíz de tu copia, los libros se guardan en `books.json`, que Git ignora.

## Source

The starter code and tests come from the [Shelf practice project](https://github.com/theam/agentic-engineering-101/tree/ba04dd695ebc32a7deb81562e24ac0b9d0685587/practice/shelf). See [LICENSE](LICENSE).
