function togglePopup() {
  const popup = document.getElementById("popupBox");
  popup.style.display = (popup.style.display === "block") ? "none" : "block";
}

// Toggle Report Section
document.getElementById("reportLink").addEventListener("click", function (e) {
  e.preventDefault();
  const section = document.getElementById("reportSection");
  section.style.display = section.style.display === "none" ? "block" : "none";
  if (section.style.display === "block") {
    section.scrollIntoView({ behavior: "smooth" });
  }
});

// Submit Report a Scam
document.getElementById("reportForm").addEventListener("submit", async function (e) {
  e.preventDefault();
  const url = document.getElementById("reportUrl").value.trim();
  const scamType = document.getElementById("scamType").value;
  const description = document.getElementById("description").value.trim();
  const status = document.getElementById("reportStatus");

  if (!url || !scamType) {
    status.textContent = "⚠️ Please fill all required fields.";
    status.style.color = "red";
    return;
  }

  try {
    const response = await fetch("http://127.0.0.1:8000/report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, scam_type: scamType, description })
    });

    const result = await response.json();
    status.textContent = result.message;
    status.style.color = "green";

    document.getElementById("reportUrl").value = "";
    document.getElementById("scamType").value = "";
    document.getElementById("description").value = "";
  } catch (err) {
    status.textContent = "❌ Could not submit report.";
    status.style.color = "red";
  }
});

async function checkWebsite() {
  const url = document.getElementById("urlInput").value.trim();
  const result = document.getElementById("result");
  const loading = document.getElementById("loading");

  result.textContent = "";
  loading.style.display = "block";

  if (!url) {
    result.textContent = "Please enter a URL.";
    result.style.color = "red";
    loading.style.display = "none";
    return;
  }

  try {
    const response = await fetch("http://127.0.0.1:8000/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url })
    });

    const data = await response.json();
    const { risk_score, is_scam, reason, ml_prediction, phishability_index } = data;

    let resultMsg = is_scam
      ? `⚠️ Scam detected!\nRisk Score: ${risk_score}\nML: ${ml_prediction}\nReason: ${reason}`
      : `✅ Safe website.\nRisk Score: ${risk_score}\nML: ${ml_prediction}\nReason: ${reason}`;

    resultMsg += `\n\n🧠 Phishability Index™: ${phishability_index.phishability_score}% (${phishability_index.danger_level})`;

    if (phishability_index.triggers.length > 0) {
      resultMsg += `\nTriggers:\n- ` + phishability_index.triggers.join("\n- ");
    }

    result.textContent = resultMsg;
    result.style.color = is_scam ? "red" : "green";

    const mirror = document.getElementById("mirrorMode");
    const terminal = document.getElementById("mirrorTerminal");
    const startBtn = document.getElementById("startMirrorBtn");

    if (is_scam) {
      mirror.style.display = "block";
      terminal.innerHTML = "";
      terminal.style.display = "none";
      startBtn.style.display = "inline-block";

      startBtn.onclick = () => {
        const mirrorBox = document.getElementById("mirrorMode");
        mirrorBox.requestFullscreen().catch(err => {
          console.warn("Fullscreen failed:", err);
        });

        document.getElementById("mirrorPopup").style.display = "flex";
        document.getElementById("mirrorCountdown").textContent = "3";

        let countdown = 3;
        const interval = setInterval(() => {
          countdown--;
          document.getElementById("mirrorCountdown").textContent = countdown;
          if (countdown === 0) {
            clearInterval(interval);
            document.getElementById("mirrorPopup").style.display = "none";
            terminal.style.display = "block";
            startBtn.style.display = "none";

            const sound = document.getElementById("mirrorSound");
            if (sound) sound.play();

            const lines = [
              "🔓 Accessing personal info...",
              "📧 Email: user@example.com",
              "🔐 Password: ********",
              "🌐 IP: 192.168.1.103",
              "📍 Location: Hyderabad, India 🇮🇳",
              `💻 Device: ${navigator.userAgent}`,
              "🍪 Cookies: session_id=abc123xyz",
              "🪝 Injected tracking scripts...",
              "📸 Attempting webcam access...",
              "💸 Reading saved passwords...",
              "💀 You are being watched."
            ];

            let i = 0;
            function simulateTyping() {
              if (i < lines.length) {
                const span = document.createElement("div");
                span.className = "glitch-line";
                span.textContent = lines[i];
                terminal.appendChild(span);
                i++;
                setTimeout(simulateTyping, 400);
              }
            }

            simulateTyping();
          }
        }, 1000);
      };
    } else {
      mirror.style.display = "none";
    }

  } catch (err) {
    result.textContent = "❌ Could not connect to backend.";
    result.style.color = "red";
  } finally {
    loading.style.display = "none";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("scanForm").addEventListener("submit", function (e) {
    e.preventDefault();
    checkWebsite();
  });
});
