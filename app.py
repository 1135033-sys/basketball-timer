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
    .clock-last-minute {
      color: #ff5252;
    }
    .shot-clock {
      font-size: 3.5rem;
      font-weight: bold;
      color: #f44336;
      margin: 5px 0;
      font-variant-numeric: tabular-nums;
    }
    .status-badge {
      display: inline-block;
      font-size: 0.8rem;
      padding: 2px 8px;
      border-radius: 4px;
      margin-bottom: 5px;
      background: #333;
      color: #aaa;
    }
    .status-running {
      background: #1b5e20;
      color: #81c784;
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
    button:disabled {
      background-color: #2a2a2a;
      color: #666;
      cursor: not-allowed;
    }
    .btn-primary { background-color: #2196F3; font-weight: bold; }
    .btn-primary:hover { background-color: #1976D2; }
    .btn-shot { background-color: #d32f2f; font-weight: bold; }
    .btn-shot:hover { background-color: #b71c1c; }
    .btn-danger { background-color: #e53935; }
    .btn-danger:hover { background-color: #c62828; }
    .btn-buzzer { background-color: #ff9800; color: #000; font-weight: bold; }
    .btn-buzzer:hover { background-color: #f57c00; }
    .btn-small { padding: 6px 10px; font-size: 0.85rem; }
  </style>
</head>
<body>
  <div class="board">
    <h2>第 <span id="quarter">1</span> 節 <span style="font-size: 0.9rem; color: #888;">(上限 10 節)</span></h2>
    <div><span id="gameStatus" class="status-badge">主計時：暫停中</span></div>
    <div class="clock" id="gameClock">10:00</div>
    <div>
      <button class="btn-primary" onclick="toggleGameTimer()">主計時 開始 / 暫停</button>
      <button id="nextQuarterBtn" onclick="nextQuarter()">下一節</button>
      <button class="btn-buzzer" onclick="playBuzzer(1.0)">測試蜂鳴器</button>
      <button class="btn-danger" onclick="resetGame()">全部重設</button>
    </div>
    <div style="margin-top: 8px;">
      <button class="btn-small" onclick="adjustGameTime(600)">+1 分</button>
      <button class="btn-small" onclick="adjustGameTime(-600)">-1 分</button>
      <button class="btn-small" onclick="adjustGameTime(10)">+1 秒</button>
      <button class="btn-small" onclick="adjustGameTime(-10)">-1 秒</button>
      <button class="btn-small" onclick="adjustGameTime(1)">+0.1 秒</button>
      <button class="btn-small" onclick="adjustGameTime(-1)">-0.1 秒</button>
    </div>

    <hr style="border-color: #333; margin: 18px 0;">

    <div style="color: #aaa; font-size: 0.9rem; margin-bottom: 4px;">進攻時間 (SHOT CLOCK)</div>
    <div><span id="shotStatus" class="status-badge">進攻計時：暫停中</span></div>
    <div class="shot-clock" id="shotClock">24</div>
    <div>
      <button class="btn-shot" onclick="toggleShotTimer()">進攻 開始 / 暫停</button>
      <button onclick="resetShotClock(24)">重設 24 秒</button>
      <button onclick="resetShotClock(14)">重設 14 秒</button>
    </div>
    <div style="margin-top: 6px;">
      <button class="btn-small" onclick="adjustShotSeconds(1)">+1 秒</button>
      <button class="btn-small" onclick="adjustShotSeconds(-1)">-1 秒</button>
    </div>

    <div class="scores">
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
    const MAX_QUARTERS = 10;
    let gameTenths = 10 * 600;
    let shotSeconds = 24;
    let quarter = 1;
    let homeScore = 0;
    let guestScore = 0;
    let homeFouls = 0;
    let guestFouls = 0;

    let gameInterval = null;
    let shotInterval = null;
    let audioCtx = null;

    function initAudio() {
      if (!audioCtx) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (audioCtx.state === 'suspended') {
        audioCtx.resume();
      }
    }

    function playBuzzer(duration = 1.5) {
      initAudio();
      const osc1 = audioCtx.createOscillator();
      const osc2 = audioCtx.createOscillator();
      const gainNode = audioCtx.createGain();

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
      const clockEl = document.getElementById('gameClock');

      if (gameTenths < 600) {
        const secs = String(Math.floor(gameTenths / 10)).padStart(2, '0');
        const tenths = gameTenths % 10;
        clockEl.textContent = `${secs}.${tenths}`;
        clockEl.classList.add('clock-last-minute');
      } else {
        const totalSecs = Math.floor(gameTenths / 10);
        const mins = String(Math.floor(totalSecs / 60)).padStart(2, '0');
        const secs = String(totalSecs % 60).padStart(2, '0');
        clockEl.textContent = `${mins}:${secs}`;
        clockEl.classList.remove('clock-last-minute');
      }

      document.getElementById('shotClock').textContent = shotSeconds;
      document.getElementById('quarter').textContent = quarter;
      document.getElementById('homeScore').textContent = homeScore;
      document.getElementById('guestScore').textContent = guestScore;

      const gameStatusEl = document.getElementById('gameStatus');
      if (gameInterval) {
        gameStatusEl.textContent = '主計時：計時中';
        gameStatusEl.className = 'status-badge status-running';
      } else {
        gameStatusEl.textContent = '主計時：暫停中';
        gameStatusEl.className = 'status-badge';
      }

      const shotStatusEl = document.getElementById('shotStatus');
      if (shotInterval) {
        shotStatusEl.textContent = '進攻計時：計時中';
        shotStatusEl.className = 'status-badge status-running';
      } else {
        shotStatusEl.textContent = '進攻計時：暫停中';
        shotStatusEl.className = 'status-badge';
      }

      document.getElementById('nextQuarterBtn').disabled = (quarter >= MAX_QUARTERS);

      const homeFoulEl = document.getElementById('homeFouls');
