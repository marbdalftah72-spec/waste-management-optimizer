# Architecture

The package is layered; lower layers never import higher ones.

| Layer | Modules | Responsibility |
|---|---|---|
| Foundations | `exceptions`, `utils`, `config`, `models`, `validation` | Types, maths, settings, input checks |
| Registries | `bins`, `fleet`, `seed` | In-memory collections and demo data |
| Engines | `routing`, `optimization`, `scheduling`, `forecasting`, `emissions` | Algorithms |
| Outputs | `analytics`, `reporting`, `persistence` | Statistics, rendering, JSON state |
| Interfaces | `api`, `cli`, `__main__` | Facade and command line |

Data flows one way: registries hold models, engines read models and produce
routes/schedules/forecasts, outputs summarise, interfaces orchestrate.
Everything is standard library only, so the project runs anywhere Python
3.10+ runs, with no installation step beyond setting `PYTHONPATH=src`.
