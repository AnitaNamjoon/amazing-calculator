// static/js/app.js
document.addEventListener("DOMContentLoaded", () => {
  const exprInput = document.getElementById("expr");
  const resultDiv = document.getElementById("result");
  const buttons = document.querySelectorAll(".pad button[data-val]");
  const equals = document.getElementById("equals");
  const bksp = document.getElementById("bksp");
  const clearBtn = document.getElementById("clear");
  const histList = document.getElementById("historyList");

  const history = [];

  function refreshHistory() {
    histList.innerHTML = "";
    history.slice(0, 50).forEach(item => {
      const li = document.createElement("li");
      li.textContent = item;
      li.addEventListener("dblclick", () => {
        const expr = item.split(" = ")[0];
        exprInput.value = expr;
        exprInput.focus();
      });
      histList.appendChild(li);
    });
  }

  function appendChar(ch) {
    exprInput.value += ch;
    exprInput.focus();
  }

  async function evaluateExpression() {
    const expr = exprInput.value.trim();
    if (!expr) return;
    // show temporary
    resultDiv.textContent = "= ...";
    try {
      const resp = await fetch("/api/evaluate", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({expression: expr})
      });
      const data = await resp.json();
      if (!data.ok) {
        resultDiv.textContent = `Error: ${data.error || "invalid"}`;
      } else {
        resultDiv.textContent = `= ${data.result}`;
        history.unshift(`${expr} = ${data.result}`);
        refreshHistory();
        exprInput.value = String(data.result);
      }
    } catch (err) {
      resultDiv.textContent = "= network error";
    }
  }

  buttons.forEach(btn => {
    btn.addEventListener("click", () => {
      const v = btn.dataset.val;
      if (v === "C") {
        exprInput.value = "";
        resultDiv.textContent = "=";
        return;
      }
      appendChar(v);
    });
  });

  equals.addEventListener("click", evaluateExpression);
  clearBtn.addEventListener("click", () => {
    exprInput.value = "";
    resultDiv.textContent = "=";
  });
  bksp.addEventListener("click", () => {
    exprInput.value = exprInput.value.slice(0, -1);
    exprInput.focus();
  });

  // keyboard bindings
  document.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      evaluateExpression();
      e.preventDefault();
    } else if (e.key === "Escape") {
      exprInput.value = "";
      resultDiv.textContent = "=";
    } else if (e.key === "Backspace") {
      // default is fine
    } else {
      // allow numbers and operators to type naturally
      // dont block anything else
    }
  });

  // focus on load
  exprInput.focus();
});
