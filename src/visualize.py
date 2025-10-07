import xarray as xr

import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import numpy as np

projection = ccrs.Mercator()

def visualize(data: xr.Dataset) -> None:
  # 4-panel plot
  # TL: map showing temperature
  # TR: map showing dew point
  # BL: map showing wind speed
  # BR: graph showing all 3 plus apparent temp for the center point

  fig = plt.figure(figsize=(12, 12))

  ax_tl = fig.add_subplot(2, 2, 1, projection=projection)
  ax_tr = fig.add_subplot(2, 2, 2, projection=projection)
  ax_bl = fig.add_subplot(2, 2, 3, projection=projection)
  ax_br = fig.add_subplot(2, 2, 4)

  lat_min, lat_max = 40, 45.5
  lon_min, lon_max = -80, -71

  def setup_map(ax, title):
    water_alpha = 0.5
    ax.set_extent([lon_min, lon_max, lat_min, lat_max])
    ax.add_feature(cfeature.STATES, edgecolor='grey')
    ax.add_feature(cfeature.COASTLINE, linewidth=1)
    ax.add_feature(cfeature.BORDERS, linewidth=0.5, linestyle=":")
    ax.add_feature(cfeature.LAKES, alpha=water_alpha)
    ax.add_feature(cfeature.RIVERS, alpha=water_alpha)
    ax.add_feature(cfeature.OCEAN, alpha=water_alpha)
    ax.set_title(title, fontsize=12)
  
  # Maps should be of the average value over time
  map_data = data.mean(dim="date")
  lats = map_data['latitude']
  lons = map_data['longitude']

  setup_map(ax_tl, "Temperature")
  ax_tl.tricontourf(lons, lats, map_data['temperature_2m'].values, transform=ccrs.PlateCarree(), cmap="coolwarm")

  setup_map(ax_tr, "Dew Point")
  ax_tr.tricontourf(lons, lats, map_data['dew_point_2m'].values, transform=ccrs.PlateCarree(), cmap="BrBG")

  setup_map(ax_bl, "Wind Speed")
  ax_bl.tricontourf(lons, lats, map_data['wind_speed_10m'].values, transform=ccrs.PlateCarree(), cmap="Blues")


  # Graph should be time series data for the center point
  graph_data = data.isel(point=data.sizes['point'] // 2)

  x = graph_data['date']
  ax_br.plot(x, graph_data['temperature_2m'], label='Temperature', color="#ff0000")
  ax_br.plot(x, graph_data['dew_point_2m'], label='Dew Point', color="#007700")
  ax_br.plot(x, graph_data['apparent_temperature'], label='Apparent Temperature', color="#ff7700")
  ax_br2 = ax_br.twinx()
  ax_br2.plot(x, graph_data['wind_speed_10m'], label='Wind Speed', color="#9999ff")
  ax_br.set_title(f"Time series at {round(graph_data['latitude'].values[()], 3)}, {round(graph_data['longitude'].values[()], 3)}")
  ax_br.legend()
  ax_br2.legend()

  fig.tight_layout()
  output_path = "test.png"
  fig.savefig(output_path, dpi=200)
  print(f"Saved to {output_path}")