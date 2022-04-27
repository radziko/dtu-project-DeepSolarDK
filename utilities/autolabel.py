import torch
import numpy as np
import glob
import cv2
import os

file = "data\splittiles"

#def next(image):
#    path = os.listdir(file)[image]
#    Image(filename=path)

#next(3)

from IPython.display import Image, display
#from PIL import ImageTk, image
import os

file = "data/splittiles"

def next(image):
    imageName = f"data/splittiles/{os.listdir(file)[image]}"
    display(Image(filename=imageName))

next(3)