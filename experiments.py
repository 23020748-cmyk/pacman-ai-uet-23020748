"""Reproducible experiments. Run one part in an isolated Python process."""
from pathlib import Path
import argparse, contextlib, csv, io, json, os, random, statistics, sys, time

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / 'results'
RESULTS.mkdir(exist_ok=True)

def write_rows(name, rows):
    path = RESULTS / (name + '.csv')
    with path.open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(path, flush=True)

def maze(width, height, seed=188):
    rng = random.Random(seed)
    grid = [['%' for _ in range(width)] for _ in range(height)]
    grid[1][1] = ' '
    stack = [(1, 1)]
    while stack:
        x, y = stack[-1]
        choices = [(x+dx,y+dy) for dx,dy in ((2,0),(-2,0),(0,2),(0,-2))
                   if 0 < x+dx < width-1 and 0 < y+dy < height-1 and grid[y+dy][x+dx] == '%']
        if not choices:
            stack.pop()
            continue
        nx, ny = rng.choice(choices)
        grid[(y+ny)//2][(x+nx)//2] = grid[ny][nx] = ' '
        stack.append((nx,ny))
    # Introduce cycles to create alternate routes, retaining the closed border.
    for y in range(1,height-1):
        for x in range(1,width-1):
            if grid[y][x] == '%' and rng.random() < 0.16:
                horizontal = grid[y][x-1] != '%' and grid[y][x+1] != '%'
                vertical = grid[y-1][x] != '%' and grid[y+1][x] != '%'
                if horizontal or vertical:
                    grid[y][x] = ' '
    return grid

def build_layouts():
    grid = maze(81,41)
    grid[1][79], grid[39][1] = 'P', '.'
    text = '\n'.join(''.join(row) for row in grid) + '\n'
    (ROOT/'search/layouts/uetLargeMaze.lay').write_text(text,encoding='ascii')
    grid = maze(25,15)
    for row in grid:
        for i, value in enumerate(row):
            if value == ' ':
                row[i] = '.'
    grid[1][1], grid[13][23], grid[13][1] = 'P','G','G'
    for x,y in ((23,1),(11,1),(11,13),(1,7)):
        # Use the closest open location to each desired capsule location.
        cells = [(abs(x-a)+abs(y-b), a, b) for b in range(1,14) for a in range(1,24) if grid[b][a] == '.']
        _,a,b = min(cells)
        grid[b][a] = 'o'
    text = '\n'.join(''.join(row) for row in grid) + '\n'
    for project in ('multiagent','reinforcement'):
        (ROOT/project/'layouts/uetLargeClassic.lay').write_text(text,encoding='ascii')

def setup(project):
    os.chdir(ROOT/project)
    sys.path.insert(0, str(ROOT/project))

def cap_games(pacman, limit):
    original = pacman.ClassicGameRules.process
    def limited(self, state, game):
        original(self, state, game)
        if len(game.moveHistory) >= limit * state.getNumAgents():
            game.gameOver = True
    pacman.ClassicGameRules.process = limited

def search_experiment():
    setup('search')
    import layout, pacman, search, searchAgents
    rows=[]
    for name in ('tinyMaze','mediumMaze','bigMaze','uetLargeMaze'):
        board = layout.getLayout(name)
        for algorithm in ('dfs','bfs','ucs','astar'):
            timings=[]
            for repeat in range(5):
                state=pacman.GameState()
                state.initialize(board,0)
                problem=searchAgents.PositionSearchProblem(state,warn=False,visualize=False)
                begin=time.perf_counter()
                if algorithm == 'astar':
                    actions=search.aStarSearch(problem, searchAgents.manhattanHeuristic)
                else:
                    actions=getattr(search,algorithm)(problem)
                timings.append((time.perf_counter()-begin)*1000)
                x,y=problem.startState
                for action in actions:
                    dx,dy=searchAgents.Actions.directionToVector(action)
                    x,y=int(x+dx),int(y+dy)
                    assert not problem.walls[x][y]
                assert (x,y)==problem.goal
            rows.append(dict(layout=name,width=board.width,height=board.height,algorithm=algorithm,
                             cost=problem.getCostOfActions(actions),expanded=problem._expanded,
                             median_ms=statistics.median(timings),repeats=5))
    write_rows('search',rows)
    rows=[]
    for name in ('tinyCorners','mediumCorners'):
        board=layout.getLayout(name)
        for algorithm in ('bfs','astar'):
            state=pacman.GameState();state.initialize(board,0)
            problem=searchAgents.CornersProblem(state)
            begin=time.perf_counter()
            actions=search.bfs(problem) if algorithm=='bfs' else search.astar(problem,searchAgents.cornersHeuristic)
            rows.append(dict(layout=name,algorithm=algorithm,cost=len(actions),expanded=problem._expanded,seconds=time.perf_counter()-begin))
    write_rows('corners',rows)

def multiagent_experiment():
    setup('multiagent')
    import layout,pacman,multiAgents,ghostAgents,textDisplay
    cap_games(pacman,300)
    rows=[]
    for name in ('smallClassic','uetLargeClassic'):
        for cls in ('MinimaxAgent','AlphaBetaAgent','ExpectimaxAgent'):
            for seed in range(5):
                random.seed(seed)
                agent=getattr(multiAgents,cls)(depth='2',evalFn='betterEvaluationFunction')
                original_get=agent.getAction
                original_successor=pacman.GameState.generateSuccessor
                counters={'generated':0,'calls':0,'seconds':0.0}
                def count_successor(state,index,action):
                    counters['generated']+=1
                    return original_successor(state,index,action)
                def measured(state):
                    before=counters['generated'];begin=time.perf_counter()
                    action=original_get(state)
                    counters['seconds']+=time.perf_counter()-begin
                    counters['calls']+=1
                    counters['planned']=counters.get('planned',0)+counters['generated']-before
                    return action
                pacman.GameState.generateSuccessor=count_successor
                agent.getAction=measured
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        games=pacman.runGames(layout.getLayout(name),agent,[ghostAgents.RandomGhost(1),ghostAgents.RandomGhost(2)],
                                              textDisplay.NullGraphics(),1,False,catchExceptions=False,timeout=120)
                    game=games[0]
                    rows.append(dict(layout=name,agent=cls,depth=2,seed=seed,score=game.state.getScore(),
                                     win=int(game.state.isWin()),moves=counters['calls'],
                                     truncated=int(not game.state.isWin() and not game.state.isLose()),
                                     generated=counters.get('planned',0),seconds=counters['seconds']))
                finally:
                    pacman.GameState.generateSuccessor=original_successor
                print(name,cls,seed,rows[-1]['score'],flush=True)
                write_rows('multiagent',rows)

def reinforcement_experiment():
    setup('reinforcement')
    import pacman,layout,qlearningAgents,ghostAgents,textDisplay
    cap_games(pacman,400)
    rows=[]
    for name,training,testing in (('smallGrid',2000,100),('uetLargeClassic',100,30)):
        for cls,extra in [('PacmanQAgent',{}),('ApproximateQAgent',{'extractor':'SimpleExtractor'})]:
            for seed in (0,1,2):
                random.seed(seed)
                agent=getattr(qlearningAgents,cls)(numTraining=training,**extra)
                start=time.perf_counter()
                with contextlib.redirect_stdout(io.StringIO()):
                    games=pacman.runGames(layout.getLayout(name),agent,[ghostAgents.RandomGhost(1),ghostAgents.RandomGhost(2)],
                                         textDisplay.NullGraphics(),training+testing,False,numTraining=training,catchExceptions=False,timeout=120)
                scores=[g.state.getScore() for g in games]
                wins=sum(g.state.isWin() for g in games)
                rows.append(dict(layout=name,agent=cls,seed=seed,training=training,testing=testing,
                                 mean_score=statistics.mean(scores),win_rate=wins/len(games),seconds=time.perf_counter()-start))
                write_rows('reinforcement',rows)
    # Run the original Crawler physics without a graphics canvas.
    import crawler
    crawl_rows=[]
    for seed in (0,1,2):
        random.seed(seed)
        class NullCanvas:
            def winfo_reqwidth(self): return 1000
            def winfo_reqheight(self): return 200
            def __getattr__(self,name): return lambda *args,**kwargs: 0
        robot=crawler.CrawlingRobot(NullCanvas())
        env=crawler.CrawlingRobotEnvironment(robot)
        learner=qlearningAgents.QLearningAgent(actionFn=env.getPossibleActions,epsilon=0.1,alpha=0.5,gamma=0.9,numTraining=1)
        for step in range(10000):
            state=env.getCurrentState()
            action=learner.getAction(state)
            nxt,reward=env.doAction(action)
            learner.update(state,action,nxt,reward)
        learner.epsilon=learner.alpha=0.0
        reward_total=0.0
        for step in range(1000):
            state=env.getCurrentState();nxt,reward=env.doAction(learner.getAction(state));reward_total+=reward
        crawl_rows.append(dict(seed=seed,training_steps=10000,test_steps=1000,distance=reward_total))
    write_rows('crawler',crawl_rows)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('part', choices=('layouts','search','multiagent','reinforcement'))
    args=parser.parse_args()
    build_layouts()
    if args.part!='layouts':
        globals()[args.part+'_experiment']()
