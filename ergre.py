import numpy as np
import random
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import plotly.express as px
import matplotlib.pyplot as plt


running_predicts = np.array([6,2,5,10,1,1])
running_labels = np.array([0,1,0,1,0,1])
ost = np.array([9,9,9])
kalle = np.array([333,333])

print(np.concatenate([running_labels,running_predicts,ost,kalle],axis=0))
print(np.append(np.append(running_predicts, running_labels),np.append(ost,kalle)))



a = [True, True, False]
b = [True, False, False]

print("hej", np.argsort((running_predicts))[-2:])

#print(running_predicts[np.logical_and(a, b)])
#print(running_labels[1,3,4])


a = running_predicts != running_labels
b = running_labels == 1
c = running_labels == 0
FN, FP =  np.where(np.logical_and(a, b))[0], np.where(np.logical_and(a, c))[0]


a, b = np.random.choice(FN, size=3, replace = True), np.random.choice(FP, size = 3, replace = True)

#a, b = random.choice(FN), random.choice(FP)
print(np.append(a,b))

image = np.random.rand(100,100,3) * 255
image_list = {}
i = 0
#fig = px.imshow(rows=2, cols=1)
for i in [a, b]:
    image_list[i] = image
    #plt.plot((image_list[i]))
fig = go.Figure([image_list[a],image_list[b]])
fig.show()
print(image_list[a])
#a = np.where((running_predicts != running_labels))[0]
#b = np.where(running_labels == np.array([1]*6))[0]
#print(running_labels([a==b]))


#print(running_predicts < 0.5 and running_labels < 0.5)
#print(  np.array(list(range(6)))[True,True,False,True,True,True]  )
#a = list(range(6))[running_predicts != running_labels and running_labels == 1]
#print(a)

