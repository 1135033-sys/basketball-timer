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
    .board { max-width: 720px; margin: 0 auto; background: #222; padding: 20px; border-radius: 14px; }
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
    .bonus-alert { color: #ff5252; font-weight: bold; }

    /* 球權輪替指示器樣式 */
    .possession-box { display: flex; flex-direction: column; justify-content: center; align-items: center; background: #181818; padding: 12px 10px; border-radius: 10px; border: 1px solid #333; min-width: 110px; }
    .possession-label { font-size: 0.8rem; color: #aaa; margin-bottom: 8px; }
    .possession-arrows { display: flex; align-items: center; gap: 8px; font-size: 2rem; font-weight: bold; margin: 6px 0; cursor: pointer; user-select: none; }
    .arrow { color: #333; transition: color 0.2s, transform 0.2s; }
    .arrow-active { color: #ff9800; text-shadow: 0 0 10px rgba(255, 152, 0, 0.6); transform: scale(1.15); }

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
          <div id="homeBonus" style="height: 20px; margin-top: 4px; font-size: 0.85rem;"></div>
        </div>
      </div>

      <!-- 球權輪替指示器 -->
      <div class="possession-box">
        <div class="possession-label">球權輪替<br>POSSESSION</div>
        <div class="possession-arrows" onclick="togglePossession()" title="點擊切換球權">
          <span id="arrowHome" class="arrow arrow-active">◀</span>
          <span id="arrowGuest" class="arrow">▶</span>
        </div>
        <button class="btn-small" onclick="togglePossession()" style="margin-top: 8px;">切換球權</button>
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
          <div id="guestBonus" style="height: 20px; margin-top: 4px; font-size: 0.85rem;"></div>
        </div>
      </div>
    </div>
  </div>

  <script>
    // 定義所有允許的節數名稱：第 1~4 節 + OT1~OT3（共 7 節）
    const PERIOD_NAMES = ['第 1 節', '第 2 節', '第 3 節', '第 4 節', 'OT1', 'OT2', 'OT3'];
    const DEFAULT_GAME_MS = 600000; // 正規賽 10 分鐘 = 600,000 毫秒
    const OT_GAME_MS = 300000;      // 延長賽 5 分鐘 = 300,000 毫秒
    const DEFAULT_SHOT_MS = 24000;  // 進攻時間 24 秒 = 24,000 毫秒

    let gameRemainingMs = DEFAULT_GAME_MS;
    let shotRemainingMs = DEFAULT_SHOT_MS;
    let shotClockDisabled = false;

    let isGameRunning = false;
    let isShotRunning = false;
    let lastTickTime = null;
    let tickerInterval = null;

    let periodIndex = 0;       // 0 代表第 1 節，3 代表第 4 節，4~6 代表 OT1~OT3
    let possession = 'home';   // 'home'（主隊球權）或 'guest'（客隊球權）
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
