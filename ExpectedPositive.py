import numpy as np
from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder
import torch
from torchvision import transforms

def expected_solar_deployment(N,n1,precision,recall):
    """ Function calculating the expected amount of solar panels deployed, based on:
    N= number of images
    n1 = Number of positive predictions.
    precission from test set
    recall from test set
    See eq. 12 and 13"""

    n0 = N-n1
    TP = n1*precision
    FP = n1-TP
    FN = TP/recall-TP
    TN = n0-FN
    p11 = TP/(TP+FP)
    p10 = FN/(FN+TN)
    expected = n1*p11+n0*p10
    sigma = np.sqrt(n1*p11*(1-p11)+n0*p10*(1-p10))

    return expected,sigma

def std_mean(dataloader):
    imgs = torch.stack([img_t for img_t, _ in Dl], dim=3)
    mean = imgs.view(3, -1).mean(dim=1)
    std = imgs.view(3, -1).std(dim=1)

    return mean, std

if __name__ == '__main__':
    class_sample_count = [4701, 290]
    weights = 1 / torch.Tensor(class_sample_count)
    weights = weights.double()
    sampler = torch.utils.data.sampler.WeightedRandomSampler(weights, 8)

    phase = 'train'

    transform = transforms.Compose([transforms.Resize(299), transforms.ToTensor()])
    data = ImageFolder('data/splittiles_labeled/val', transform= transform)
    Dl = DataLoader(data,sampler = sampler if phase == 'train' else None)

    mean, std = std_mean(Dl)
    print(mean,std)

    #Train herlev
    #tensor([0.4678, 0.4682, 0.4391]) tensor([0.1684, 0.1568, 0.1514])

    #Test herlev
