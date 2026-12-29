(function () {
  var TYPES = [
    { key: "shirts", label: "חולצות" },
    { key: "pants", label: "מכנסיים" },
    { key: "shoes", label: "נעליים" },
    { key: "coats", label: "מעילים" }
  ];
  var state = { catalog: { items: [] }, days: [] };

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function fmtDate(iso) {
    var d = new Date(iso + "T12:00:00");
    return d.toLocaleDateString("he-IL", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  }
  function shortDate(iso) {
    var p = iso.split("-");
    return p[2] + "." + p[1] + "." + p[0];
  }
  function getJSON(url) {
    return fetch(url + "?v=" + Date.now(), { cache: "no-store" }).then(function (r) {
      if (!r.ok) throw new Error(url);
      return r.json();
    });
  }
  function emptyBox(title, text) {
    var b = el("div", "empty");
    b.appendChild(el("h2", null, title));
    b.appendChild(el("p", null, text));
    return b;
  }

  function renderLooks(target, day) {
    target.textContent = "";
    if (!day || !day.looks || !day.looks.length) return false;
    var names = {};
    state.catalog.items.forEach(function (it) { names[it.id] = it.name; });
    var wrap = el("div", "looks");
    var dots = el("div", "dots");
    day.looks.forEach(function (look, i) {
      var card = el("article", "look");
      var img = el("img");
      img.src = look.image;
      img.alt = "לוק " + (i + 1) + (look.title ? ": " + look.title : "");
      img.loading = "lazy";
      card.appendChild(img);
      var body = el("div", "body");
      body.appendChild(el("div", "num", "לוק " + (i + 1)));
      if (look.title) body.appendChild(el("h2", null, look.title));
      if (look.note) body.appendChild(el("p", null, look.note));
      if (look.items && look.items.length) {
        var ul = el("ul", "tags");
        look.items.forEach(function (id) { ul.appendChild(el("li", null, names[id] || id)); });
        body.appendChild(ul);
      }
      card.appendChild(body);
      wrap.appendChild(card);
      dots.appendChild(el("i", i === 0 ? "on" : ""));
    });
    target.appendChild(wrap);
    if (day.looks.length > 1) {
      target.appendChild(dots);
      if ("IntersectionObserver" in window) {
        var io = new IntersectionObserver(function (entries) {
          entries.forEach(function (e) {
            if (!e.isIntersecting) return;
            var idx = Array.prototype.indexOf.call(wrap.children, e.target);
            Array.prototype.forEach.call(dots.children, function (d, j) { d.className = j === idx ? "on" : ""; });
          });
        }, { root: wrap, threshold: 0.6 });
        Array.prototype.forEach.call(wrap.children, function (c) { io.observe(c); });
      }
    }
    return true;
  }

  function weatherPill(text) {
    var pill = el("span", "pill");
    var re = /\d+°?\s*-\s*\d+°?/g, last = 0, m;
    while ((m = re.exec(text))) {
      pill.appendChild(document.createTextNode(text.slice(last, m.index)));
      var n = el("bdi", null, m[0]);
      n.dir = "ltr";
      pill.appendChild(n);
      last = m.index + m[0].length;
    }
    pill.appendChild(document.createTextNode(text.slice(last)));
    return pill;
  }
  function setMeta(target, day) {
    target.textContent = "";
    if (!day) return;
    target.appendChild(el("span", "pill dark", fmtDate(day.date)));
    if (day.city) target.appendChild(el("span", "pill", day.city));
    if (day.weather) target.appendChild(weatherPill(day.weather));
  }

  function renderDaily() {
    var day = state.days[0];
    if (!renderLooks($("daily-looks"), day)) {
      $("daily-sub").textContent = "";
      $("daily-looks").appendChild(emptyBox("הלוקים הראשונים בדרך", "בכל בוקר ב־07:00 יופיעו כאן שלושה לוקים מהארון, לפי מזג האוויר."));
      return;
    }
    setMeta($("daily-sub"), day);
  }

  function showArchive(date) {
    var day = null;
    state.days.forEach(function (d) { if (d.date === date) day = d; });
    $("date-input").value = date || "";
    Array.prototype.forEach.call($("date-chips").children, function (c) {
      c.setAttribute("aria-pressed", c.dataset.date === date ? "true" : "false");
    });
    if (!renderLooks($("archive-looks"), day)) {
      $("archive-sub").textContent = "";
      $("archive-looks").appendChild(
        state.days.length
          ? emptyBox("אין לוקים בתאריך הזה", "אפשר לבחור אחד מהתאריכים שמופיעים למעלה.")
          : emptyBox("הארכיון עדיין ריק", "כל לוק יומי יישמר כאן לפי התאריך שלו.")
      );
      return;
    }
    setMeta($("archive-sub"), day);
  }

  function renderArchive() {
    var chips = $("date-chips");
    chips.textContent = "";
    var input = $("date-input");
    if (state.days.length) {
      input.max = state.days[0].date;
      input.min = state.days[state.days.length - 1].date;
    }
    state.days.slice(0, 30).forEach(function (d) {
      var b = el("button", "chip", shortDate(d.date));
      b.type = "button";
      b.dataset.date = d.date;
      b.addEventListener("click", function () { showArchive(d.date); });
      chips.appendChild(b);
    });
    input.addEventListener("change", function () { showArchive(input.value); });
    showArchive(state.days.length ? state.days[0].date : "");
  }

  function renderItems() {
    var list = $("items-list");
    list.textContent = "";
    var items = state.catalog.items || [];
    $("items-sub").textContent = items.length
      ? items.length + " פריטים בארון"
      : "הארון עדיין ריק. כל בגד שיתווסף יופיע כאן לפי הסוג שלו.";
    TYPES.forEach(function (t) {
      var mine = items.filter(function (it) { return it.type === t.key; });
      var group = el("section", "group");
      var head = el("div", "group-head");
      head.appendChild(el("h2", null, t.label));
      head.appendChild(el("span", null, mine.length + " פריטים"));
      group.appendChild(head);
      if (!mine.length) {
        group.appendChild(el("p", "none", "עדיין אין פריטים מהסוג הזה."));
      } else {
        var grid = el("div", "grid");
        mine.forEach(function (it) {
          var card = el("article", "item");
          var img = el("img");
          img.src = it.image; img.alt = it.name; img.loading = "lazy";
          card.appendChild(img);
          var body = el("div", "body");
          body.appendChild(el("h3", null, it.name));
          body.appendChild(el("p", null, it.description));
          if (it.colors && it.colors.length) {
            var tags = el("ul", "tags");
            it.colors.forEach(function (c) { tags.appendChild(el("li", null, c)); });
            body.appendChild(tags);
          }
          card.appendChild(body);
          grid.appendChild(card);
        });
        group.appendChild(grid);
      }
      list.appendChild(group);
    });
  }

  function route() {
    var tab = (location.hash || "#daily").slice(1);
    if (["daily", "archive", "items"].indexOf(tab) < 0) tab = "daily";
    ["daily", "archive", "items"].forEach(function (id) { $(id).hidden = id !== tab; });
    Array.prototype.forEach.call(document.querySelectorAll(".tabs a"), function (a) {
      a.setAttribute("aria-selected", a.dataset.tab === tab ? "true" : "false");
    });
    window.scrollTo(0, 0);
  }

  window.addEventListener("hashchange", route);
  route();

  Promise.all([
    getJSON("wardrobe/catalog.json").catch(function () { return { items: [] }; }),
    getJSON("archive/index.json").catch(function () { return { days: [] }; })
  ]).then(function (res) {
    state.catalog = res[0];
    state.days = (res[1].days || []).slice().sort(function (a, b) { return a.date < b.date ? 1 : -1; });
    renderDaily();
    renderArchive();
    renderItems();
  });
})();
