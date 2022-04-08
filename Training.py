from testDK1 import TileProcessor2
import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision.transforms import ToTensor

from __future__ import print_function, division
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

batch_size = 32


data_path = 'path' #Skal skrive path

train_dataset = ImageFolder(
    root=data_path,
    transform= transforms.ToTensor()
)
train_loader = DataLoader(
    train_dataset,
    batch_size = 64,
    num_workers = 1,
    shuffle = True
)


class Trainer:
    def __init__(self,data, lr ,model,loss_fn = nn.BCELoss(),optimizer = torch.optim.Adam):
        self.data = data
        self.model = model
        self.loss_fn = loss_fn
        self.optimizer = optimizer
        self.lr = lr


    def train(self):
    #"""Takes data as a pytorch dataloader, the model, loss and optimizer """
     self.model.train()
     for batch, (X,y) in self.data:
        #Use softmax to get preds
        pred = F.softmax(model(X))
        self.loss = self.loss_fn(pred, y)

        #Back prop
        self.optimizer.zero_grad()
        self.loss_fn.backward()
        self.optimizer.step()

    def run_training(self,train,model,loss,optimizer,epochs, path):
      for t in range(epochs):
         train(train, model, loss, optimizer)
        #test(test_dataloader, model, loss_fn)
      print("Done!")
      #Save model params

    def save_params(self,savepath):
        torch.save(model.module.state_dict(), savepath)


if __name__ == '__main__':
