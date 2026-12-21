# CLI reference

```bash
PYTHONPATH=src python3 -m waste_optimizer demo [--bins N] [--vehicles N]
PYTHONPATH=src python3 -m waste_optimizer optimize [--only-due]
PYTHONPATH=src python3 -m waste_optimizer report [--format text|markdown|json|csv]
PYTHONPATH=src python3 -m waste_optimizer forecast [--days N] [--method seasonal]
PYTHONPATH=src python3 -m waste_optimizer schedule
PYTHONPATH=src python3 -m waste_optimizer validate   # exit 1 when invalid
```

All subcommands seed deterministic demo data, so output is reproducible.
`optimize`, `forecast`, `schedule` and `validate` print JSON for piping into
other tools; `demo` and `report` print human-readable text by default.
