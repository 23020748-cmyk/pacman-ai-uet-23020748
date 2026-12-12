"""Run the unmodified ML autograder with recorded seeds and checkpoints."""
from pathlib import Path
import argparse, json, os, random, runpy, sys, time

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--seed', type=int, default=188)
parser.add_argument('--threads', type=int, default=2)
args, remaining = parser.parse_known_args()
import numpy as np
import torch
torch.set_num_threads(args.threads)
torch.manual_seed(args.seed)
np.random.seed(args.seed)
random.seed(args.seed)
os.chdir(root / 'machinelearning')
sys.path.insert(0, str(root / 'machinelearning'))
import train

out = root / 'results' / 'machinelearning'
out.mkdir(parents=True, exist_ok=True)

def wrap(name):
    original = getattr(train, name)
    def recorded(model, dataset):
        start = time.perf_counter()
        original(model, dataset)
        record = {'seed': args.seed, 'seconds': time.perf_counter() - start,
                  'history': getattr(model, 'training_history', [])}
        with torch.no_grad():
            if name == 'train_regression':
                record['mse'] = ((model(torch.tensor(dataset.x).float()) - torch.tensor(dataset.y).float()) ** 2).mean().item()
            elif name in ('train_digitclassifier', 'Train_DigitConvolution'):
                predictions = model(torch.tensor(dataset.test_images)).argmax(dim=1).numpy()
                record['test_accuracy'] = float(np.mean(predictions == dataset.test_labels))
            elif name == 'train_languageid':
                for split in ('dev', 'test'):
                    correct, total = 0, 0
                    for lo, hi in getattr(dataset, split + '_buckets'):
                        xs, labels = dataset._encode(getattr(dataset, split + '_x')[lo:hi], getattr(dataset, split + '_y')[lo:hi])
                        correct += (model(xs).argmax(1) == labels.argmax(1)).sum().item()
                        total += len(labels)
                    record[split + '_accuracy'] = correct / total
            elif name == 'train_perceptron':
                record['train_accuracy'] = float(np.mean(np.where(dataset.x @ model.w.detach().numpy().T >= 0, 1, -1) == dataset.y))
        (out / (name + '.json')).write_text(json.dumps(record, indent=2), encoding='utf-8')
        torch.save(model.state_dict(), out / (name + '.pt'))
    setattr(train, name, recorded)

for name in ('train_perceptron','train_regression','train_digitclassifier','train_languageid','Train_DigitConvolution'):
    wrap(name)
sys.argv = ['autograder.py', '--no-graphics'] + remaining
runpy.run_path('autograder.py', run_name='__main__')
