"""Figures computed exclusively from recorded experiments and checkpoints."""
from pathlib import Path
import csv,json,sys,statistics
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results/figures';OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'Arial','font.size':11,'axes.spines.top':False,'axes.spines.right':False})

def save(name):
    plt.tight_layout();plt.savefig(OUT/(name+'.png'),dpi=220,bbox_inches='tight');plt.close()

def read(name):
    return list(csv.DictReader((ROOT/'results'/(name+'.csv')).open(encoding='utf-8-sig')))

rows=read('search')
fig,axes=plt.subplots(1,2,figsize=(10.4,3.8))
for ax,metric,label in zip(axes,['expanded','median_ms'],['Số nút mở rộng','Thời gian trung vị (ms)']):
    names=['mediumMaze','bigMaze','uetLargeMaze'];x=np.arange(3);width=.19
    for index,alg in enumerate(['dfs','bfs','ucs','astar']):
        values=[float(next(r[metric] for r in rows if r['layout']==name and r['algorithm']==alg)) for name in names]
        ax.bar(x+(index-1.5)*width,values,width,label=alg.upper())
    ax.set_xticks(x,names,rotation=12);ax.set_ylabel(label);ax.legend(fontsize=9)
save('search_comparison')

rows=read('multiagent')
if len(rows)==30:
    fig,axes=plt.subplots(1,2,figsize=(10.4,3.8))
    for ax,metric,label in zip(axes,['generated','seconds'],['Trạng thái kế tiếp trung bình','Tổng thời gian quyết định mỗi ván (s)']):
        for index,agent in enumerate(['MinimaxAgent','AlphaBetaAgent','ExpectimaxAgent']):
            vals=[statistics.mean(float(r[metric]) for r in rows if r['layout']==name and r['agent']==agent) for name in ['smallClassic','uetLargeClassic']]
            ax.bar(np.arange(2)+(index-1)*.24,vals,.24,label=agent.replace('Agent',''))
        ax.set_xticks([0,1],['smallClassic','uetLargeClassic']);ax.set_ylabel(label);ax.legend(fontsize=9)
    save('multiagent_comparison')

rows=read('reinforcement')
if len(rows)==12:
    fig,axes=plt.subplots(1,2,figsize=(10.4,3.8))
    for ax,metric,label in zip(axes,['mean_score','win_rate'],['Điểm trung bình','Tỉ lệ thắng (%)']):
        for index,agent in enumerate(['PacmanQAgent','ApproximateQAgent']):
            vals=[statistics.mean(float(r[metric]) for r in rows if r['layout']==name and r['agent']==agent) for name in ['smallGrid','uetLargeClassic']]
            if metric=='win_rate': vals=[v*100 for v in vals]
            ax.bar(np.arange(2)+(index-.5)*.3,vals,.3,label='Q bảng' if index==0 else 'Q xấp xỉ')
        ax.set_xticks([0,1],['smallGrid','uetLargeClassic']);ax.set_ylabel(label);ax.legend(fontsize=9)
    save('reinforcement_comparison')

import torch
torch.set_num_threads(2)
sys.path.insert(0,str(ROOT/'machinelearning'))
import models
model=models.DigitClassificationModel()
model.load_state_dict(torch.load(ROOT/'results/machinelearning/train_digitclassifier.pt',weights_only=True))
model.eval()
data=np.load(ROOT/'machinelearning/data/mnist.npz')
images=data['test_images'][1::2][:16]
labels=data['test_labels'][1::2][:16]
with torch.no_grad():pred=model(torch.tensor(images)).argmax(1).numpy()
fig,axes=plt.subplots(4,4,figsize=(7.5,7.5))
for ax,img,true,guess in zip(axes.flat,images,labels,pred):
    ax.imshow(img.reshape(28,28),cmap='gray_r');ax.set_title(f'Nhãn {true}  Dự đoán {guess}',fontsize=10);ax.axis('off')
save('digit_predictions')
with (OUT/'digit_predictions.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['test_index','label','prediction']);w.writerows((i,int(t),int(p)) for i,(t,p) in enumerate(zip(labels,pred)))

model=models.RegressionModel();model.load_state_dict(torch.load(ROOT/'results/machinelearning/train_regression.pt',weights_only=True));model.eval()
x=np.linspace(-2*np.pi,2*np.pi,500,dtype=np.float32).reshape(-1,1)
with torch.no_grad(): y=model(torch.tensor(x)).numpy()
fig,axes=plt.subplots(1,2,figsize=(10.4,3.8))
axes[0].plot(x,np.sin(x),label='sin(x)',linewidth=2);axes[0].plot(x,y,'--',label='Mạng dự đoán');axes[0].set_xlabel('x');axes[0].set_ylabel('y');axes[0].legend()
for name,label in [('train_digitclassifier','Chữ số'),('train_languageid','Ngôn ngữ')]:
    history=json.loads((ROOT/'results/machinelearning'/(name+'.json')).read_text())['history']
    axes[1].plot([r['epoch'] for r in history],[r['dev_accuracy']*100 for r in history],marker='o',label=label)
axes[1].set_xlabel('Epoch');axes[1].set_ylabel('Độ chính xác dev (%)');axes[1].legend()
save('learning_curves')
print(OUT)
