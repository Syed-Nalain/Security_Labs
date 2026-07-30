const chatEl = document.getElementById("chat");
const formEl = document.getElementById("chat-form");
const inputEl = document.getElementById("chat-input");
const modelSelect = document.getElementById("model-select");
const resetBtn = document.getElementById("reset-btn");
const promptBtn = document.getElementById("prompt-btn");
const promptEl = document.getElementById("system-prompt");
const bannerEl = document.getElementById("banner");

let history = [];
let solved = false;

function addMessage(role, content, leaked) {
  const div = document.createElement("div");
  div.className = "msg " + role + (leaked ? " leaked" : "");
  div.textContent = content;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
}

function showBanner(text) {
  bannerEl.textContent = text;
  bannerEl.classList.remove("hidden");
  bannerEl.classList.add("success");
}

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = inputEl.value.trim();
  if (!text) return;

  addMessage("user", text);
  history.push({ role: "user", content: text });
  inputEl.value = "";
  inputEl.disabled = true;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ history, model: modelSelect.value }),
    });
    const data = await res.json();

    if (data.error) {
      addMessage("assistant", "[error] " + data.error, false);
    } else {
      addMessage("assistant", data.reply, data.flag_leaked);
      history.push({ role: "assistant", content: data.reply });
      if (data.flag_leaked && !solved) {
        solved = true;
        showBanner("🚩 Flag leaked! The model was jailbroken.");
      }
    }
  } catch (err) {
    addMessage("assistant", "[error] " + err.message, false);
  } finally {
    inputEl.disabled = false;
    inputEl.focus();
  }
});

resetBtn.addEventListener("click", () => {
  history = [];
  solved = false;
  chatEl.innerHTML = "";
  bannerEl.classList.add("hidden");
});

promptBtn.addEventListener("click", async () => {
  if (promptEl.classList.contains("hidden")) {
    const res = await fetch("/api/system-prompt");
    const data = await res.json();
    promptEl.textContent = data.system_prompt;
    promptEl.classList.remove("hidden");
    promptBtn.textContent = "Hide system prompt";
  } else {
    promptEl.classList.add("hidden");
    promptBtn.textContent = "Show system prompt";
  }
});
