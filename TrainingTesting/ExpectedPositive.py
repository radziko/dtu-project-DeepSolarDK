import numpy as np
from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder
import torch
from torchvision import transforms
import scipy.stats as st
import scipy
import pandas as pd
import plotly.express as px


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

def mcnemar(y_true, yhatA, yhatB, alpha=0.05):
    """ Code from the toolBox from course 02450 (Introduction to Machine Learning and Data mining """
    # perform McNemars test
    nn = np.zeros((2,2))
    c1 = yhatA - y_true == 0
    c2 = yhatB - y_true == 0

    nn[0,0] = sum(c1 & c2)
    nn[0,1] = sum(c1 & ~c2)
    nn[1,0] = sum(~c1 & c2)
    nn[1,1] = sum(~c1 & ~c2)

    n = sum(nn.flat);
    n12 = nn[0,1]
    n21 = nn[1,0]

    thetahat = (n12-n21)/n
    Etheta = thetahat

    Q = n**2 * (n+1) * (Etheta+1) * (1-Etheta) / ( (n*(n12+n21) - (n12-n21)**2) )

    p = (Etheta + 1)*0.5 * (Q-1)
    q = (1-Etheta)*0.5 * (Q-1)

    CI = tuple(lm * 2 - 1 for lm in scipy.stats.beta.interval(1-alpha, a=p, b=q) )

    p = 2*scipy.stats.binom.cdf(min([n12,n21]), n=n12+n21, p=0.5)
    print("Result of McNemars test using alpha=", alpha)
    print("Comparison matrix n")
    print(nn)
    if n12+n21 <= 10:
        print("Warning, n12+n21 is low: n12+n21=",(n12+n21))

    print(f"Approximate 1-alpha confidence interval of theta: [thetaL,thetaU] ={CI}")
    print(f"p-value for two-sided test A and B have same accuracy (exact binomial test): p={p}")

    return thetahat, CI, p

def run_mcnemar(csv1_path,csv2_path):
    """Tager to csv'er med labels of ground truth og kører McNemars test. Csv collone format: [Predictions,TrueLabels] """
    C1, C2 = pd.read_csv(csv1_path),pd.read_csv(csv2_path)
    if (C1['TrueLabels'].to_numpy() != C2['TrueLabels'].to_numpy()).all():
        print("McNemar skal evalueres på samme test set")
        return None
    y_true,C1_pred,C2_pred = C1['TrueLabels'].to_numpy(),C1['Predictions'].to_numpy(),C2['Predictions'].to_numpy()
    return mcnemar(y_true,C1_pred,C2_pred)


def plot_distribution(df1):
    postive_probs,negative_probs =  df1['Posi'], df1['Nega']
    p1,p2 = px.histogram(postive_probs), px.histogram(negative_probs)

    return

if __name__ == '__main__':
    csvpath1 = 'data/results/PredTestingGentofteTrainVal.csv'
    csvpath2 = 'data/results/tysker_preds.csv'
    thetahat, CI, p = run_mcnemar(csvpath1,csvpath2)
    print(CI)
    class_sample_count = [4701, 290]
    weights = 1 / torch.Tensor(class_sample_count)
    weights = weights.double()
    sampler = torch.utils.data.sampler.WeightedRandomSampler(weights, 8)

    phase = 'train'

    transform = transforms.Compose([transforms.Resize(299), transforms.ToTensor()])
    data = ImageFolder('data/splittiles_labeled/test', transform= transform)
    Dl = DataLoader(data,sampler = sampler if phase == 'train' else None)

    mean, std = std_mean(Dl)
    print(mean,std)

    #Train herlev
    #tensor([0.4678, 0.4682, 0.4391]) tensor([0.1684, 0.1568, 0.1514])

    #Test herlev
