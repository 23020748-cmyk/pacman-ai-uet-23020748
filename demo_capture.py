"""Display original-engine runs and original logs for native-window evidence."""
from pathlib import Path
import argparse, datetime, json, os, random, sys, time

ROOT=Path(__file__).resolve().parent
EVIDENCE=ROOT/'results/evidence'
EVIDENCE.mkdir(parents=True,exist_ok=True)
parser=argparse.ArgumentParser()
parser.add_argument('part',choices=('search','multiagent','gridworld','crawler','logs','ml'))
args=parser.parse_args()

def hold(tkroot, label):
    ready=EVIDENCE/(args.part+'_ready.json')
    resume=EVIDENCE/(args.part+'_resume')
    if resume.exists(): resume.unlink()
    ready.write_text(json.dumps({'time':datetime.datetime.now().astimezone().isoformat(),'label':label},indent=2),encoding='utf-8')
    start=time.monotonic()
    while not resume.exists() and time.monotonic()-start<600:
        tkroot.update()
        time.sleep(0.04)

if args.part in ('logs','ml'):
    import tkinter as tk
    root=tk.Tk()
    root.title('UET Pacman | Nhat ky kiem thu thuc te' if args.part=='logs' else 'UET Pacman | Ket qua huan luyen thuc te')
    root.geometry('1160x680+70+0')
    root.configure(bg='#f6f7f9')
    tk.Label(root,text='NHẬT KÝ AUTOGRADER GỐC' if args.part=='logs' else 'KẾT QUẢ HUẤN LUYỆN ĐÃ LƯU',font=('Arial',19,'bold'),bg='#f6f7f9').pack(pady=(12,4))
    tk.Label(root,text='CS188 Spring 2026  |  Lục Văn Khoa 23020748  |  Nội dung đọc từ nhật ký và JSON của lần chạy',font=('Arial',10),bg='#f6f7f9').pack(pady=(0,8))
    frame=tk.Frame(root,bg='#f6f7f9');frame.pack(fill='both',expand=True,padx=14,pady=8)
    if args.part=='logs':
        for index,project in enumerate(('search','multiagent','reinforcement','machinelearning')):
            box=tk.LabelFrame(frame,text='Project '+{'search':'1','multiagent':'2','reinforcement':'3','machinelearning':'5'}[project]+'  '+project,font=('Arial',12,'bold'),padx=8,pady=5)
            box.grid(row=index//2,column=index%2,sticky='nsew',padx=6,pady=5)
            path=ROOT/'results/autograder'/(project+'.log')
            text=path.read_text(encoding='utf-8',errors='replace')
            excerpt=text[text.rfind('Provisional grades'):]
            excerpt=excerpt[:excerpt.find('Your grades')].strip()
            excerpt='\n'.join(line for line in excerpt.splitlines() if line.strip() and set(line.strip()) not in ({'='},{'-'}))
            tk.Label(box,text='python autograder.py --no-graphics',font=('Consolas',10),anchor='w').pack(fill='x')
            content=tk.Text(box,font=('Consolas',11),height=13,width=51,background='#101827',foreground='#ecf2f9',padx=9,pady=8)
            content.insert('1.0',excerpt);content.configure(state='disabled');content.pack(fill='both',expand=True,pady=5)
    else:
        for index,name in enumerate(('train_regression','train_digitclassifier','train_languageid','Train_DigitConvolution')):
            record=json.loads((ROOT/'results/machinelearning'/(name+'.json')).read_text())
            title={'train_regression':'Hồi quy sin','train_digitclassifier':'MLP chữ số','train_languageid':'GRU nhận dạng ngôn ngữ','Train_DigitConvolution':'CNN kiểm thử tập nhỏ'}[name]
            box=tk.LabelFrame(frame,text=title,font=('Arial',12,'bold'),padx=8,pady=5);box.grid(row=index//2,column=index%2,sticky='nsew',padx=6,pady=5)
            lines=[name+'.json', 'seed: '+str(record['seed']), 'seconds: '+format(record['seconds'],'.3f')]
            for key in ('mse','dev_accuracy','test_accuracy'):
                if key in record: lines.append(key+': '+format(record[key],'.6f'))
            lines.append('epochs: '+str(len(record['history'])))
            if name in ('train_digitclassifier','train_languageid'):
                lines.append('Dev accuracy theo epoch:')
                lines.extend(str(x['epoch'])+'  '+format(x['dev_accuracy'],'.4f') for x in record['history'])
            if name=='Train_DigitConvolution': lines.extend(['Luu y: train/test cua phep thu goc','co chong lap, khong phai test doc lap.'])
            content=tk.Text(box,font=('Consolas',11),height=13,width=51,background='#101827',foreground='#ecf2f9',padx=9,pady=8)
            content.insert('1.0','\n'.join(lines));content.configure(state='disabled');content.pack(fill='both',expand=True)
    for i in range(2):frame.rowconfigure(i,weight=1);frame.columnconfigure(i,weight=1)
    root.after(300,lambda:hold(root,args.part));root.mainloop()
elif args.part in ('search','multiagent'):
    project=args.part
    os.chdir(ROOT/project);sys.path.insert(0,str(ROOT/project))
    import pacman,layout,graphicsDisplay,graphicsUtils,ghostAgents
    random.seed(188)
    class Display(graphicsDisplay.PacmanGraphics):
        def initialize(self,*a,**kw):
            super().initialize(*a,**kw)
            self.calls=0
            graphicsUtils._root_window.title('UET Project 1 | A* uetLargeMaze 81x41' if project=='search' else 'UET Project 2 | Expectimax uetLargeClassic 25x15')
        def update(self,state):
            super().update(state)
            self.calls+=1
            if self.calls==(8 if project=='search' else 30):
                hold(graphicsUtils._root_window,project)
    display=Display(0.45 if project=='search' else 1.1,frameTime=0.06)
    sys.modules['__main__']._display=display
    if project=='search':
        import searchAgents
        agent=searchAgents.SearchAgent(fn='astar',heuristic='manhattanHeuristic')
        board=layout.getLayout('uetLargeMaze');ghosts=[]
    else:
        import multiAgents
        agent=multiAgents.ExpectimaxAgent(depth='2',evalFn='better')
        board=layout.getLayout('uetLargeClassic');ghosts=[ghostAgents.RandomGhost(1),ghostAgents.RandomGhost(2)]
    command='python pacman.py -l uetLargeMaze -p SearchAgent -a fn=astar,heuristic=manhattanHeuristic -z 0.45' if project=='search' else 'python pacman.py -l uetLargeClassic -p ExpectimaxAgent -a depth=2,evalFn=better -k 2'
    (EVIDENCE/(project+'_command.txt')).write_text(command,encoding='utf-8')
    pacman.runGames(board,agent,ghosts,display,1,False)
elif args.part=='gridworld':
    os.chdir(ROOT/'reinforcement');sys.path.insert(0,str(ROOT/'reinforcement'))
    import gridworld,valueIterationAgents,graphicsGridworldDisplay,graphicsUtils
    mdp=gridworld.getBookGrid();mdp.setNoise(0.2)
    agent=valueIterationAgents.ValueIterationAgent(mdp,discount=0.9,iterations=100)
    display=graphicsGridworldDisplay.GraphicsGridworldDisplay(mdp,150,0.1)
    display.start();display.displayValues(agent,message='VI 100 | gamma 0.9 | noise 0.2')
    graphicsUtils._root_window.title('UET Project 3 | Gridworld Value Iteration')
    hold(graphicsUtils._root_window,'Gridworld value iteration')
elif args.part=='crawler':
    os.chdir(ROOT/'reinforcement');sys.path.insert(0,str(ROOT/'reinforcement'))
    import tkinter as tk
    import crawler,qlearningAgents
    root=tk.Tk();root.title('UET Project 3 | Crawler Q-learning 10000 steps')
    canvas=tk.Canvas(root,width=1000,height=250);canvas.pack()
    robot=crawler.CrawlingRobot(canvas);env=crawler.CrawlingRobotEnvironment(robot)
    random.seed(188)
    agent=qlearningAgents.QLearningAgent(actionFn=env.getPossibleActions,alpha=0.5,epsilon=0.1,gamma=0.9,numTraining=1)
    for i in range(10000):
        s=env.getCurrentState();a=agent.getAction(s);n,r=env.doAction(a);agent.update(s,a,n,r)
    robot.draw(10000,0)
    hold(root,'Crawler after 10000 Q-learning steps')
