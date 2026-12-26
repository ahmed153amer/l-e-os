(function () {
  // Mobile navigation toggle
  var toggle = document.getElementById("navToggle");
  var navLinks = document.getElementById("navLinks");
  if (toggle && navLinks) {
    toggle.addEventListener("click", function () {
      var isHidden = navLinks.classList.contains("hidden");
      navLinks.classList.toggle("hidden", !isHidden);
      navLinks.classList.toggle("flex", isHidden);
    });
    navLinks.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () {
        if (window.innerWidth < 768) {
          navLinks.classList.add("hidden");
          navLinks.classList.remove("flex");
        }
      });
    });
  }

  // Quick-start tabs (Tailwind utility classes)
  var activeClasses = ["border-leos-cyan", "bg-leos-cyan/10", "text-leos-cyan"];
  var inactiveClasses = ["border-leos-border", "bg-leos-surface", "text-leos-muted"];
  var tabBtns = document.querySelectorAll(".tab-btn");
  var tabPanels = document.querySelectorAll(".tab-panel");

  tabBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = btn.getAttribute("data-tab");
      tabBtns.forEach(function (b) {
        b.classList.remove.apply(b.classList, activeClasses);
        b.classList.add.apply(b.classList, inactiveClasses);
      });
      tabPanels.forEach(function (p) {
        p.classList.add("hidden");
      });
      btn.classList.remove.apply(btn.classList, inactiveClasses);
      btn.classList.add.apply(btn.classList, activeClasses);
      var panel = document.getElementById("tab-" + target);
      if (panel) panel.classList.remove("hidden");
    });
  });

  // Copy command buttons
  document.querySelectorAll(".copy-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var box = btn.closest(".code-box");
      var pre = box ? box.querySelector("pre") : null;
      if (!pre) return;
      var text = pre.textContent.trim();
      var label = btn.querySelector("span") || btn;
      var done = function () {
        var orig = label.textContent;
        label.textContent = "Copied";
        setTimeout(function () { label.textContent = orig; }, 1400);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(function () {});
      } else {
        var ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand("copy"); done(); } catch (e) {}
        document.body.removeChild(ta);
      }
    });
  });

  // Full-size screenshot lightbox
  var lb = document.getElementById("lightbox");
  var lbImg = document.getElementById("lightboxImg");
  var lbCap = document.getElementById("lightboxCap");
  document.querySelectorAll("[data-lightbox]").forEach(function (img) {
    img.addEventListener("click", function () {
      lbImg.src = img.getAttribute("src");
      lbCap.textContent = img.getAttribute("alt") || "";
      lb.classList.remove("hidden");
      lb.classList.add("flex");
    });
  });
  if (lb) {
    lb.addEventListener("click", function () {
      lb.classList.add("hidden");
      lb.classList.remove("flex");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        lb.classList.add("hidden");
        lb.classList.remove("flex");
      }
    });
  }
})();
