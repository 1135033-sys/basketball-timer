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
    .board { max-width: 740px; margin: 0 auto; background: #222; padding: 20px; border-radius: 14px; }
    .clock { font-size: 4.5rem; font-weight: bold; color: #ff9800; margin: 5px 0; font-variant-numeric: tabular-nums; }
    .clock-last-minute { color: #ff5252; }
    .shot-clock { font-size: 3.5rem; font-weight: bold; color: #f44336; margin: 5px 0; font-variant-numeric: tabular-nums; }
    .shot-clock-off { color: #555; }
    .status-badge { display: inline-block; font-size: 0.8rem; padding: 2px 8px; border-radius: 4px; margin-bottom: 5px; background: #333; color: #aaa; }
    .status-running { background: #1b5e20; color: #81c784; }

    /* 比數與球權輪替區塊排版 */
    .scores { display: flex; justify-content: space-between; align-items: stretch; gap: 12px; margin: 20px 0; }
    .team-box { flex: 1; background: #181818; padding: 15px; border-radius: 10px; border: 1px solid #333; }
    .team-name-input { background: transparent; border: none; border-bottom: 1px dashed #666; color: #fff; font-size: 1.3rem; font-weight: bold; text-align: center; width: 85%; padding: 4px; margin-bottom: 8px; }
    .score { font-size: 3.5rem; font-weight: bold; margin: 8px 0; color: #4caf50; }
    .foul-box { margin-top: 15px; padding-top: 12px; border-top: 1px solid #333; font-size: 1rem; }
    .foul-count { font-size: 1.5rem; font-weight: bold; margin: 0 8px; }
    .foul-danger { color: #ff5252; }

    /* BONUS 加罰燈號樣式 */
    .bonus-badge {
      display: inline-block;
      margin-top: 10px;
      padding: 4px 16px;
      font-size: 0.95rem;
      font-weight: bold;
      letter-spacing: 2px;
      border-radius: 6px;
      background: #252525;
      color: #444;
      border: 1px solid #333;
      transition: all 0.2s ease;
    }
    .bonus-active {
      background: #d32f2f;
      color: #fff;
      border-color: #ff5252;
      box-shadow: 0 0 12px rgba(255, 82, 82, 0.75);
    }

    /* 手動球權輪替指示器樣式 */
    .possession-box { display: flex; flex-direction: column; justify-content: center; align-items: center; background: #181818; padding: 12px 10px; border-radius: 10px; border: 1px solid #333; min-width: 118px; }
    .possession-label { font-size: 0.8rem; color: #aaa; margin-bottom: 10px; line-height: 1.4; }
    .possession-arrows { display: flex; align-items: center; gap: 10px; }
    .arrow-btn {
      font-size: 1.8rem;
      font-weight: bold;
      padding: 6px 12px;
      border-radius: 8px;
      background: #262626;
      color: #444;
      border: 1px solid #383838;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .arrow-btn:hover { background: #333; color: #777; }
    .arrow-btn.arrow-active {
      background: #3d2600;
      color: #ff9800;
      border-color: #ff9800;
      text-shadow: 0 0 10px rgba(255, 152, 0, 0.7);
      box-shadow: 0 0 10px rgba(255, 152, 0, 0.35);
    }
    .possession-hint { font-size: 0.75rem; color: #666; margin-top: 8px; }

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
    <h2 id="periodTitle">第 1 節</h2>
    <div><span id="gameStatus" class="status-badge">主計時：暫停中</span></div>
    <div class="clock" id="gameClock">10:00</div>
    <div>
      <button class="btn-primary" onclick="toggleGameTimer()">主計時 開始 / 暫停</button>
      <button id="nextQuarterBtn" onclick="nextQuarter()">下一節</button>
      <button class="btn-buzzer" onclick="playBuzzer(1.0)">測試蜂鳴器</button>
      <button class="btn-danger" onclick="resetGame()">全部重設</button>
    </div>
    <div style="margin-top: 8px;">
      <button class="btn-small" onclick="adjustGameTime(60000)">+1 分</button>
      <button class="btn-small" onclick="adjustGameTime(-60000)">-1 分</button>
      <button class="btn-small" onclick="adjustGameTime(1000)">+1 秒</button>
      <button class="btn-small" onclick="adjustGameTime(-1000)">-1 秒</button>
      <button class="btn-small" onclick="adjustGameTime(100)">+0.1 秒</button>
      <button class="btn-small" onclick="adjustGameTime(-100)">-0.1 秒</button>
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
      <button class="btn-small" onclick="adjustShotTime(1000)">+1 秒</button>
      <button class="btn-small" onclick="adjustShotTime(-1000)">-1 秒</button>
      <button class="btn-small" onclick="adjustShotTime(100)">+0.1 秒</button>
      <button class="btn-small" onclick="adjustShotTime(-100)">-0.1 秒</button>
    </div>

    <div class="scores">
      <!-- 主隊 -->
      <div class="team-box">
        <input type="text" id="homeName" class="team-name-input" value="主隊 HOME" />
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
          <div><span id="homeBonus" class="bonus-badge">BONUS</span></div>
        </div>
      </div>

      <!-- 手動球權輪替指示器 -->
      <div class="possession-box">
        <div class="possession-label">球權輪替<br>POSSESSION</div>
        <div class="possession-arrows">
          <button id="arrowHome" class="arrow-btn" onclick="setPossession('home')" title="主隊球權">◀</button>
          <button id="arrowGuest" class="arrow-btn" onclick="setPossession('guest')" title="客隊球權">▶</button>
        </div>
        <div class="possession-hint">點擊箭頭指定方向</div>
      </div>

      <!-- 客隊 -->
      <div class="team-box">
        <input type="text" id="guestName" class="team-name-input" value="客隊 GUEST" />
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
          <div><span id="guestBonus" class="bonus-badge">BONUS</span></div>
        </div>
      </div>
    </div>
  </div>

  <script>
    const PERIOD_NAMES = ['第 1 節', '第 2 節', '第 3 節', '第 4 節', 'OT1', 'OT2', 'OT3'];
    const DEFAULT_GAME_MS = 600000;
    const OT_GAME_MS = 300000;
    const DEFAULT_SHOT_MS = 24000;

    let gameRemainingMs = DEFAULT_GAME_MS;
    let shotRemainingMs = DEFAULT_SHOT_MS;
    let shotClockDisabled = false;

    let isGameRunning = false;
    let isShotRunning = false;
    let lastTickTime = null;
    let tickerInterval = null;

    let periodIndex = 0;
    let possession = null; // null（未指定）、'home'（主隊）、'guest'（客隊）
    let homeScore = 0;
    let guestScore = 0;
    let homeFouls = 0;
    let guestFouls = 0;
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

    function tick() {
      const now = performance.now();
      const delta = now - lastTickTime;
      lastTickTime = now;

      let buzzerTriggered = false;

      if (isGameRunning) {
        gameRemainingMs = Math.max(0, gameRemainingMs - delta);
        if (gameRemainingMs === 0) {
          stopAllTimers(false);
          playBuzzer(2.0);
          buzzerTriggered = true;
        }
      }

      if (isShotRunning && !shotClockDisabled && !buzzerTriggered) {
        shotRemainingMs = Math.max(0, shotRemainingMs - delta);
        if (shotRemainingMs === 0) {
          stopAllTimers(false);
          playBuzzer(1.2);
        }
      }

      updateDisplay();
    }

    function ensureTickerActive() {
      if ((isGameRunning || isShotRunning) && !tickerInterval) {
        lastTickTime = performance.now();
        tickerInterval = setInterval(tick, 30);
      } else if (!isGameRunning && !isShotRunning && tickerInterval) {
        clearInterval(tickerInterval);
        tickerInterval = null;
        lastTickTime = null;
      }
    }

    function updateDisplay() {
      const clockEl = document.getElementById('gameClock');
      const totalGameTenths = Math.ceil(gameRemainingMs / 100);
      if (totalGameTenths < 600) {
        const secs = String(Math.floor(totalGameTenths / 10)).padStart(2, '0');
        const tenths = totalGameTenths % 10;
        clockEl.textContent = `${secs}.${tenths}`;
        clockEl.classList.add('clock-last-minute');
      } else {
        const totalSecs = Math.floor(totalGameTenths / 10);
        const mins = String(Math.floor(totalSecs / 60)).padStart(2, '0');
        const secs = String(totalSecs % 60).padStart(2, '0');
        clockEl.textContent = `${mins}:${secs}`;
        clockEl.classList.remove('clock-last-minute');
      }

      const shotEl = document.getElementById('shotClock');
      if (shotClockDisabled) {
        shotEl.textContent = '--';
        shotEl.classList.add('shot-clock-off');
      } else {
        shotEl.classList.remove('shot-clock-off');
        const totalShotTenths = Math.ceil(shotRemainingMs / 100);
        if (totalShotTenths < 50 && totalShotTenths > 0) {
          const secs = Math.floor(totalShotTenths / 10);
          const tenths = totalShotTenths % 10;
          shotEl.textContent = `${secs}.${tenths}`;
        } else {
          shotEl.textContent = Math.ceil(shotRemainingMs / 1000);
        }
      }

      document.getElementById('periodTitle').textContent = PERIOD_NAMES[periodIndex];
      document.getElementById('homeScore').textContent = homeScore;
      document.getElementById('guestScore').textContent = guestScore;

      document.getElementById('arrowHome').className = (possession === 'home') ? 'arrow-btn arrow-active' : 'arrow-btn';
      document.getElementById('arrowGuest').className = (possession === 'guest') ? 'arrow-btn arrow-active' : 'arrow-btn';

      const gameStatusEl = document.getElementById('gameStatus');
      gameStatusEl.textContent = isGameRunning ? '主計時：計時中' : '主計時：暫停中';
      gameStatusEl.className = isGameRunning ? 'status-badge status-running' : 'status-badge';

      const shotStatusEl = document.getElementById('shotStatus');
      if (shotClockDisabled) {
        shotStatusEl.textContent = '進攻計時：已關閉（低於進攻秒數）';
        shotStatusEl.className = 'status-badge';
      } else {
        shotStatusEl.textContent = isShotRunning ? '進攻計時：計時中' : '進攻計時：暫停中';
        shotStatusEl.className = isShotRunning ? 'status-badge status-running' : 'status-badge';
      }

      document.getElementById('nextQuarterBtn').disabled = (periodIndex >= PERIOD_NAMES.length - 1);

      const homeFoulEl = document.getElementById('homeFouls');
      const guestFoulEl = document.getElementById('guestFouls');
      homeFoulEl.textContent = homeFouls;
      guestFoulEl.textContent = guestFouls;
      homeFoulEl.className = homeFouls >= 5 ? 'foul-count foul-danger' : 'foul-count';
      guestFoulEl.className = guestFouls >= 5 ? 'foul-count foul-danger' : 'foul-count';
      document.getElementById('homeBonus').className = homeFouls >= 5 ? 'bonus-badge bonus-active' : 'bonus-badge';
      document.getElementById('guestBonus').className = guestFouls >= 5 ? 'bonus-badge bonus-active' : 'bonus-badge';
    }

    function setPossession(team) {
      possession = (possession === team) ? null : team;
      updateDisplay();
    }

    function stopAllTimers(shouldUpdateDisplay = true) {
      isGameRunning = false;
      isShotRunning = false;
      ensureTickerActive();
      if (shouldUpdateDisplay) updateDisplay();
    }

    function toggleGameTimer() {
      initAudio();
      if (isGameRunning) {
        stopAllTimers();
      } else {
        if (gameRemainingMs <= 0) return;
        isGameRunning = true;
        if (!shotClockDisabled && shotRemainingMs > 0) {
          isShotRunning = true;
        }
        ensureTickerActive();
        updateDisplay();
      }
    }

    function toggleShotTimer() {
      initAudio();
      if (shotClockDisabled) return;
      if (isShotRunning) {
        isShotRunning = false;
      } else {
        if (shotRemainingMs <= 0) return;
        isShotRunning = true;
      }
      ensureTickerActive();
      updateDisplay();
    }

    function adjustGameTime(deltaMs) {
      gameRemainingMs = Math.max(0, gameRemainingMs + deltaMs);
      if (shotClockDisabled && gameRemainingMs > shotRemainingMs) {
        shotClockDisabled = false;
      }
      updateDisplay();
    }

    function resetShotClock(sec) {
      const targetMs = sec * 1000;
      shotRemainingMs = targetMs;

      if (gameRemainingMs > 0 && gameRemainingMs <= targetMs) {
        shotClockDisabled = true;
        isShotRunning = false;
      } else {
        shotClockDisabled = false;
        if (isGameRunning) {
          isShotRunning = true;
        }
      }
      ensureTickerActive();
      updateDisplay();
    }

    function adjustShotTime(deltaMs) {
      shotClockDisabled = false;
      shotRemainingMs = Math.max(0, shotRemainingMs + deltaMs);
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
      if (periodIndex >= PERIOD_NAMES.length - 1) return;
      stopAllTimers(false);
      periodIndex++;

      if (periodIndex <= 3) {
        gameRemainingMs = DEFAULT_GAME_MS;
        homeFouls = 0;
        guestFouls = 0;
      } else {
        gameRemainingMs = OT_GAME_MS;
      }

      shotRemainingMs = DEFAULT_SHOT_MS;
      shotClockDisabled = false;
      updateDisplay();
    }

    function resetGame() {
      stopAllTimers(false);
      gameRemainingMs = DEFAULT_GAME_MS;
      shotRemainingMs = DEFAULT_SHOT_MS;
      shotClockDisabled = false;
      periodIndex = 0;
      possession = null;
      homeScore = 0;
      guestScore = 0;
      homeFouls = 0;
      guestFouls = 0;
      document.getElementById('homeName').value = '主隊 HOME';
      document.getElementById('guestName').value = '客隊 GUEST';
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
