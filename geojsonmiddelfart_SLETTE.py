from __future__ import unicode_literals
import yaml
from pathlib import Path
import os
from prompt_toolkit import prompt
import pandas as pd

from src.pipeline_components.tile_creator import TileCreator
from src.pipeline_components.tile_downloader import TileDownloader
from src.pipeline_components.tile_processor import TileProcessor
from src.pipeline_components.tile_updater import TileCoordsUpdater
from src.utils.geojson_handler_utils import GeoJsonHandler

config_file = 'config.yml'

with open(config_file, 'rb') as f:
    conf = yaml.load(f, Loader=yaml.FullLoader)



middelfarthandler = GeoJsonHandler('municipalities.geojson','Ringsted')         # HER er ændret

print("Starting to create a pickle file with all bounding box coordinates for tiles within NRW ... This will take a while")

tileCreator = TileCreator(configuration=conf, polygon=middelfarthandler.polygon, bounds=middelfarthandler.bounds)

tileCreator.defineTileCoords()

print('Pickle file has been sucessfully created')