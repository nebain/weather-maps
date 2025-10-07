
import sys
import openmeteo_requests
import numpy as np
import pandas as pd
import xarray as xr
import requests_cache
from retry_requests import retry

class OpenMeteoRequster:
  def __init__(self):
    # Cache and retries
    # see https://requests-cache.readthedocs.io/en/stable/user_guide/expiration.html for expiration options
    cache_session = requests_cache.CachedSession('.cache', expire_after=requests_cache.NEVER_EXPIRE)
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)

    # Feed the cache/retry-enabled session into the openmeteo_requests client constructor
    self.openmeteo = openmeteo_requests.Client(session=retry_session)

  def fetch(self) -> xr.Dataset:
    # Build up gridpoints
    lat_min, lat_max = 40, 45.5
    lon_min, lon_max = -80, -71

    grid_res = .4
    x = np.arange(lon_min, lon_max + grid_res, grid_res)
    y = np.arange(lat_min, lat_max + grid_res, grid_res)
    xx, yy = np.meshgrid(x, y, indexing="ij")
    print(f"Number of points: {xx.size}")
    if xx.size > 1000:
      print(f"Too many points, exiting")
      sys.exit()

    latitude = ",".join(map(lambda x: str(round(x, 2)), yy.ravel()))
    longitude = ",".join(map(lambda x: str(round(x, 2)), xx.ravel()))

    variables = ["temperature_2m", "dew_point_2m", "wind_speed_10m", "apparent_temperature"]

    # Build the API request
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
      "start_date": "2025-09-01",
      "end_date": "2025-09-01",
      "hourly": ",".join(variables),
      "latitude": latitude,
      "longitude": longitude
    }
    responses = self.openmeteo.weather_api(url, params=params)

    point_datasets = []
    for resp in responses:
      lat = resp.Latitude()
      lon = resp.Longitude()

      hourly = resp.Hourly()
      hourly_data = {"date": pd.date_range(
        start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
        end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
        freq=pd.Timedelta(seconds=hourly.Interval()),
        inclusive="left"
      )}

      for i in range(len(variables)):
        hourly_data[variables[i]] = hourly.Variables(i).ValuesAsNumpy()
      df = pd.DataFrame(data=hourly_data)
      ds = df.set_index("date").to_xarray()
      ds = ds.expand_dims({"point": 1})
      ds = ds.assign_coords({
        "latitude": (["point"], [lat]),
        "longitude": (["point"], [lon])
      })
      point_datasets.append(ds)

    return xr.concat(point_datasets, dim="point")