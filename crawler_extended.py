"""Additional Crawler run with a larger, explicitly recorded training budget."""
from pathlib import Path
import csv,os,random,sys
root=Path(__file__).resolve().parent
os.chdir(root/'reinforcement');sys.path.insert(0,str(root/'reinforcement'))
import crawler,qlearningAgents
class NullCanvas:
    def winfo_reqwidth(self):return 1000
    def winfo_reqheight(self):return 200
    def __getattr__(self,name):return lambda *a,**kw:0
rows=[]
for seed in (0,1,2):
    random.seed(seed)
    robot=crawler.CrawlingRobot(NullCanvas());env=crawler.CrawlingRobotEnvironment(robot)
    learner=qlearningAgents.QLearningAgent(actionFn=env.getPossibleActions,epsilon=0.2,alpha=0.2,gamma=0.9,numTraining=1)
    for step in range(100000):
        state=env.getCurrentState();action=learner.getAction(state)
        nxt,reward=env.doAction(action);learner.update(state,action,nxt,reward)
    learner.epsilon=learner.alpha=0.0
    total=0.0
    for step in range(1000):
        nxt,reward=env.doAction(learner.getAction(env.getCurrentState()));total+=reward
    rows.append(dict(seed=seed,training_steps=100000,test_steps=1000,epsilon=0.2,alpha=0.2,gamma=0.9,distance=total))
with (root/'results/crawler_extended.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
print(rows)
