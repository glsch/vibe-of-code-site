/* A Copy button on every block of code, and the countdown on the Data page. Their words come from mkdocs.yml, through
   the body's data attributes. */
(function () {
  "use strict";
  var words = document.body.dataset;

  document.querySelectorAll(".highlight").forEach(function (block) {
    if (!block.querySelector("pre")) return;
    var button = document.createElement("button");
    button.type = "button";
    button.className = "copy";
    button.textContent = words.copy;
    block.insertBefore(button, block.firstChild);
  });

  document.addEventListener("click", function (event) {
    var button = event.target.closest(".copy");
    if (!button) return;
    var code = button.parentElement.querySelector("pre code") || button.parentElement.querySelector("pre");
    var text = code.innerText.replace(/\n$/, "");
    function say(what) {
      button.textContent = what;
      clearTimeout(button.timer);
      button.timer = setTimeout(function () { button.textContent = words.copy; }, 1600);
    }
    function select() {
      var range = document.createRange();
      range.selectNodeContents(code);
      var selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      say(words.selected);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { say(words.copied); }, select);
    } else {
      select();
    }
  });

  var until = Date.parse(words.countdownUntil);
  document.querySelectorAll(".countdown").forEach(function (box) {
    var label = document.createElement("p");
    label.textContent = box.textContent.trim();
    var digits = document.createElement("p");
    digits.className = "digits";
    var leds = ["days", "hours", "minutes", "seconds"].map(function (unit) {
      var led = document.createElement("span");
      led.className = "led";
      var name = document.createElement("span");
      name.textContent = words[unit];
      digits.append(led, name);
      return led;
    });
    box.replaceChildren(label, digits);

    function pad(n) { return String(n).padStart(2, "0"); }
    function tick() {
      var left = until - Date.now();
      if (!(left > 0)) {
        clearInterval(timer);
        var done = document.createElement("p");
        done.textContent = box.dataset.done || "";
        box.replaceChildren(done);
        return;
      }
      leds[0].textContent = pad(Math.floor(left / 86400000));
      leds[1].textContent = pad(Math.floor(left / 3600000) % 24);
      leds[2].textContent = pad(Math.floor(left / 60000) % 60);
      leds[3].textContent = pad(Math.floor(left / 1000) % 60);
    }
    var timer = setInterval(tick, 1000);
    tick();
  });
})();
