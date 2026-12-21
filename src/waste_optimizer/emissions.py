"""Emissions accounting and diversion savings."""
from .models import WasteType
from .utils import round2

# kg CO2e avoided per kg diverted from landfill (illustrative factors).
DIVERSION_FACTORS = {
    WasteType.RECYCLABLE: 1.10,
    WasteType.ORGANIC: 0.55,
    WasteType.GLASS: 0.30,
    WasteType.ELECTRONIC: 2.40,
    WasteType.HAZARDOUS: 0.80,
    WasteType.GENERAL: 0.0,
}


def route_co2_kg(route, vehicle):
    return round2(route.distance_km * vehicle.co2_kg_per_km)


def fleet_co2_kg(routes, vehicles_by_id):
    total = 0.0
    for route in routes:
        vehicle = vehicles_by_id.get(route.vehicle_id)
        factor = vehicle.co2_kg_per_km if vehicle else 0.85
        total += route.distance_km * factor
    return round2(total)


def fuel_litres(route, vehicle):
    return round2(route.distance_km * vehicle.fuel_litres_per_100km / 100.0)


def diversion_savings_kg(collected_by_type):
    """collected_by_type: mapping WasteType-or-str -> kg."""
    total = 0.0
    for waste_type, kg in collected_by_type.items():
        key = WasteType(waste_type)
        total += kg * DIVERSION_FACTORS[key]
    return round2(total)


def co2_per_tonne(co2_kg, load_kg):
    if load_kg <= 0:
        return 0.0
    return round2(co2_kg / (load_kg / 1000.0))


def net_emissions_kg(routes, vehicles_by_id, collected_by_type):
    return round2(fleet_co2_kg(routes, vehicles_by_id) - diversion_savings_kg(collected_by_type))
