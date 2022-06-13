import numpy as np
import random

"""
running_predicts = np.array([1,1,1,1,0,0])
running_labels = np.array([0,1,0,1,0,1])

a = running_predicts != running_labels
b = running_labels == 1
c = running_labels == 0
FN, FP =  np.where(np.logical_and(a, b))[0], np.where(np.logical_and(a, c))[0]
a, b = random.choice(FN), random.choice(FP)
print(a,b)

image = np.array([45,34,34])
image_list = {}
for i in [a, b]:
    image_list[i] = image
print(image_list[a])
#a = np.where((running_predicts != running_labels))[0]
#b = np.where(running_labels == np.array([1]*6))[0]
#print(running_labels([a==b]))


#print(running_predicts < 0.5 and running_labels < 0.5)
#print(  np.array(list(range(6)))[True,True,False,True,True,True]  )
#a = list(range(6))[running_predicts != running_labels and running_labels == 1]
#print(a)

"""

class Hej(object):
    def __init__(self):
        self.dum = 5
        self.kalle = []

    def lars(self,dum):
        self.kalle.append(dum)
        return self.kalle

print(Hej().lars(5))