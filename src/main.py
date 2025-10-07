from fetch import OpenMeteoRequster
from visualize import visualize

if __name__ == "__main__":
  fetcher = OpenMeteoRequster()
  data = fetcher.fetch()
  visualize(data)
