SNAKE_HTML = """
<!DOCTYPE html>
<html>
<head>
<style>
  html, body {
    margin: 0;
    padding: 0;
    background: transparent;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    color: #eee;
  }
  .wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 8px;
  }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 360px;
    margin-bottom: 6px;
  }
  .title { font-size: 16px; font-weight: 600; }
  .score {
    background: #2b2b2b;
    padding: 4px 10px;
    border-radius: 12px;
    font-size: 14px;
  }
  canvas {
    border: 2px solid #444;
    background: #0a0a0a;
    border-radius: 6px;
    outline: none;
  }
  .controls {
    font-size: 11px;
    color: #888;
    margin-top: 6px;
    text-align: center;
  }
  button {
    background: #e53935;
    color: white;
    border: none;
    padding: 6px 14px;
    cursor: pointer;
    border-radius: 4px;
    font-size: 13px;
    margin-top: 6px;
  }
  button:hover { background: #c62828; }
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <div class="title">🐍 Snake — kill time while we cook</div>
    <div class="score">Score: <span id="score">0</span></div>
  </div>
  <canvas id="game" width="360" height="360" tabindex="0"></canvas>
  <div class="controls">Arrow keys or WASD · click the board first</div>
  <button id="restart">Restart</button>
</div>
<script>
(function () {
  const canvas = document.getElementById('game');
  const ctx = canvas.getContext('2d');
  const scoreEl = document.getElementById('score');
  const cell = 18;
  const cols = canvas.width / cell;
  const rows = canvas.height / cell;
  let snake, dir, pendingDir, food, score, dead, timer;

  function reset() {
    snake = [{ x: 9, y: 9 }, { x: 8, y: 9 }, { x: 7, y: 9 }];
    dir = { x: 1, y: 0 };
    pendingDir = dir;
    score = 0;
    dead = false;
    placeFood();
    scoreEl.textContent = score;
    draw();
  }

  function placeFood() {
    while (true) {
      const f = {
        x: Math.floor(Math.random() * cols),
        y: Math.floor(Math.random() * rows),
      };
      if (!snake.some(s => s.x === f.x && s.y === f.y)) { food = f; return; }
    }
  }

  function step() {
    if (dead) return;
    dir = pendingDir;
    const head = { x: snake[0].x + dir.x, y: snake[0].y + dir.y };
    if (
      head.x < 0 || head.x >= cols ||
      head.y < 0 || head.y >= rows ||
      snake.some(s => s.x === head.x && s.y === head.y)
    ) {
      dead = true;
      draw();
      return;
    }
    snake.unshift(head);
    if (head.x === food.x && head.y === food.y) {
      score++;
      scoreEl.textContent = score;
      placeFood();
    } else {
      snake.pop();
    }
    draw();
  }

  function draw() {
    ctx.fillStyle = '#0a0a0a';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.fillStyle = '#e53935';
    ctx.fillRect(food.x * cell + 2, food.y * cell + 2, cell - 4, cell - 4);

    snake.forEach((s, i) => {
      ctx.fillStyle = i === 0 ? '#66bb6a' : '#388e3c';
      ctx.fillRect(s.x * cell + 1, s.y * cell + 1, cell - 2, cell - 2);
    });

    if (dead) {
      ctx.fillStyle = 'rgba(0,0,0,0.75)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = 'white';
      ctx.textAlign = 'center';
      ctx.font = 'bold 22px sans-serif';
      ctx.fillText('Game Over', canvas.width / 2, canvas.height / 2 - 8);
      ctx.font = '14px sans-serif';
      ctx.fillText('Score: ' + score, canvas.width / 2, canvas.height / 2 + 14);
      ctx.fillText('Click Restart to play again', canvas.width / 2, canvas.height / 2 + 36);
    }
  }

  function setDir(nx, ny) {
    if (dir.x + nx === 0 && dir.y + ny === 0) return; // ignore reverse
    pendingDir = { x: nx, y: ny };
  }

  document.addEventListener('keydown', e => {
    const k = e.key.toLowerCase();
    if (k === 'arrowup' || k === 'w') { setDir(0, -1); e.preventDefault(); }
    else if (k === 'arrowdown' || k === 's') { setDir(0, 1); e.preventDefault(); }
    else if (k === 'arrowleft' || k === 'a') { setDir(-1, 0); e.preventDefault(); }
    else if (k === 'arrowright' || k === 'd') { setDir(1, 0); e.preventDefault(); }
  });

  document.getElementById('restart').addEventListener('click', () => {
    clearInterval(timer);
    reset();
    timer = setInterval(step, 110);
    canvas.focus();
  });

  canvas.addEventListener('click', () => canvas.focus());

  reset();
  timer = setInterval(step, 110);
  setTimeout(() => canvas.focus(), 200);
})();
</script>
</body>
</html>
"""
