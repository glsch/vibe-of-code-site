/* The logo comes alive now and then: one of its animations each time the pointer comes over it, otherwise one after a
   random rest (data-rest-min to data-rest-max seconds), never the same one twice in a row. Each animation starts and
   ends on the logo, is laid over it while it plays, and is fetched only when it first plays. It stays still for
   visitors whose system asks for less motion, and while the tab is hidden. Adapted from the logo's emoji-player.js. */
(function () {
  "use strict";
  var reduce = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };
  var uid = 0;

  // Unique ids in every copy, so that the masks of two animations never clash.
  function uniquify(text) {
    var n = ++uid;
    return text
      .replace(/\bid="([^"]+)"/g, 'id="$1--' + n + '"')
      .replace(/url\(#([^)]+)\)/g, "url(#$1--" + n + ")")
      .replace(/href="#([^"]+)"/g, 'href="#$1--' + n + '"');
  }

  function Logo(el) {
    this.el = el;
    this.img = el.querySelector("img");
    this.urls = (el.dataset.emojis || "").split(/\s+/).filter(Boolean);
    this.min = parseFloat(el.dataset.restMin) || 5;
    this.max = Math.max(this.min, parseFloat(el.dataset.restMax) || 10);
    this.texts = {};
    this.last = null;
    this.playing = false;
    this.svg = null;
    this.timer = null;
    if (!this.img || !this.urls.length) return;
    var self = this;
    el.addEventListener("mouseenter", function () { if (!reduce.matches) self.play(); });
    this.schedule();
  }

  Logo.prototype.next = function () {
    var last = this.last;
    var pool = this.urls.filter(function (url) { return url !== last; });
    if (!pool.length) pool = this.urls;
    return pool[Math.floor(Math.random() * pool.length)];
  };

  Logo.prototype.fetch = function (url) {
    if (!this.texts[url]) {
      this.texts[url] = fetch(url).then(function (response) {
        if (!response.ok) throw new Error(url + ": " + response.status);
        return response.text();
      });
    }
    return this.texts[url];
  };

  Logo.prototype.play = function () {
    if (this.playing) return;
    var self = this;
    var url = this.next();
    this.playing = true;
    this.last = url;
    clearTimeout(this.timer);
    this.fetch(url).then(function (text) { self.show(text); }, function () {
      delete self.texts[url];
      self.rest();
    });
  };

  Logo.prototype.show = function (text) {
    var start = text.indexOf("<svg");
    if (start < 0) return this.rest();
    var duration = parseFloat((text.match(/data-duration="([^"]+)"/) || [])[1]) || 2;
    var box = document.createElement("div");
    box.innerHTML = uniquify(text.slice(start));
    var svg = box.querySelector("svg");
    var img = this.img;
    var self = this;
    svg.setAttribute("aria-hidden", "true");
    svg.style.cssText = "position:absolute;display:block;overflow:visible;pointer-events:none;left:" + img.offsetLeft +
      "px;top:" + img.offsetTop + "px;width:" + img.offsetWidth + "px;height:" + img.offsetHeight + "px";
    this.el.appendChild(svg);
    this.svg = svg;
    svg.pauseAnimations();
    svg.setCurrentTime(0);
    img.style.visibility = "hidden";
    svg.unpauseAnimations();
    setTimeout(function () { self.rest(); }, duration * 1000 + 80);
  };

  Logo.prototype.rest = function () {
    if (this.svg) {
      this.svg.remove();
      this.svg = null;
    }
    this.img.style.visibility = "";
    this.playing = false;
    this.schedule();
  };

  Logo.prototype.schedule = function () {
    var self = this;
    clearTimeout(this.timer);
    this.timer = setTimeout(function () {
      if (document.hidden || reduce.matches) return self.schedule();
      self.play();
    }, (this.min + Math.random() * (this.max - this.min)) * 1000);
  };

  document.querySelectorAll(".doodle-logo").forEach(function (el) { new Logo(el); });
})();
