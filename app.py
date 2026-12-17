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
      font-family: 'Segoe UI', Arial, sans-serif;
      background-color: #121212;
      color: #ffffff;
      text-align: center;
      padding: 15px;
      margin: 0;
    }
    .board {
      max-width: 680px;
      margin: 0 auto;
      background: #222222;
      padding: 20px;
      border-radius: 14px;
      box-shadow: 0 6px 20px rgba(0,0,0,0.6);
    }
    .clock {
      font-size: 4.5rem;
      font-weight: bold;
      color: #ff9800;
      margin: 5px 0;
      font-variant-numeric: tabular-nums;
    }
    .shot-clock {
      font-size: 3.2rem;
      font-weight: bold;
      color: #f44336;
      margin: 5px 0;
      font-variant-numeric: tabular-nums;
    }
    .scores {
      display: flex;
      justify-content: space-between;
      gap: 15px;
      margin: 20px 0;
    }
    .team-box {
      flex: 1;
      background: #181818;
      padding: 15px;
      border-radius: 10px;
      border: 1px solid #333;
    }
    .team-name-input {
      background: transparent;
      border: none;
      border-bottom: 1px dashed #666;
      color: #fff;
      font-size: 1.3rem;
      font-weight: bold;
      text-align: center;
      width: 85%;
      padding: 4px;
      margin-bottom: 8px;
    }
    .team-name-input:focus {
      outline: none;
      border-bottom: 1px solid #2196F3;
    }
    .score {
      font-size: 3.5rem;
      font-weight: bold;
      margin: 8px 0;
      color: #4caf50;
    }
    .foul-box {
      margin-top: 15px;
      padding-top: 12px;
      border-top: 1px solid #333;
      font-size: 1rem;
    }
    .foul-count {
      font-size: 1.5rem;
      font-weight: bold;
      margin: 0 8px;
    }
    .bonus-alert {
      color: #ff5252;
      font-weight: bold;
    }
    button {
      padding: 9px 14px;
      font-size: 0.95rem;
      margin: 3px;
      border: none;
      border-radius: 6px;
      cursor: pointer;
      background-color: #3a3a3a;
      color: white;
      transition: background 0.15s;
    }
    button:hover { background-color: #555; }
    .btn-primary { background-color: #2196F3; font-weight: bold; }
    .btn-primary:hover { background-color: #1976D2; }
    .btn-danger { background-color: #e53935; }
    .btn-danger:hover { background-color: #c62828; }
    .btn-buzzer { background-color: #ff9800; color: #000; font-weight: bold; }
    .btn-buzzer:hover { background-color: #f57c00; }
    .btn-small { padding: 5px 10px; font-size: 0.85rem; }
  </style>
</head>
<body>
  <div class="board">
    <h2>第 <span id="quarter">1</span> 節</h2>
    <div class="clock" id="gameClock">10:00</div>
    <div>
      <button class="btn-primary" onclick="toggleTimer()">開始 / 暫停</button>
      <button onclick="nextQuarter()">下一節</button>
      <button class="btn-buzzer" onclick="playBuzzer(1.0)">測試蜂鳴器</button>
      <button class="btn-danger" onclick="resetGame()">全部重設</button>
    </div>

    <hr style="border-color: #333; margin: 18px 0;">

    <div style="color: #aaa; font-size: 0.9rem;">進攻時間 (SHOT CLOCK)</div>
    <div class="shot-clock" id="shotClock">24</div>
    <div>
      <button onclick="resetShotClock(24)">重設 24 秒</button>
      <button onclick="resetShotClock(14)">重設 14 秒</button>
    </div>

    <div class="scores">
      <!-- 主隊 -->
      <div class="team-box">
        <input type="text" class="team-name-input" value="主隊 HOME" aria-label="主隊名稱" />
        <div class="score" id="homeScore">0</div>
        <div>
          <button onclick="addScore('home', 1)">+1</button>
          <button onclick="addScore('home', 2)">+2</button>
          <button onclick="addScore('home', 3)">+3</button>
          <button class="btn-small" onclick="addScore('home', -1)">-1</button>
        </div>
        <div class="foul-box">
          團隊犯規：<span class="foul-count" id="homeFouls">0</span>
          <div style="margin-top: 6px;">
            <button class="btn-small" onclick="changeFoul('home', 1)">+1 犯規</button>
            <button class="btn-small" onclick="changeFoul('home', -1)">-1</button>
          </div>
          <div id="homeBonus" style="height: 20px; margin-top: 4px; font-size: 0.85rem;"></div>
        </div>
      </div>

      <!-- 客隊 -->
      <div class="team-box">
        <input type="text" class="team-name-input" value="客隊 GUEST" aria-label="客隊名稱" />
        <div class="score" id="guestScore">0</div>
        <div>
          <button onclick="addScore('guest', 1)">+1</button>
          <button onclick="addScore('guest', 2)">+2</button>
          <button onclick="addScore('guest', 3)">+3</button>
          <button class="btn-small" onclick="addScore('guest', -1)">-1</button>
        </div>
        <div class="foul-box">
          團隊犯規：<span class="foul-count" id="guestFouls">0</span>
          <div style="margin-top: 6px;">
            <button class="btn-small" onclick="changeFoul('guest', 1)">+1 犯規</button>
            <button class="btn-small" onclick="changeFoul('guest', -1)">-1</button>
          </div>
          <div id="guestBonus" style="height: 20px; margin-top: 4px; font-size: 0.85rem;"></div>
        </div>
      </div>
    </div>
  </div>

  <script>
    let gameSeconds = 10 * 60;
    let shotSeconds = 24;
    let quarter = 1;
    let homeScore = 0;
    let guestScore = 0;
    let homeFouls = 0;
    let guestFouls = 0;
    let timerInterval = null;
    let audioCtx = null;

    // 合成球場蜂鳴器音效
    function playBuzzer(duration = 1.5) {
      if (!audioCtx) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (audioCtx.state === 'suspended') {
        audioCtx.resume();
      }
      const osc1 = audioCtx.createOscillator();
      const osc2 = audioCtx.createOscillator();
      const gainNode = audioCtx.createGain();

      // 雙鋸齒波疊加出低沉厚實的球場蜂鳴聲
      osc1.type = 'sawtooth';
      osc2.type = 'sawtooth';
      osc1.frequency.setValueAtTime(145, audioCtx.currentTime);
      osc2.frequency.setValueAtTime(152, audioCtx.currentTime);

      gainNode.gain.setValueAtTime(0.35, audioCtx.currentTime);
      gainNode.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);

      osc1.connect(gainNode);
      osc2.connect(gainNode);
      gainNode.connect(audioCtx.destination);

      osc1.start();
      osc2.start();
      osc1.stop(audioCtx.currentTime + duration);
      osc2.stop(audioCtx.currentTime + duration);
    }

    function updateDisplay() {
      const mins = String(Math.floor(gameSeconds / 60)).padStart(2, '0');
      const secs = String(gameSeconds % 60).padStart(2, '0');
      document.getElementById('gameClock').textContent = `${mins}:${secs}`;
      document.getElementById('shotClock').textContent = shotSeconds;
      document.getElementById('quarter').textContent = quarter;
      document.getElementById('homeScore').textContent = homeScore;
      document.getElementById('guestScore').textContent = guestScore;

      // 更新犯規顯示與滿 5 次加罰提醒
      const homeFoulEl = document.getElementById('homeFouls');
      const guestFoulEl = document.getElementById('guestFouls');
      homeFoulEl.textContent = homeFouls;
      guestFoulEl.textContent = guestFouls;

      homeFoulEl.className = homeFouls >= 5 ? 'foul-count bonus-alert' : 'foul-count';
      guestFoulEl.className = guestFouls >= 5 ? 'foul-count bonus-alert' : 'foul-count';

      document.getElementById('homeBonus').innerHTML = homeFouls >= 5 ? '<span class="bonus-alert">⚠️ 團隊犯規滿 5 次（對手加罰）</span>' : '';
      document.getElementById('guestBonus').innerHTML = guestFouls >= 5 ? '<span class="bonus-alert">⚠️ 團隊犯規滿 5 次（對手加罰）</span>' : '';
    }

    function toggleTimer() {
      // 點擊開始時先初始化音效權限（避免瀏覽器阻擋自動播放）
      if (!audioCtx) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (audioCtx.state === 'suspended') {
        audioCtx.resume();
      }

      if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
      } else {
        timerInterval = setInterval(() => {
          if (gameSeconds > 0) gameSeconds--;
          if (shotSeconds > 0) shotSeconds--;
          
          updateDisplay();

          if (gameSeconds === 0) {
            clearInterval(timerInterval);
            timerInterval = null;
            playBuzzer(2.0); // 單節結束響 2 秒長音
          } else if (shotSeconds === 0) {
            clearInterval(timerInterval);
            timerInterval = null;
            playBuzzer(1.2); // 24 秒違例響 1.2 秒
          }
        }, 1000);
      }
    }

    function resetShotClock(sec) {
      shotSeconds = sec;
      updateDisplay();
    }

    function addScore(team, points) {
      if (team === 'home') homeScore = Math.max(0, homeScore + points);
      else guestScore = Math.max(0, guestScore + points);
      updateDisplay();
    }

    function changeFoul(team, delta) {
      if (team === 'home') homeFouls = Math.max(0, homeFouls + delta);
      else guestFouls = Math.max(0, guestFouls + delta);
      updateDisplay();
    }

    function nextQuarter() {
      clearInterval(timerInterval);
      timerInterval = null;
      quarter++;
      gameSeconds = 10 * 60;
      shotSeconds = 24;
      // 進入下一節自動將單節團隊犯規歸零
      homeFouls = 0;
      guestFouls = 0;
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
      homeFouls = 0;
      guestFouls = 0;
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
