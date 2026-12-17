from flask import Flask, render_template_string

app = Flask(__name__)

HTML_CODE = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>線上籃球計時器</title>
  <style>
    body { font-family: Arial, sans-serif; background: #121212; color: #fff; text-align: center; padding: 15px; margin: 0; }
    .board { max-width: 680px; margin: 0 auto; background: #222; padding: 20px; border-radius: 14px; }
    .clock { font-size: 4.5rem; font-weight: bold; color: #ff9800; margin: 5px 0; font-variant-numeric: tabular-nums; }
    .clock-last-minute { color: #ff5252; }
    .shot-clock { font-size: 3.5rem; font-weight: bold; color: #f44336; margin: 5px 0; font-variant-numeric: tabular-nums; }
    .status-badge { display: inline-block; font-size: 0.8rem; padding: 2px 8px; border-radius: 4px; margin-bottom: 5px; background: #333; color: #aaa; }
    .status-running { background: #1b5e20; color: #81c784; }
    .scores { display: flex; justify-content: space-between; gap: 15px; margin: 20px 0; }
    .team-box { flex: 1; background: #181818; padding: 15px; border-radius: 10px; border: 1px solid #333; }
    .team-name-input { background: transparent; border: none; border-bottom: 1px dashed #666; color: #fff; font-size: 1.3rem; font-weight: bold; text-align: center; width: 85%; padding: 4px; margin-bottom: 8px; }
    .score { font-size: 3.5rem; font-weight: bold; margin: 8px 0; color: #4caf50; }
    .foul-box { margin-top: 15px; padding-top: 12px; border-top: 1px solid #333; font-size: 1rem; }
    .foul-count { font-size: 1.5rem; font-weight: bold; margin: 0 8px; }
    .bonus-alert { color: #ff5252; font-weight: bold; }
    button { padding: 9px 14px; font-size: 0.95rem; margin: 3px; border: none; border-radius: 6px; cursor: pointer; background: #3a3a3a; color: white; }
    button:hover { background: #555; }
    button:disabled { background: #2a2a2a; color: #666; cursor: not-allowed; }
    .btn-primary { background: #2196F3; font-weight: bold; }
    .btn-shot { background: #d32f2f; font-weight: bold; }
    .btn-danger { background: #e53935; }
    .btn-buzzer { background: #ff9800; color: #000; font-weight: bold; }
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
        <input type="text" class="team-name-input" value="主隊 HOME" />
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
        <input type="text" class="team-name-input" value="客隊 GUEST" />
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
    let gameTenths = 6000;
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
      if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      if (audioCtx.state === 'suspended') audioCtx.resume();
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
      gameStatusEl.textContent = gameInterval ? '主計時：計時中' : '主計時：暫停中';
      gameStatusEl.className = gameInterval ? 'status-badge status-running' : 'status-badge';

      const shotStatusEl = document.getElementById('shotStatus');
      shotStatusEl.textContent = shotInterval ? '進攻計時：計時中' : '進攻計時：暫停中';
      shotStatusEl.className = shotInterval ? 'status-badge status-running' : 'status-badge';

      document.getElementById('nextQuarterBtn').disabled = (quarter >= MAX_QUARTERS);

      const homeFoulEl = document.getElementById('homeFouls');
      const guestFoulEl = document.getElementById('guestFouls');
      homeFoulEl.textContent = homeFouls;
      guestFoulEl.textContent = guestFouls;
      homeFoulEl.className = homeFouls >= 5 ? 'foul-count bonus-alert' : 'foul-count';
      guestFoulEl.className = guestFouls >= 5 ? 'foul-count bonus-alert' : 'foul-count';
      document.getElementById('homeBonus').innerHTML = homeFouls >= 5 ? '<span class="bonus-alert">⚠️ 團隊犯規滿 5 次（對手加罰）</span>' : '';
      document.getElementById('guestBonus').innerHTML = guestFouls >= 5 ? '<span class="bonus-alert">⚠️ 團隊犯規滿 5 次（對手加罰）</span>' : '';
    }

    function startGameClock() {
      if (gameInterval || gameTenths <= 0) return;
      gameInterval = setInterval(() => {
        if (gameTenths > 0) gameTenths--;
        updateDisplay();
        if (gameTenths === 0) { stopAllTimers(); playBuzzer(2.0); }
      }, 100);
    }

    function stopGameClock() {
      if (gameInterval) { clearInterval(gameInterval); gameInterval = null; }
    }

    function startShotClock() {
      if (shotInterval || shotSeconds <= 0) return;
      shotInterval = setInterval(() => {
        if (shotSeconds > 0) shotSeconds--;
        updateDisplay();
        if (shotSeconds === 0) { stopAllTimers(); playBuzzer(1.2); }
      }, 1000);
    }

    function stopShotClock() {
      if (shotInterval) { clearInterval(shotInterval); shotInterval = null; }
    }

    function stopAllTimers() {
      stopGameClock();
      stopShotClock();
      updateDisplay();
    }

    function toggleGameTimer() {
      initAudio();
      if (gameInterval) { stopAllTimers(); }
      else { startGameClock(); if (shotSeconds > 0) startShotClock(); updateDisplay(); }
    }

    function toggleShotTimer() {
      initAudio();
      if (shotInterval) stopShotClock();
      else startShotClock();
      updateDisplay();
    }

    function adjustGameTime(deltaTenths) {
      gameTenths = Math.max(0, gameTenths + deltaTenths);
      updateDisplay();
    }

    function resetShotClock(sec) { shotSeconds = sec; updateDisplay(); }
    function adjustShotSeconds(delta) { shotSeconds = Math.max(0, shotSeconds + delta); updateDisplay(); }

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
      if (quarter >= MAX_QUARTERS) return;
      stopAllTimers();
      quarter++;
      gameTenths = 6000;
      shotSeconds = 24;
      homeFouls = 0;
      guestFouls = 0;
      updateDisplay();
    }

    function resetGame() {
      stopAllTimers();
      gameTenths = 6000;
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
</html>"""

@app.route("/")
def home():
    return render_template_string(HTML_CODE)

if __name__ == "__main__":
    app.run()
