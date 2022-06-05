import torch
from torch import nn
import os,sys
os.environ["KMP_DUPLICATE_LIB_OK"]="TRUE" ## Kan fjernes, men programmet virker kun for mig hvis denne er tændt og er placeret lige præcis her..
from torch.utils.data import Dataset, DataLoader
import torch.nn.functional as F
from torchvision import transforms, utils
from torchvision.datasets import ImageFolder
from src.pipeline_components.tile_processor import TileProcessor
from src.utils.geojson_handler_utils import GeoJsonHandler
import yaml
from sklearn.metrics import confusion_matrix



class Tester:
    """ This class takes a Tileprocessor object and test-data. """

    def __init__(self,TileProcessor, rootpath, batch_size):
        #self.data_train, self.data_val = datatrain, dataval #Pytorch dataloader
        self.data_val = find_test(rootpath, batch_size)
        self.TileProcessor = TileProcessor #Give the model.
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = self.TileProcessor.model.to(self.device)
        self.parameters = self.model.parameters
        self.loss = 0
        self.weights = torch.tensor([1, 5],dtype=torch.float)
        self.loss_fn = nn.CrossEntropyLoss(weight = self.weights,label_smoothing=0.15).to(self.device)  # Definer med class imbalance weights
        #self.savepath = "models/"
        self.running_loss = []
        self.running_acc = []
        self.confusion_matrices = {}
        self.rootpath = rootpath
        self.batch_size = batch_size


    def forwardpass(self):
         self.data_test = find_test(self.rootpath, self.batch_size, Shuffle = False)
         #Takes data as a pytorch dataloader, the model, loss and optimizer
         #self.data_train = DataLoader(self.train_data, batch_size=batch_size, shuffle = Shuffle)

         self.model.eval()

         test_loss = 0
         modelpred = []
         labels = []
         with torch.no_grad():
             for batch, (X_test, y_test) in enumerate(self.data_test):
                 X_test = X_test.to(self.device)
                 y_test = y_test.to(self.device)

                 # onehot encoding
                 yp_val = self.one_hot_encode(y_test)

                 # Loss
                 logit = self.model(X_test).to(self.device)
                 prob = F.softmax(logit, dim=1)
                 error = self.loss_fn(prob, yp_val)
                 test_loss += error  # skal laves til integer
                 print(f'Batch number:{batch + 1}')

                 # Save all predictions and labels for all batches
                 preds = self.decode(torch.round(prob))
                 modelpred.append(preds)
                 labels.append(y_test)

             # Reformat to numpy
             modelpred = torch.cat(modelpred).numpy()
             labels = torch.cat(labels).numpy()

             # Print loss
             print(f'Loss for test data is: {test_loss}')
             #print(modelpred , labels)

             # Now calculate and print metrics
             self.Metrics(modelpred, labels)

             # Return predictions and labels for model - Used for McNemar-test
             return [modelpred, labels]


    def Metrics(self, predictions, labels):

        # Confussion matrix
        cf = confusion_matrix(predictions, labels)
        print("Confusion Matrix:", '\n' , cf)

        # F1-score
        TP = cf[0,0]
        TN = cf[1,1]
        FP = cf[0,1]
        FN = cf[1,0]

        if TP + FP == 0:
            precision = 0
        else:
            precision = TP/(TP+FP)

        if TP + FN == 0:
            recall = 0
        else:
            recall = TP/(TP+FN)

        if precision == 0 or recall == 0:
            F1_score = 0
        else:
            F1_score = 2 * (recall * precision) / (recall + precision)

        # Acurracy
        Accuracy = (TP+TN)/(TP+TN+FP+FN)


        # Print
        print("Precision:, Recall:")
        print(precision*100, '%', recall*100, '%')
        print(f"F1-score: {F1_score*100}", '%')
        print(f"Accuracy: {Accuracy*100}", "%")

    def one_hot_encode(self,y_val):
        """ One hot encoder binære labels, og returner en tensor med de encodede labels"""
        yp_val = torch.zeros(len(y_val), 2).to(self.device)
        for u in range(len(y_val)):
            if y_val[u] == 1:
                yp_val[u, :] = torch.tensor([0, 1], dtype=torch.float64).to(self.device)
            if y_val[u] == 0:
                yp_val[u, :] = torch.tensor([1, 0], dtype=torch.float64).to(self.device)
        return yp_val

    def decode(self,labels):
        yp_val = torch.zeros(len(labels)).to(self.device)
        for u in range(len(labels)):
            if labels[u,0] == 1:
                yp_val[u] = 1
            if labels[u,0] == 0:
                yp_val[u] = 0
        return yp_val



def find_test(testroot, batch_size, Shuffle = False):
    trans = transforms.Compose([
        transforms.Resize(299),
        transforms.ToTensor(),
        transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
    ])

    dataset = ImageFolder(root=testroot, transform=trans)

    test_data = DataLoader(dataset, batch_size=batch_size, shuffle=Shuffle)

    return test_data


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

    municipality = 'Gentofte'

    # ------- GeoJsonHandler provides utility functions -------

    municipality_handler = GeoJsonHandler(geojson_path, municipality)  # HER er ændret


    #Train model on a dataset from "root" location.
    batch_size = 5
    tileProcessor = TileProcessor(configuration = conf, polygon=municipality_handler.polygon)

    root = "data/datatest/" #Kun et testset for at se om programmet virker

    #training, validation = find_data(root, batch_size = batch_size, Shuffle = True)
    Tester = Tester(tileProcessor, rootpath=root, batch_size=batch_size)

    modelpred1, labels1 = Tester.forwardpass()