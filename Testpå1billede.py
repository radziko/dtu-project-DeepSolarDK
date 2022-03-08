
from testCARL import TileProcessor2

import torch
from torchvision import datasets, models, transforms, utils
from torchvision.models import Inception3
import requests
import os
import shutil
from pathlib import Path

from pathlib import Path
import torch
from torchvision import datasets, models, transforms, utils
import time
import csv
import os
import numpy as np
from itertools import compress
from shapely.geometry import Point
from PIL import Image
from torch.nn import functional as F
from torchvision.models import Inception3
from torch.utils.data import Dataset, DataLoader
import sys



model2 = TileProcessor2()

print(model2.model(torch.rand(2,3,299,299)))

def kørbil(model):
    tile = Image.open(Path("Tyskland/PV system 1.png"))
    tile2 = Image.open(Path("Tyskland/PV system 1.png"))

    if not tile.mode == 'RGB':

        tile = tile.convert('RGB')



    print(tile.size)

    tile = np.array(tile)

    images = []
    images.append(tile)

    trans = transforms.Compose([transforms.Resize(299),
                        transforms.ToTensor(),
                        transforms.Normalize([0.5,0.5,0.5],[0.5,0.5,0.5])
    ]
    )

    images_sub = [torch.unsqueeze(trans(Image.fromarray(image)), 0) for image in images]
    images_sub = torch.cat(images_sub, dim=0)


    outputs = model.model(images_sub.to(model.device))

    return outputs
    #currentTile = currentTile[:-13]

    #minx, miny, maxx, maxy = currentTile.split(',')

    #coords, images = self.splitTile(tile, minx, miny, maxx, maxy)
    #length = len(images)



kørbil(model2)

min(t,axis=1)