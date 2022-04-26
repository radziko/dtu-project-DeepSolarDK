import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision.transforms import ToTensor
#from __future__ import print_function, division
import os
import torch
import pandas as pd
from skimage import io, transform
import numpy as np
import matplotlib.pyplot as plt
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, utils
from torchvision.datasets import ImageFolder
import torch.nn.functional as F

class RandomDataset(Dataset):
    def __init__(self,X,y):
        self.X = X
        self.y = y

    def __getitem__(self, idx):
        return self.X[idx],self.y[idx]

    def __len__(self):
        return len(self.y)

class Trainer:
    """ This class takes a Tileprocessor object,training data. To train the model on the given training data,
    call Trainer.run_training(epochs) to display bar set bar = True"""

    def __init__(self,data,TileProcessor,loss_fn = nn.CrossEntropyLoss(),optimizer = torch.optim.Adam):
        self.data = data #Pytorch dataloader
        self.TileProcessor = TileProcessor #Give the model.
        self.loss_fn = loss_fn
        self.model = self.TileProcessor.model
        self.parameters = self.model.parameters
        self.optimizer = optimizer(self.parameters())
        self.loss = 0
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    def train(self,lr):
    #Takes data as a pytorch dataloader, the model, loss and optimizer
     self.model.train()
     for batch, (X,y) in enumerate(self.data):
        #Use softmax to get preds
        out = self.model(X).logits.to(self.device)
        pred = F.softmax(out, dim = 1)
        self.loss = self.loss_fn(pred, y.to(float))

        #Back prop
        self.optimizer.zero_grad()
        self.loss.backward()
        self.optimizer.step()
        print(f'batch: {batch}')

    def run_training(self,epochs):
        #import tqdm
        for t in range(epochs):
            self.train(lr = 0.001)
            print(f'epoch {t}')

        print("Trainning Done!")
      #Save model params

    def save_params(self,savepath):
        torch.save(self.model.state_dict(), savepath)
        print(f'Saved PyTorch Model State to{savepath}')


if __name__ == '__main__':
    from src.pipeline_components.tile_processor import TileProcessor
    from src.utils.geojson_handler_utils import GeoJsonHandler
    import yaml

    # ------- Read configuration -------

    config_file = 'config.yml'

    with open(config_file, 'rb') as f:
        conf = yaml.load(f, Loader=yaml.FullLoader)

    run_tile_processor = False


    tile_coords_path = conf.get('tile_coords_path', 'data/coords/TileCoords.pickle')
    geojson_path = conf.get('geojson_path', "municipalities.geojson")
                            #'utils/deutschlandGeoJSON/2_bundeslaender/1_sehr_hoch.geo.json')
    downloaded_path = conf.get('downloaded_path', 'logs/processing/DownloadedTiles.csv')
    processed_path = conf.get('processed_path', 'logs/processing/Processed.csv')

    municipality = 'Lyngby-Taarbaek'  # HER er ændret

    # ------- GeoJsonHandler provides utility functions -------

    municipality_handler = GeoJsonHandler(geojson_path, municipality)  # HER er ændret


    #Træning
    batch_size = 16
    TileProcessor = TileProcessor(configuration = conf, polygon=municipality_handler.polygon)

    # Create a random dataset
    data = torch.rand(1000,3,299,299) #model tager input shape: [batch,3,299,299]
    labels = torch.randint(low = 0, high = 2, size = (100,2))
    train_data = RandomDataset(data,labels)

    #Make the data a dataloader to use for training
    train_dataloader = DataLoader(train_data, batch_size = batch_size, shuffle = True)
    trainer = Trainer(train_dataloader,TileProcessor)

    trainer.run_training(2)