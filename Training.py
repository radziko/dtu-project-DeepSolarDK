import torch
from torch import nn
#from torch.utils.data import DataLoader
from torchvision.transforms import ToTensor
#from __future__ import print_function, division
import os,sys
os.environ["KMP_DUPLICATE_LIB_OK"]="TRUE" ## Kan fjernes, men programmet virker kun for mig hvis denne er tændt og er placeret lige præcis her..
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

    def __init__(self,TileProcessor, rootpath, batch_size, optimizer = torch.optim.Adam, weights = torch.tensor([0.1, 0.9])):
        #self.data_train, self.data_val = datatrain, dataval #Pytorch dataloader
        self.TileProcessor = TileProcessor #Give the model.
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = self.TileProcessor.model.to(self.device)
        self.parameters = self.model.parameters
        self.optimizer = optimizer(params = self.parameters(), lr = 1e-3)
        self.loss = 0
        self.weights = weights
        self.loss_fn = nn.CrossEntropyLoss(weight = self.weights).to(self.device)  # Definer med class imbalance weights
        self.savepath = "models/"
        self.running_loss = []
        self.running_acc = [] 
        self.rootpath = rootpath
        self.batch_size = batch_size


    def train(self):
         self.data_train, self.data_val = find_data(self.rootpath, self.batch_size, Shuffle = False)
         #Takes data as a pytorch dataloader, the model, loss and optimizer
         self.model.train()
         for batch, (X, y) in enumerate(self.data_train):
             X = X.to(self.device)
             y = y.to(self.device)

             #Catching errors for batching.
             try:
                 yp = torch.zeros(len(y), 2).to(self.device)
                 for u in range(len(y)):
                     if y[u] == 1:
                         yp[u, :] = torch.tensor([0, 1], dtype=torch.float64).to(self.device)
                     if y[u] == 0:
                         yp[u, :] = torch.tensor([1, 0], dtype=torch.float64).to(self.device)
                 #yp = yp.to(self.device)

                 #Use softmax to get preds
                 out, aux = self.model(X)
                 pred,predaux = F.softmax(out, dim = 1), F.softmax(aux,dim = 1)
                 loss1,loss2 = self.loss_fn(pred, yp), self.loss_fn(predaux, yp)
                 self.loss = loss1+0.4*loss2 #vægtet loss mellem aux og main clasifier.

                 #Back prop
                 self.optimizer.zero_grad()
                 self.loss.backward()
                 self.optimizer.step()
                 print(f'Batch: {batch+1}')

             except:
                #Senere skriver vi til csv fil
                e = sys.exc_info()
                print(e)

        #Catch errors for val_error
         #try:
         self.compute_val_error()
         print(f'Average running loss: {self.running_loss}')
         print(f'Current Acc.: {self.running_acc}')

         # except:
         #     e = sys.exc_info()
         #     print(e)

    def compute_val_error(self):
        self.model.eval()
        val_loss = []
        accuracy = []
        with torch.no_grad():
            for batch, (X_val, y_val) in enumerate(self.data_val):
                X_val = X_val.to(self.device)
                y_val = y_val.to(self.device)

                #onehot encoding again
                yp_val = torch.zeros(len(y_val), 2).to(self.device)
                for u in range(len(y_val)):
                    if y_val[u] == 1:
                        yp_val[u, :] = torch.tensor([0, 1], dtype=torch.float64).to(self.device)
                    if y_val[u] == 0:
                        yp_val[u, :] = torch.tensor([1, 0], dtype=torch.float64).to(self.device)

                # Loss
                logit = self.model(X_val).to(self.device)
                prob = F.softmax(logit, dim=1)
                error = self.loss_fn(prob, y_val)
                val_loss.append(error)  # skal laves til integer
                print(f'Validation batch:{batch + 1}')

                # Accuracy
                preds = torch.round(prob)
                accuracy.append(sum(preds[:,0] == yp_val[:,0]) / len(yp_val))

            self.running_acc.append(sum(accuracy) / (batch + 1))  # compute accuracy.
            self.running_loss.append(sum(val_loss) / (batch + 1))

    def run_training(self,epochs):
        for t in range(epochs):
            print(f'epoch {t + 1}')
            self.train()
        print("Trainning Done!")

    #Save model params
    def save_params(self):
        path = os.path.join(self.savepath, 'HerlevWeights.tar')
        torch.save({'model_state_dict': self.model.state_dict()}, path)
        print(f'Saved PyTorch Model State to{self.savepath}')

# Load images and splits them into train and validation, and turns them into dataloaders
def find_data(rootpath, batch_size, Shuffle = False):
    train_size = 0.8 # Defines the procentage of our train split.
    trans = transforms.Compose([
        transforms.Resize(299),
        transforms.ToTensor(),
        transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.5),
        # Choosing saturation value uniformly in the range 0-1:
        transforms.ColorJitter(saturation=(0.1, 1.9))  # brightness=0, contrast=0, saturation=(0,2), hue=0
        #transforms.RandomRotation(degrees=90)
        #transforms.functional.adjust_saturation(saturation_factor=4)
    ])

    dataset = ImageFolder(root=rootpath,transform=trans)
    train_data, val_data = torch.utils.data.random_split(dataset, [int(train_size*len(dataset)), len(dataset)-int(train_size*len(dataset))])

    train_data = DataLoader(train_data, batch_size=batch_size, shuffle = Shuffle)
    val_data = DataLoader(val_data, batch_size=batch_size, shuffle=Shuffle)
    print("New dataloader")
    return train_data, val_data


# Soon to be deleted, since we will run training through run_pipeline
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
    batch_size = 32
    epochs = 3
    tileProcessor = TileProcessor(configuration = conf, polygon=municipality_handler.polygon)

    root = "data/splittiles_labeled/" #Kun et testset for at se om programmet virker

    #training, validation = find_data(root, batch_size = batch_size, Shuffle = True)
    trainer = Trainer(tileProcessor, rootpath=root, batch_size=batch_size)

    trainer.run_training(epochs)
    trainer.save_params()

    #Til at sammenligne weights på herlev og pipeline
    #modelhvor = "models/HerlevWeights.tar"
    #modelhvor2 = "models/DeepSolar_openNRW_classification.tar"
    #check = torch.load(modelhvor, map_location=torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu"))
    #check2 = torch.load(modelhvor, map_location=torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu"))


    #To check how our new model weights looks, run the following code in a debug console:
    #modelherlev = torch.load("models/HerlevWeights.pth.tar", map_location=torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu"))