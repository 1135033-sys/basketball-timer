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
