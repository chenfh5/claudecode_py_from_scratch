"""Canvas渲染器 - 生成H5绘制指令"""
from typing import List, Tuple, Optional
from ..common import Result
from ..controllers.game_state import GamePhase


class CanvasRenderer:
    """Canvas渲染器

    将FrameData转换为Canvas绘制指令列表。
    前端JS可直接执行这些指令完成渲染。
    支持高DPI适配（评审M02）。
    """

    # 颜色主题
    COLORS = {
        "bg": "#1a1a2e",
        "grid": "#16213e",
        "snake_head": "#00ff88",
        "snake_body": "#00cc66",
        "food": "#ff6b6b",
        "text": "#e0e0e0",
        "overlay": "rgba(0,0,0,0.6)",
    }

    def __init__(self, grid_width: int, grid_height: int, cell_size: int = 20):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.cell_size = cell_size
        self.canvas_width = grid_width * cell_size
        self.canvas_height = grid_height * cell_size

    def render(self, frame_data) -> Result:
        """渲染一帧，返回绘制指令列表

        Args:
            frame_data: FrameData对象

        Returns:
            Result.data = list[dict] 绘制指令序列
        """
        commands = []
        commands.append(self._clear_cmd())
        commands.append(self._grid_cmd())
        if frame_data.food_position:
            commands.append(self._food_cmd(frame_data.food_position))
        commands.extend(self._snake_cmds(frame_data.snake_segments))
        if frame_data.phase != GamePhase.PLAYING:
            commands.append(self._overlay_cmd(frame_data))
        return Result.success(data=commands)

    def _clear_cmd(self) -> dict:
        return {"action": "clear", "color": self.COLORS["bg"]}

    def _grid_cmd(self) -> dict:
        return {
            "action": "draw_grid",
            "width": self.grid_width,
            "height": self.grid_height,
            "cell_size": self.cell_size,
            "color": self.COLORS["grid"],
        }

    def _food_cmd(self, pos: Tuple[int, int]) -> dict:
        return {
            "action": "fill_cell",
            "x": pos[0],
            "y": pos[1],
            "size": self.cell_size,
            "color": self.COLORS["food"],
        }

    def _snake_cmds(self, segments: List[Tuple[int, int]]) -> list:
        cmds = []
        for i, (x, y) in enumerate(segments):
            color = self.COLORS["snake_head"] if i == 0 else self.COLORS["snake_body"]
            cmds.append({
                "action": "fill_cell",
                "x": x,
                "y": y,
                "size": self.cell_size,
                "color": color,
            })
        return cmds

    def _overlay_cmd(self, frame_data) -> dict:
        if frame_data.phase == GamePhase.IDLE:
            text = "按 空格键 开始游戏"
        elif frame_data.phase == GamePhase.PAUSED:
            text = "已暂停 - 空格继续"
        elif frame_data.phase == GamePhase.GAMEOVER:
            text = f"游戏结束! 得分: {frame_data.score}"
        else:
            text = ""
        return {
            "action": "overlay",
            "color": self.COLORS["overlay"],
            "text": text,
            "text_color": self.COLORS["text"],
            "score": frame_data.score,
            "high_score": frame_data.high_score,
        }

    def generate_html(self) -> str:
        """生成完整的H5 HTML文件（含Canvas和JS）"""
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>贪吃蛇</title>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background:#1a1a2e; color:#e0e0e0; font-family:monospace;
          display:flex; flex-direction:column; align-items:center;
          justify-content:center; min-height:100vh; touch-action:none; }}
  #info {{ font-size:18px; margin:10px; }}
  canvas {{ border:2px solid #00ff88; border-radius:4px; }}
  #controls {{ margin-top:10px; }}
  button {{ background:#00ff88; color:#1a1a2e; border:none; padding:8px 16px;
            border-radius:4px; font-size:14px; margin:0 4px; cursor:pointer; }}
  button:active {{ background:#00cc66; }}
</style>
</head>
<body>
<div id="info">得分: <span id="score">0</span> | 最高: <span id="high">0</span></div>
<canvas id="c"></canvas>
<div id="controls">
  <button id="btnStart">开始</button>
  <button id="btnPause">暂停</button>
  <button id="btnRestart">重来</button>
</div>
<script>
const C=document.getElementById("c"),ctx=C.getContext("2d");
const W={self.grid_width},H={self.grid_height},S={self.cell_size};
const CW=W*S,CH=H*S;
const dpr=window.devicePixelRatio||1;
C.width=CW*dpr; C.height=CH*dpr;
C.style.width=CW+"px"; C.style.height=CH+"px";
ctx.scale(dpr,dpr);

const BG="#1a1a2e",GRID="#16213e",HEAD="#00ff88",BODY="#00cc66",FOOD="#ff6b6b";

let snake,food,dir,nextDir,score,highScore,phase,speed,lastTick,foodsEaten;
const SPEED_INIT=150,SPEED_STEP=10,SPEED_MIN=60,SPEED_UP=5;

function init(){{
  snake=[{{x:Math.floor(W/2),y:Math.floor(H/2)}}];
  for(let i=1;i<3;i++) snake.push({{x:snake[0].x-i,y:snake[0].y}});
  dir={{dx:1,dy:0}}; nextDir={{dx:1,dy:0}}; score=0; foodsEaten=0;
  speed=SPEED_INIT; phase="idle"; lastTick=0;
  highScore=parseInt(localStorage.getItem("snake_high")||"0");
  spawnFood(); updateUI(); draw();
}}

function spawnFood(){{
  const occ=new Set(snake.map(s=>s.x+","+s.y));
  const free=[];
  for(let x=0;x<W;x++) for(let y=0;y<H;y++) if(!occ.has(x+","+y)) free.push({{x,y}});
  if(free.length) food=free[Math.floor(Math.random()*free.length)]; else food=null;
}}

function setDir(dx,dy){{
  if(dir.dx+dx===0 && dir.dy+dy===0) return;
  nextDir={{dx,dy}};
}}

function step(){{
  dir=nextDir;
  const hx=snake[0].x+dir.dx, hy=snake[0].y+dir.dy;
  if(hx<0||hx>=W||hy<0||hy>=H) {{ gameOver(); return; }}
  for(let i=0;i<snake.length;i++) if(snake[i].x===hx&&snake[i].y===hy) {{ gameOver(); return; }}
  snake.unshift({{x:hx,y:hy}});
  if(food&&hx===food.x&&hy===food.y){{
    score++; foodsEaten++;
    if(foodsEaten%SPEED_UP===0&&speed>SPEED_MIN) speed=Math.max(speed-SPEED_STEP,SPEED_MIN);
    if(score>highScore){{ highScore=score; localStorage.setItem("snake_high",highScore); }}
    spawnFood();
  }} else {{ snake.pop(); }}
  updateUI();
}}

function gameOver(){{
  phase="gameover";
  if(score>highScore){{ highScore=score; localStorage.setItem("snake_high",highScore); }}
  updateUI();
}}

function draw(){{
  ctx.fillStyle=BG; ctx.fillRect(0,0,CW,CH);
  ctx.strokeStyle=GRID; ctx.lineWidth=0.5;
  for(let x=0;x<=W;x++){{ ctx.beginPath(); ctx.moveTo(x*S,0); ctx.lineTo(x*S,CH); ctx.stroke(); }}
  for(let y=0;y<=H;y++){{ ctx.beginPath(); ctx.moveTo(0,y*S); ctx.lineTo(CW,y*S); ctx.stroke(); }}
  if(food){{ ctx.fillStyle=FOOD; ctx.fillRect(food.x*S+1,food.y*S+1,S-2,S-2); }}
  snake.forEach((s,i)=>{{
    ctx.fillStyle=i===0?HEAD:BODY;
    ctx.fillRect(s.x*S+1,s.y*S+1,S-2,S-2);
  }});
  if(phase!=="playing"){{
    ctx.fillStyle="rgba(0,0,0,0.6)"; ctx.fillRect(0,0,CW,CH);
    ctx.fillStyle="#e0e0e0"; ctx.font="20px monospace"; ctx.textAlign="center";
    if(phase==="idle") ctx.fillText("按 空格 开始游戏",CW/2,CH/2);
    else if(phase==="paused") ctx.fillText("已暂停 - 空格继续",CW/2,CH/2);
    else if(phase==="gameover") ctx.fillText("游戏结束! 得分: "+score,CW/2,CH/2);
  }}
}}

function updateUI(){{
  document.getElementById("score").textContent=score;
  document.getElementById("high").textContent=highScore;
}}

function loop(ts){{
  if(phase==="playing"){{
    if(!lastTick) lastTick=ts;
    if(ts-lastTick>=speed){{ step(); lastTick=ts; }}
  }}
  draw();
  requestAnimationFrame(loop);
}}

document.addEventListener("keydown",e=>{{
  const map={{ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0],
              w:[0,-1],s:[0,1],a:[-1,0],d:[1,0]}};
  if(map[e.key]){{ setDir(...map[e.key]); e.preventDefault(); }}
  if(e.key===" "){{
    if(phase==="idle"||phase==="gameover"){{ phase="playing"; lastTick=0; }}
    else if(phase==="playing") phase="paused";
    else if(phase==="paused") phase="playing";
    e.preventDefault();
  }}
}});

let tx=0,ty=0;
C.addEventListener("touchstart",e=>{{ tx=e.touches[0].clientX; ty=e.touches[0].clientY; e.preventDefault(); }});
C.addEventListener("touchend",e=>{{
  const dx=e.changedTouches[0].clientX-tx, dy=e.changedTouches[0].clientY-ty;
  if(Math.abs(dx)<15&&Math.abs(dy)<15) return;
  if(Math.abs(dx)>=Math.abs(dy)) setDir(dx>0?1:-1,0); else setDir(0,dy>0?1:-1);
  e.preventDefault();
}});

document.getElementById("btnStart").onclick=()=>{{ if(phase!=="playing"){{ phase="playing"; lastTick=0; }} }};
document.getElementById("btnPause").onclick=()=>{{
  if(phase==="playing") phase="paused"; else if(phase==="paused") phase="playing";
}};
document.getElementById("btnRestart").onclick=()=>{{ init(); phase="playing"; lastTick=0; }};

init();
requestAnimationFrame(loop);
</script>
</body>
</html>'''
