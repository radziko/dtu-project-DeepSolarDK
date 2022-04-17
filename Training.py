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

    def __init__(self, data, TileProcessor, loss_fn = nn.BCELoss(),optimizer = torch.optim.Adam):
        self.data = data #Pytorch dataloader
        self.TileProcessor = TileProcessor #Give the model.
        self.loss_fn = loss_fn
        self.model = self.TileProcessor.model
        self.optimizer = optimizer(self.model.parameters)
        self.loss = 0

    def train(self,lr):
    #Takes data as a pytorch dataloader, the model, loss and optimizer
     self.model.train()
     for batch, (X,y) in self.data:
        #Use softmax to get preds
        pred = F.softmax(self.model(X))
        self.loss = self.loss_fn(pred, y)

        #Back prop
        self.optimizer.zero_grad()
        self.loss.backward()
        self.optimizer.step()

    def run_training(self,epochs,bar = False):
        import tqdm
        for t in tqdm(range(epochs)) if bar == True else range(epochs):
            self.train(lr = 0.001)

        print("Trainning Done!")
      #Save model params

    def save_params(self,savepath):
        torch.save(self.model.state_dict(), savepath)
        print(f'Saved PyTorch Model State to{savepath}')


if __name__ == '__main__':
    from testdk1 import TileProcessor2 #import the processor
    batch_size = 1
    TileProcessor = TileProcessor2()
    TileProcessor.checkpoint_path = '/Users/mads/Desktop/DTU/4_Semester/FagProjekt'

    # Create a random dataset
    data = torch.rand(1000,299,299,3)
    labels = torch.randint(low = 0, high = 2, size = (1000,))
    train_data = RandomDataset(data,labels)

    #Make the data a dataloader to use for training
    train_dataloader = DataLoader(train_data, batch_size = batch_size, shuffle = True)
    trainer = Trainer(train_data,TileProcessor)
