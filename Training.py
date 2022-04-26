import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision.transforms import ToTensor
#from __future__ import print_function, division
import os
os.environ["KMP_DUPLICATE_LIB_OK"]="TRUE" #Kan fjernes
import torch
import pandas as pd
from skimage import io, transform
import numpy as np
import matplotlib.pyplot as plt
from torch.utils.data import Dataset, DataLoader
import torchvision
import torch.nn.functional as F
import torch
from torchvision import transforms, utils
from torchvision.datasets import ImageFolder

#class RandomDataset(Dataset):
#    def __init__(self,X,y):
#        self.X = X
#        self.y = y
#
#    def __getitem__(self, idx):
#        return self.X[idx],self.y[idx]
#
#    def __len__(self):
#        return len(self.y)

class Trainer:
    """ This class takes a Tileprocessor object,training data. To train the model on the given training data,
    call Trainer.run_training(epochs) to display bar set bar = True"""

    def __init__(self,dataloader,TileProcessor,optimizer = torch.optim.Adam, weights = torch.tensor([0.5, 0.5])):
        self.data = dataloader #Pytorch dataloader
        self.TileProcessor = TileProcessor #Give the model.
        self.model = self.TileProcessor.model
        self.parameters = self.model.parameters
        self.optimizer = optimizer(self.parameters())
        self.loss = 0
        self.weights = weights
        self.loss_fn = nn.CrossEntropyLoss(weight=self.weights)  # Definer med class imbalance weights
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.savepath = "models/"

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

    def save_params(self):
        path = os.path.join(self.savepath, 'HerlevWeights.pth.tar')
        torch.save(self.model.state_dict(), path)
        print(f'Saved PyTorch Model State to{self.savepath}')

def find_data(rootpath, batch_size, shuffle):
    #images_sub = [torch.unsqueeze(trans(Image.fromarray(image)), 0) for image in images_sub]

    trans = transforms.Compose([
        transforms.Resize(299),
        transforms.ToTensor(),
        transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])
    ])

    dataset = ImageFolder(root=rootpath,transform=trans)

    data_loader = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle = shuffle)

    return data_loader
    #return X, y = next(iter(data_loader))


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

    municipality = 'Herlev'  # HER er ændret

    # ------- GeoJsonHandler provides utility functions -------

    municipality_handler = GeoJsonHandler(geojson_path, municipality)  # HER er ændret


    #Træning
    batch_size = 16
    epochs = 2
    TileProcessor = TileProcessor(configuration = conf, polygon=municipality_handler.polygon)

    # Create a random dataset
    #data = torch.rand(1000,3,299,299) #model tager input shape: [batch,3,299,299]
    #labels = torch.randint(low = 0, high = 2, size = (100,2))
    #train_data = RandomDataset(data,labels)

    root = "data/datatest/"

    #Make the data a dataloader to use for training
    #train_dataloader = DataLoader(train_data, batch_size = batch_size, shuffle = True)

    train_dataloader = find_data(root, batch_size = batch_size, shuffle = True)
    trainer = Trainer(train_dataloader,TileProcessor)

    trainer.run_training(epochs)