# Algorithms

- **Distances** — haversine great-circle kilometres between coordinates.
- **Route construction** — nearest-neighbour ordering from the depot, then a
  greedy capacity/max-stops split so every route fits its vehicle.
- **Route improvement** — 2-opt segment reversal until no pass shortens the
  depot-to-depot tour (bounded passes, always terminates).
- **Load packing** — first-fit-decreasing for bin packing; greedy
  heaviest-first assignment to the vehicle with most remaining capacity.
- **Load balance score** — `1 - stddev/mean` of route loads, clamped to
  `[0, 1]`; 1.0 is perfectly balanced.
- **Overflow risk** — `0.7 * fill_ratio + 0.3 * urgency`, where urgency rises
  as days-until-full falls below a week.
- **Forecasting** — moving average, ordinary-least-squares linear trend,
  exponential smoothing, and seasonal indices (weekly period) multiplied
  onto the trend.
- **Emissions** — route distance times per-vehicle CO2 factor, minus
  diversion savings per waste type diverted from landfill.
