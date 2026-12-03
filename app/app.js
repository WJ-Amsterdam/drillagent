(function () {
  "use strict";
  var DATA = window.VRAGEN_DATA;
  var SLEUTEL = "aanbestedingsrecht-drill-voortgang-v1";

  var $ = function (id) { return document.getElementById(id); };

  function leesVoortgang() {
    try { return JSON.parse(localStorage.getItem(SLEUTEL)) || {}; }
    catch (e) { return {}; }
  }
  function slaVoortgang(v) { localStorage.setItem(SLEUTEL, JSON.stringify(v)); }

  function statistieken() {
    var v = leesVoortgang(), totaal = 0, goed = 0, perCollege = {};
    DATA.colleges.forEach(function (c) {
      perCollege[c.id] = { total: 0, goed: 0, fout: 0 };
    });
    DATA.questions.forEach(function (q) {
      var s = v[q.id];
      if (!s) return;
      totaal++;
      if (s.goed) { goed++; perCollege[q.college].goed++; }
      else { perCollege[q.college].fout++; }
      perCollege[q.college].total++;
    });
    return { totaal: totaal, goed: goed, perCollege: perCollege };
  }

  function startScherm() {
    var lijst = $("college-lijst");
    lijst.innerHTML = "";
    var stats = statistieken();
    DATA.colleges.forEach(function (c) {
      var s = stats.perCollege[c.id];
      var btn = document.createElement("button");
      btn.className = "college-kaart";
      var pct = s.total ? Math.round((100 * s.goed) / s.total) : 0;
      btn.innerHTML =
        '<span class="info"><span class="titel">College ' + c.id + " — " + c.titel + "</span><br>" +
        '<span class="meta">' + c.datum + " · " + c.docent + " · " +
        DATA.questions.filter(function (q) { return q.college === c.id; }).length + " vragen</span></span>" +
        '<span class="score">' + (s.total ? s.goed + "/" + s.total + " goed (" + pct + "%)" : "nog niet geoefend") + "</span>";
      btn.addEventListener("click", function () { startDrill({ college: c.id }); });
      lijst.appendChild(btn);
    });
    var pct = stats.totaal ? Math.round((100 * stats.goed) / stats.totaal) : 0;
    $("totaal-statistieken").textContent =
      "Totaal: " + stats.goed + " van " + stats.totaal + " beantwoorde vragen goed (" + pct + "%)." +
      " Totaal aantal vragen in de app: " + DATA.questions.length + ".";
  }

  function kiesVragen(filters) {
    var v = leesVoortgang();
    var pool = DATA.questions.filter(function (q) {
      if (filters.college && q.college !== filters.college) return false;
      if (filters.foutOnly) {
        var s = v[q.id];
        if (s && s.goed) return false;
      }
      return true;
    });
    for (var i = pool.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = pool[i]; pool[i] = pool[j]; pool[j] = t;
    }
    if (filters.aantal) pool = pool.slice(0, filters.aantal);
    return pool;
  }

  var sessie = null;

  function startDrill(filters) {
    var vragen = kiesVragen(filters);
    if (!vragen.length) { alert("Geen vragen beschikbaar voor deze keuze."); return; }
    sessie = { vragen: vragen, index: 0, goed: 0, modus: filters };
    $("scherm-start").classList.add("verborgen");
    $("scherm-resultaat").classList.add("verborgen");
    $("scherm-vraag").classList.remove("verborgen");
    toonVraag();
  }

  function toonVraag() {
    var q = sessie.vragen[sessie.index];
    $("vraag-teller").textContent = "Vraag " + (sessie.index + 1) + " van " + sessie.vragen.length;
    var c = DATA.colleges.find(function (x) { return x.id === q.college; });
    $("vraag-college").textContent = "College " + q.college + " — " + c.titel;
    $("voortgang-vulling").style.width = (100 * sessie.index / sessie.vragen.length) + "%";
    $("vraag-tekst").textContent = q.vraag;
    $("toelichting").classList.add("verborgen");
    $("volgende").classList.add("verborgen");
    var container = $("opties");
    container.innerHTML = "";
    var letters = ["A", "B", "C", "D"];
    q.opties.forEach(function (optie, i) {
      var b = document.createElement("button");
      b.className = "optie";
      b.innerHTML = '<span class="letter">' + letters[i] + ".</span>" + optie;
      b.addEventListener("click", function () { beantwoord(q, i, b); });
      container.appendChild(b);
    });
  }

  function beantwoord(q, gekozen, knop) {
    var knoppen = document.querySelectorAll("#opties .optie");
    knoppen.forEach(function (b) { b.disabled = true; });
    var v = leesVoortgang();
    var goed = (gekozen === q.antwoord);
    if (goed) { sessie.goed++; knop.classList.add("goed"); }
    else {
      knop.classList.add("fout");
      knoppen[q.antwoord].classList.add("goed");
    }
    v[q.id] = { goed: goed, ts: Date.now() };
    slaVoortgang(v);
    var t = $("toelichting");
    t.innerHTML = (goed ? "<strong>✅ Goed!</strong> " : "<strong>❌ Niet goed.</strong> Het juiste antwoord is <strong>" + ["A", "B", "C", "D"][q.antwoord] + "</strong>.<br>") + q.toelichting;
    t.classList.remove("verborgen");
    $("volgende").classList.remove("verborgen");
  }

  function volgende() {
    sessie.index++;
    if (sessie.index >= sessie.vragen.length) { toonResultaat(); }
    else { toonVraag(); }
  }

  function toonResultaat() {
    $("scherm-vraag").classList.add("verborgen");
    $("scherm-resultaat").classList.remove("verborgen");
    var n = sessie.vragen.length;
    var pct = n ? Math.round((100 * sessie.goed) / n) : 0;
    var titel = pct >= 80 ? "Uitstekend! 🎉" : pct >= 60 ? "Goed bezig! 👍" : "Blijf oefenen! 💪";
    $("resultaat-inhoud").innerHTML =
      "<p style='font-size:1.4rem;font-weight:700'>" + titel + "</p>" +
      "<p>Je had <strong>" + sessie.goed + " van " + n + "</strong> vragen goed (" + pct + "%).</p>" +
      "<p>Je voortgang is opgeslagen. Oefen vooral de colleges waar je lager scoort.</p>";
    startScherm();
  }

  document.querySelectorAll(".modus").forEach(function (b) {
    b.addEventListener("click", function () {
      var m = b.getAttribute("data-modus");
      if (m === "alles") startDrill({});
      else if (m === "fout") startDrill({ foutOnly: true });
      else if (m === "examen") startDrill({ aantal: 30 });
    });
  });
  $("volgende").addEventListener("click", volgende);
  $("terug-naar-start").addEventListener("click", function () {
    $("scherm-resultaat").classList.add("verborgen");
    $("scherm-start").classList.remove("verborgen");
    startScherm();
  });
  $("wis-voortgang").addEventListener("click", function () {
    if (confirm("Weet je zeker dat je alle voortgang wilt wissen?")) {
      localStorage.removeItem(SLEUTEL);
      startScherm();
    }
  });

  startScherm();
})();
