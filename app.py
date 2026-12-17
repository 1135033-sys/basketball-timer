from flask import Flask, render_template_string

app = Flask(__name__)

HTML_CODE = """
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>線上籃球計時器</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      background-color: #1a1a1a;
      color: #ffffff;
      text-align: center;
      padding: 20px;
    }
    .board {
      max-width: 600px;
      margin: 0 auto;
      background: #2b2b2b;
      padding: 25px;
      border-radius: 12px;
      box-shadow: 0 4px 15px rgba(0,0,0,0.5);
    }
    .clock {
      font-size: 4.5rem;
      font-weight: bold;
      color: #ff9800;
      margin: 10px 0;
    }
    .shot-clock {
      font-size: 3rem;
      font-weight: bold;
      color: #f44336;
      margin: 10px 0;
    }
    .scores {
      display: flex;
      justify-content: space-around;
      margin: 20px 0;
    }
    .team-box {
      background: #1a1a1a;
      padding: 15px 30px;
      border-radius: 8px;
    }
    .score {
      font-size: 3rem;
      font-weight: bold;
      margin: 10px 0;
    }
    button {
      padding: 10px 16px;
      font-size: 1rem;
      margin: 4px;
      border: none;
      border-radius: 6px;
      cursor: pointer;
      background-color: #444;
      color: white;
    }
    button:hover { background-color: #666; }
    .btn-primary { background-color: #2196F3; }
    .btn-danger { background-color: #e53935; }
  </style>
</head>
<body>
  <div class="board">
    <h2>第 <span id="quarter">1</span> 節</h2>
    <div class="clock" id="gameClock">10:00</div>
    <div>
      <button class="btn-primary" onclick="toggleTimer()">開始 / 暫停</button>
      <button onclick="nextQuarter()">下一節</button>
      <button class="btn-danger" onclick="resetGame()">全部重設</button>
    </div>

    <hr style="border-color: #444; margin: 20px 0;">

    <div>進攻時間 (24秒)</div>
    <div class="shot-clock" id="shotClock">24</div>
    <div>
      <button onclick="resetShotClock(24)">重設 24 秒</button>
      <button onclick="resetShotClock(14)">重設 14 秒</button>
    </div>

    <div class="scores">
      <div class="team-box">
        <div>主隊 (HOME)</div>
        <div class="score" id="homeScore">0</div>
        <button onclick="addScore('home', 1)">+1</button>
        <button onclick="addScore('home', 2)">+2</button>
        <button onclick="addScore('home', 3)">+3</button>
      </div>
      <div class="team-box">
        <div>客隊 (GUEST)</div>
        <div class="score" id="guestScore">0</div>
        <button onclick="addScore('guest', 1)">+1</button>
        <button onclick="addScore('guest', 2)">+2</button>
        <button onclick="addScore('guest', 3)">+3</button>
      </div>
    </div>
  </div>

  <script>
    let gameSeconds = 10 * 60;
    let shotSeconds = 24;
    let quarter = 1;
    let homeScore = 0;
    let guestScore = 0;
    let timerInterval = null;

    function updateDisplay() {
      const mins = String(Math.floor(gameSeconds / 60)).padStart(2, '0');
      const secs = String(gameSeconds % 60).padStart(2, '0');
      document.getElementById('gameClock').textContent = `${mins}:${secs}`;
      document.getElementById('shotClock').textContent = shotSeconds;
      document.getElementById('quarter').textContent = quarter;
      document.getElementById('homeScore').textContent = homeScore;
      document.getElementById('guestScore').textContent = guestScore;
    }

    function toggleTimer() {
      if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
      } else {
        timerInterval = setInterval(() => {
          if (gameSeconds > 0) gameSeconds--;
          if (shotSeconds > 0) shotSeconds--;
          
          if (gameSeconds === 0 || shotSeconds === 0) {
            clearInterval(timerInterval);
            timerInterval = null;
            alert("時間到！");
          }
          updateDisplay();
        }, 1000);
      }
    }

    function resetShotClock(sec) {
      shotSeconds = sec;
      updateDisplay();
    }

    function addScore(team, points) {
      if (team === 'home') homeScore += points;
      else guestScore += points;
      updateDisplay();
    }

    function nextQuarter() {
      clearInterval(timerInterval);
      timerInterval = null;
      quarter++;
      gameSeconds = 10 * 60;
      shotSeconds = 24;
      updateDisplay();
    }

    function resetGame() {
      clearInterval(timerInterval);
      timerInterval = null;
      gameSeconds = 10 * 60;
      shotSeconds = 24;
      quarter = 1;
      homeScore = 0;
      guestScore = 0;
      updateDisplay();
    }
  </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_CODE)

if __name__ == "__main__":
    app.run()
