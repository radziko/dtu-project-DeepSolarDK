import torch
from torch import nn
#from torch.utils.data import DataLoader
from torchvision.transforms import ToTensor
#from __future__ import print_function, division
import os
os.environ["KMP_DUPLICATE_LIB_OK"]="TRUE" #Kan fjernes
import pandas as pd
from skimage import io, transform
import numpy as np
import matplotlib.pyplot as plt
from torch.utils.data import Dataset, DataLoader
import torchvision
import torch.nn.functional as F
from torchvision import transforms, utils
from torchvision.datasets import ImageFolder
from src.pipeline_components.tile_processor import TileProcessor
from src.utils.geojson_handler_utils import GeoJsonHandler
import yaml
from torch.utils.data import Subset
from sklearn.model_selection import train_test_split
from torchvision.transforms import Compose, Resize

class Trainer:
    """ This class takes a Tileprocessor object,training data. To train the model on the given training data,
    call Trainer.run_training(epochs) to display bar set bar = True"""

    def __init__(self,datatrain, dataval,TileProcessor,optimizer = torch.optim.Adam, weights = torch.tensor([0.5, 0.5])):
        self.data_train, self.data_val = datatrain, dataval #Pytorch dataloader
        self.TileProcessor = TileProcessor #Give the model.
        self.model = self.TileProcessor.model
        self.parameters = self.model.parameters
        self.optimizer = optimizer(self.parameters())
        self.loss = 0
        self.weights = weights
        self.loss_fn = nn.CrossEntropyLoss(weight=self.weights)  # Definer med class imbalance weights
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.savepath = "models/"
        self.running_loss = []

    def train(self,lr):
         #Takes data as a pytorch dataloader, the model, loss and optimizer
         self.model.train()
         for batch, (X,y) in enumerate(self.data_train):
             yp = torch.zeros(len(y), 2)
             for u in range(len(y)):
                 if y[u] == 1:
                     yp[u, :] = torch.tensor([0, 1])
                 if y[u] == 0:
                     yp[u, :] = torch.tensor([1, 0])

             #Use softmax to get preds
             out,aux = self.model(X).to(self.device) #.logits.to(self.device)
             pred,predaux = F.softmax(out, dim = 1),F.softmax(aux,dim = 1)
             loss1,loss2 = self.loss_fn(pred, yp.to(float)), self.loss_fn(predaux, yp.to(float))
             self.loss = loss1+0.4*loss2 #vægtet loss mellem aux og main clasifier.

             #Back prop
             self.optimizer.zero_grad()
             self.loss.backward()
             self.optimizer.step()
             print(f'batch: {batch}')

         self.compute_val_error()
         print(self.running_loss)

    def compute_val_error(self):
        self.model.eval()
        val_loss = []
        for batch, (X_val, y_val) in enumerate(self.data_val):
            logit = self.model(X_val).to(self.device)
            prob = F.softmax(logit, dim = 1)
            error = self.loss_fn(prob, y_val)
            val_loss.append(error) # skal laves til integer
            print(f'validation batch:{batch}')
        self.running_loss.append(sum(val_loss) / (batch+1))

        #running_loss += loss.item()
        #if i % 1000 == 999:
        #    last_loss = running_loss / 1000  # loss per batch
        #    print('  batch {} loss: {}'.format(i + 1, last_loss))
        #    tb_x = epoch_index * len(training_loader) + i + 1
        #    tb_writer.add_scalar('Loss/train', last_loss, tb_x)
        #    running_loss = 0.

    def run_training(self,epochs):
        #import tqdm
        for t in range(epochs):
            self.train(lr = 0.001)
            print(f'epoch {t}')

        print("Trainning Done!")
      #Save model params

    #def train_val_dataset(self, val_split=0.20):
    #    train_idx, val_idx = train_test_split(list(range(len(self.data.dataset))), test_size=val_split)
    #    #datasets = {}
    #    #datasets['train'] = Subset(self.data.dataset, train_idx)
    #    #datasets['val'] = Subset(self.data.dataset, val_idx)
    #    self.train_data = Subset(self.data.dataset, train_idx)
    #    self.test_data = Subset(self.data.dataset, val_idx)

    def save_params(self):
        path = os.path.join(self.savepath, 'HerlevWeights.pth.tar')
        torch.save(self.model.state_dict(), path)
        print(f'Saved PyTorch Model State to{self.savepath}')

def find_data(rootpath, batch_size, Shuffle = False):

    trans = transforms.Compose([
        transforms.Resize(299),
        transforms.ToTensor(),
        transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.5)
        #transforms.RandomRotation(degrees=90)
        #transforms.functional.adjust_saturation(saturation_factor=4)
    ])

    dataset = ImageFolder(root=rootpath,transform=trans)

    train_data, val_data = torch.utils.data.random_split(dataset, [int(0.8*len(dataset)), len(dataset)-int(0.8*len(dataset))])

    train_data = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle = Shuffle)
    val_data = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle=Shuffle)

    return train_data, val_data

if __name__ == '__main__':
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


    #Train model on a dataset from "root" location.
    batch_size = 10
    epochs = 1
    TileProcessor = TileProcessor(configuration = conf, polygon=municipality_handler.polygon)

    root = "data/datatest/" #Kun et testset for at se om programmet virker

    training, validation = find_data(root, batch_size = batch_size, Shuffle = True)
    trainer = Trainer(training, validation,TileProcessor)

    trainer.run_training(epochs)
    trainer.save_params()

    #To check how our new model weights looks, run the following code in a debug console:
    #modelherlev = torch.load("models/HerlevWeights.pth.tar", map_location=torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu"))