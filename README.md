# Régie de l'Essence Québec

[![GitHub release](https://img.shields.io/github/v/release/bennydiamond/regie_essence_ha.svg?style=for-the-badge)](https://github.com/bennydiamond/regie_essence_ha/releases)

A custom integration for Home Assistant that tracks real-time gas prices and station availability in Quebec. It fetches live data directly from the official [Régie de l'essence du Québec](https://regieessencequebec.ca/) "geojson" dataset.

## Features

* **Visual Map Configuration:** Set up your tracking zones easily using Home Assistant's native interactive map selector to define your search radius.
* **Real-Time Prices:** Creates sensors for different fuel types (Regular, Supreme, Diesel, Bio-Diesel) in ¢/L.
* **Station Status:** Includes binary sensors that track whether a station or a specific pump is currently in operation.
* **Dynamic Brand Icons:** Automatically displays the correct logo for major Quebec gas station brands (Esso, Shell, Harnois, Sonic, Petro-T, etc.) right on your dashboard entities.
* **Google Maps Integration:** One-click "Visit" button in the Device Info panel that opens the exact station in Google Maps.

## Installation

1. Download the latest release `.zip` from the Releases page.
2. Extract the contents into your `config/custom_components/regie_de_l_energie_du_quebec` directory.
3. Restart Home Assistant.

## Configuration

Configuration is done entirely via the Home Assistant UI:

1. Go to **Settings** > **Devices & Services**.
2. Click **+ Add Integration** and search for **Régie de l'Essence Québec**.
3. A visual map will appear. Drop the pin on your desired location and adjust the radius slider to define your search zone.
4. Select the fuel types you want to track.
5. Click **Submit**.

You can set up multiple instances of this integration if you want to track different zones (e.g., "Home", "Work", "Cottage").

## Entities Created

For every station found within your defined radius, a device is created containing:

* **Price Sensors (`sensor`):** Reports the price of the selected fuels in `¢/L`.
* **Station Status (`binary_sensor`):** Reports if the station is "In Operation".
* **Pump Availability (`binary_sensor`):** Reports if the specific fuel type is currently available at that station.

## Supported Brands (Local Icons)
This integration uses local fuzzy-matching to display icons for the following brands:
* Bélisle, Canadian Tire, Costco, Couche-Tard, Crevier, Eko, Esso, Harnois, Irving, Mobil, Petro-Canada, Petroplus, Pétro-T, Shell, Sonic, Ultramar.
*(Independent stations will default to a standard gas pump icon).*

Please report any mismatch or feel free to submit icons for missing stations.

## Troubleshooting & Logs
If you encounter issues, you can enable debug logging by adding the following to your `configuration.yaml`:

```yaml
logger:
  default: info
  logs:
    custom_components.regie_de_l_energie_du_quebec: debug
```

## Notice
AI was used to help in development of the integration. Final review was and will always be made by a human.
