import numpy as np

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